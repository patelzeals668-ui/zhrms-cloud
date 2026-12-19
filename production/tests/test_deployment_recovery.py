import fcntl
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TENANTS = ("tenant-a.example.test", "tenant-b.example.test")
PREVIOUS_TAG = "b" * 40
FAILED_TAG = "a" * 40


class DeploymentRecoveryIntegrationTests(unittest.TestCase):
	def test_registry_bootstrap_is_limited_to_empty_or_matching_single_site(self):
		with tempfile.TemporaryDirectory(prefix="zhrms-registry-bootstrap-") as directory:
			root = Path(directory)
			production = root / "production"
			shutil.copytree(ROOT / "production", production, ignore=shutil.ignore_patterns("__pycache__"))
			bin_dir = root / "bin"
			bin_dir.mkdir()
			docker = bin_dir / "docker"
			docker.write_text(FAKE_DOCKER, encoding="utf-8")
			docker.chmod(0o755)
			env_file = production / ".env"
			env_file.write_text(
				"SITE_NAME=tenant-a.example.test\n",
				encoding="utf-8",
			)

			environment = os.environ.copy()
			environment.update(
				{
					"PATH": f"{bin_dir}:{environment['PATH']}",
					"ENV_FILE": str(env_file),
					"SITE_NAME": "ambient.example.test",
					"FAKE_SITES": "tenant-a.example.test",
				}
			)
			initialize = 'source "$1"; SITE_NAME="$(read_env_value SITE_NAME)"; ' "ensure_tenant_registry"
			registry = production / "tenant-registry" / "tenant-domains.txt"
			result = subprocess.run(
				["bash", "-c", initialize, "_", str(production / "scripts" / "lib.sh")],
				cwd=root,
				env=environment,
				capture_output=True,
				text=True,
				check=False,
				timeout=10,
			)
			self.assertEqual(result.returncode, 0, result.stderr)
			self.assertEqual(registry.read_text(encoding="utf-8"), "tenant-a.example.test\n")
			self.assertEqual(registry.stat().st_mode & 0o777, 0o600)

			registry.write_text("", encoding="utf-8")
			environment["FAKE_SITES"] = "tenant-a.example.test,tenant-b.example.test"
			result = subprocess.run(
				["bash", "-c", initialize, "_", str(production / "scripts" / "lib.sh")],
				cwd=root,
				env=environment,
				capture_output=True,
				text=True,
				check=False,
				timeout=10,
			)
			self.assertNotEqual(result.returncode, 0)
			self.assertIn("multiple existing sites", result.stderr)
			self.assertEqual(registry.read_text(encoding="utf-8"), "")

	def test_failed_migration_restores_every_tenant_before_services_restart(self):
		with tempfile.TemporaryDirectory(prefix="zhrms-recovery-test-") as directory:
			root = Path(directory)
			production = root / "production"
			shutil.copytree(ROOT / "production", production, ignore=shutil.ignore_patterns("__pycache__"))
			registry = production / "tenant-registry" / "tenant-domains.txt"
			registry.write_text("\n".join(TENANTS) + "\n", encoding="utf-8")
			env_file = production / ".env"
			env_file.write_text(
				"\n".join(
					(
						"CUSTOM_IMAGE=example.invalid/zhrms",
						f"CUSTOM_TAG={PREVIOUS_TAG}",
						f"SITE_NAME={TENANTS[0]}",
						"ACME_EMAIL=ci@example.test",
						"DB_ROOT_PASSWORD=database-test-secret",
						"ADMIN_PASSWORD=admin-test-secret",
						"RESTIC_REPOSITORY=/data/restic",
						"RESTIC_PASSWORD=restic-test-secret",
						"FIREBASE_CREDENTIAL_FILE=/unused/credential.json",
					)
				)
				+ "\n",
				encoding="utf-8",
			)
			(production / ".deployment-image-tag").write_text(PREVIOUS_TAG + "\n", encoding="ascii")

			bin_dir = root / "bin"
			bin_dir.mkdir()
			log_path = root / "operations.log"
			state_path = root / "restic-state.json"
			state_path.write_text("[]", encoding="utf-8")
			docker = bin_dir / "docker"
			docker.write_text(FAKE_DOCKER, encoding="utf-8")
			docker.chmod(0o755)
			curl = bin_dir / "curl"
			curl.write_text(FAKE_CURL, encoding="utf-8")
			curl.chmod(0o755)

			environment = os.environ.copy()
			environment.update(
				{
					"PATH": f"{bin_dir}:{environment['PATH']}",
					"ENV_FILE": str(env_file),
					"SITE_NAME": "ambient.example.test",
					"DEPLOY_LOCK_FILE": str(root / "deploy.lock"),
					"FAKE_OPERATION_LOG": str(log_path),
					"FAKE_RESTIC_STATE": str(state_path),
					"FAIL_MIGRATION_ONCE": "1",
				}
			)
			with open(root / "deploy.lock", "w", encoding="utf-8") as active_lock:
				fcntl.flock(active_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
				contending_environment = environment.copy()
				contending_environment["DEPLOY_LOCK_HELD"] = "1"
				contending = subprocess.run(
					["bash", str(production / "scripts" / "backup-all-sites.sh")],
					cwd=root,
					env=contending_environment,
					capture_output=True,
					text=True,
					check=False,
					timeout=10,
				)
				self.assertNotEqual(contending.returncode, 0)
				self.assertIn("maintenance operation is already running", contending.stderr)

			result = subprocess.run(
				["bash", str(production / "scripts" / "deploy.sh"), "--image-tag", FAILED_TAG],
				cwd=root,
				env=environment,
				capture_output=True,
				text=True,
				check=False,
				timeout=60,
			)

			self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
			self.assertIn(
				"all tenants were restored",
				result.stderr,
				result.stderr + "\n" + log_path.read_text(encoding="utf-8"),
			)
			operations = log_path.read_text(encoding="utf-8").splitlines()
			self.assertTrue(any(line.startswith("BENCH_RESTORE ") for line in operations), operations)
			restored = [operations.index(f"BENCH_RESTORE {tenant}") for tenant in TENANTS]
			app_restart = max(index for index, line in enumerate(operations) if line == "UP")
			self.assertTrue(all(index < app_restart for index in restored), operations)
			manifest_rows = (
				next((production / "backup-manifests").glob("*.tsv")).read_text(encoding="utf-8").splitlines()
			)
			self.assertEqual(
				{line.split("\t")[0] for line in manifest_rows},
				set(TENANTS),
			)
			self.assertEqual(
				{
					entry["paths"][0].split("/")[3]
					for entry in json.loads(state_path.read_text(encoding="utf-8"))
				},
				set(TENANTS),
			)
			self.assertEqual(
				(production / ".deployment-image-tag").read_text(encoding="ascii").strip(), PREVIOUS_TAG
			)


FAKE_DOCKER = r"""#!/usr/bin/env python3
import hashlib
import json
import os
import sys
from pathlib import Path

args = sys.argv[1:]
def record(message):
    with open(os.environ["FAKE_OPERATION_LOG"], "a", encoding="utf-8") as handle:
        handle.write(message + "\n")

if args and args[0] == "inspect":
    print("healthy")
    raise SystemExit(0)
if not args or args[0] != "compose":
    raise SystemExit(2)
index = 1
while index < len(args):
    token = args[index]
    if token in ("--project-name", "--env-file", "--project-directory", "-f"):
        index += 2
    elif token.startswith("--"):
        index += 1
    else:
        break
command = args[index]
rest = args[index + 1:]
if command == "config":
    raise SystemExit(0)
if command == "pull":
    record("PULL " + " ".join(rest))
    raise SystemExit(0)
if command == "up":
    record("UP" if len(rest) == 1 else "UP " + " ".join(rest))
    raise SystemExit(0)
if command == "stop":
    record("STOP " + " ".join(rest))
    raise SystemExit(0)
if command == "ps":
    print("fake-container")
    raise SystemExit(0)
if command == "logs":
    raise SystemExit(0)
if command != "run":
    raise SystemExit(0)

index = 0
run_env = {}
while index < len(rest):
    token = rest[index]
    if token in ("--rm", "-T", "--no-deps"):
        index += 1
    elif token in ("--entrypoint", "-e"):
        option = token
        value = rest[index + 1]
        if option == "-e":
            key, _, val = value.partition("=")
            run_env[key] = val if "=" in value else os.environ.get(key, "")
        index += 2
    else:
        break
service = rest[index]
command_args = rest[index + 1:]
joined = " ".join(command_args)
tenant = run_env.get("SITE_NAME", os.environ.get("SITE_NAME", "tenant-a.example.test"))
if service == "queue-short":
    raise SystemExit(0)
if service == "configurator":
    raise SystemExit(0)
if service == "backend" and "printf site-present" in joined:
    print("site-present")
    raise SystemExit(0)
if service == "backend" and "configs=(sites/*/site_config.json)" in joined:
    print("\n".join(filter(None, os.environ.get(
        "FAKE_SITES", "tenant-a.example.test,tenant-b.example.test"
    ).split(","))))
    raise SystemExit(0)
if service == "backup" and "snapshots" in command_args:
    snapshots = json.loads(Path(os.environ["FAKE_RESTIC_STATE"]).read_text(encoding="utf-8"))
    if not snapshots:
        raise SystemExit(1)
    print(json.dumps(snapshots))
    raise SystemExit(0)
if service == "backup" and "init" in command_args:
    raise SystemExit(0)
if service == "backup" and "backup" in command_args:
    backup_path = command_args[-1]
    site = backup_path.split("/")[3]
    snapshot_id = hashlib.sha256(site.encode("utf-8")).hexdigest()
    state_file = Path(os.environ["FAKE_RESTIC_STATE"])
    snapshots = json.loads(state_file.read_text(encoding="utf-8"))
    snapshots.append({
        "id": snapshot_id,
        "paths": [f"/data/sites/{site}/private/backups"],
    })
    state_file.write_text(json.dumps(snapshots), encoding="utf-8")
    print(json.dumps({"message_type": "summary", "snapshot_id": snapshot_id}))
    raise SystemExit(0)
if service == "backup" and "restore" in command_args:
    record("RESTIC_RESTORE " + command_args[command_args.index("restore") + 1])
    raise SystemExit(0)
if service in ("restore-stage-cleaner", "backup"):
    raise SystemExit(0)
if service == "backend" and "migrate" in command_args:
    site = command_args[command_args.index("--site") + 1]
    record("MIGRATE " + site)
    marker = Path(os.environ["FAKE_OPERATION_LOG"]).with_suffix(".failed")
    if os.environ.get("FAIL_MIGRATION_ONCE") == "1" and not marker.exists():
        marker.touch()
        raise SystemExit(42)
    raise SystemExit(0)
if service == "backend" and "bench --site" in joined and " restore " in (" " + joined + " "):
    record("BENCH_RESTORE " + run_env.get("SITE_NAME", tenant))
    raise SystemExit(0)
if service == "backend" and "bench" in command_args and "set-maintenance-mode" in command_args:
    record("MAINTENANCE " + tenant + " " + command_args[-1])
    raise SystemExit(0)
if service == "backend" and "/restore/data/sites" in joined:
    print(f"/restore/data/sites/{tenant}/private/backups/database.sql.gz")
    print(f"/restore/data/sites/{tenant}/private/backups/files.tar")
    print(f"/restore/data/sites/{tenant}/private/backups/private-files.tar")
    raise SystemExit(0)
if service == "backend" and "python3" in command_args:
    raise SystemExit(0)
raise SystemExit(0)
"""


FAKE_CURL = r"""#!/usr/bin/env python3
import sys

if any("/api/method/ping" in argument for argument in sys.argv):
    print("pong")
"""


if __name__ == "__main__":
	unittest.main()
