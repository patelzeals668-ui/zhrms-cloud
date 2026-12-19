import json
import os
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PRODUCTION = ROOT / "production"


class ProductionDeploymentConfigTests(unittest.TestCase):
	@classmethod
	def setUpClass(cls):
		result = subprocess.run(
			[
				"docker",
				"compose",
				"--profile",
				"*",
				"--env-file",
				str(PRODUCTION / ".env.example"),
				"-f",
				str(PRODUCTION / "compose.yml"),
				"config",
				"--format",
				"json",
			],
			cwd=ROOT,
			env={key: value for key, value in os.environ.items() if key not in {"SITE_NAME", "DOMAIN"}},
			capture_output=True,
			text=True,
			check=False,
		)
		if result.returncode:
			raise AssertionError(result.stderr)
		cls.compose = json.loads(result.stdout)

	def test_production_compose_contains_frappe_runtime_services(self):
		self.assertTrue(
			{
				"db",
				"redis-cache",
				"redis-queue",
				"configurator",
				"create-site",
				"backend",
				"frontend",
				"websocket",
				"queue-short",
				"queue-long",
				"scheduler",
				"proxy",
				"tenant-registry",
				"provisioner",
				"saas-portal",
			}.issubset(self.compose["services"])
		)

	def test_configurator_has_a_valid_internal_backend_address(self):
		environment = self.compose["services"]["configurator"]["environment"]
		self.assertEqual(environment["BACKEND"], "backend:8000")
		self.assertNotIn("PUSH_RELAY_SERVER_URL", environment)
		self.assertNotIn("host_name", self.compose["services"]["configurator"]["command"][0])
		workers = {name for name, service in self.compose["services"].items() if service.get("secrets")}
		self.assertEqual(workers, {"queue-short", "queue-long"})

	def test_only_https_proxy_publishes_ports(self):
		services_with_ports = {
			name: service["ports"]
			for name, service in self.compose["services"].items()
			if service.get("ports")
		}

		self.assertEqual(set(services_with_ports), {"proxy"})
		self.assertEqual(
			{port["published"] for port in services_with_ports["proxy"]},
			{"80", "443"},
		)

	def test_integration_diagnostics_run_before_stack_cleanup(self):
		workflow = (ROOT / ".github" / "workflows" / "production-build.yml").read_text(encoding="utf-8")
		self.assertIn("      - name: Capture integration diagnostics", workflow)
		self.assertIn("      - name: Stop isolated integration stack", workflow)
		diagnostics_start = workflow.index("      - name: Capture integration diagnostics")
		cleanup_start = workflow.index("      - name: Stop isolated integration stack")
		diagnostics = workflow[diagnostics_start:cleanup_start]

		self.assertIn("if: always()", diagnostics)
		self.assertIn("docker inspect", diagnostics)
		self.assertIn("State.Health.Log", diagnostics)
		for service in (
			"backend",
			"db",
			"redis-cache",
			"redis-queue",
			"scheduler",
			"queue-short",
			"queue-long",
		):
			self.assertIn(service, diagnostics)

	def test_deploy_script_checks_firebase_and_recovers_from_verified_manifest(self):
		script_path = PRODUCTION / "scripts" / "deploy.sh"
		script = script_path.read_text(encoding="utf-8")
		syntax = subprocess.run(
			[os.environ.get("BASH", "bash"), "-n", str(script_path)],
			cwd=ROOT,
			capture_output=True,
			text=True,
			check=False,
		)
		self.assertEqual(syntax.returncode, 0, syntax.stderr)

		self.assertIn(
			'test -s "$GOOGLE_APPLICATION_CREDENTIALS" && ' 'test -r "$GOOGLE_APPLICATION_CREDENTIALS"',
			script,
		)
		self.assertNotIn("\\'test -s", script)
		rollback = script.split("deployment_failed() {", 1)[1].split("\n}\n", 1)[0]
		for expected in (
			"compose stop proxy frontend websocket scheduler queue-short queue-long backend",
			"compose pull backend",
			'"$SCRIPT_DIR/restore-manifest.sh" "$PRE_DEPLOY_MANIFEST"',
			"compose up -d",
			'"$SCRIPT_DIR/healthcheck.sh"',
		):
			self.assertIn(expected, rollback)
		self.assertIn("MIGRATION_STARTED", rollback)
		self.assertIn("PREVIOUS_TAG", rollback)
		self.assertIn("verified tenant backup manifest is missing", rollback)
		self.assertNotIn("down -v", script)
		self.assertLess(
			script.index('"$SCRIPT_DIR/backup-all-sites.sh"'),
			script.index('"$SCRIPT_DIR/migrate-all-sites.sh"'),
		)
		self.assertLess(
			script.index('"$SCRIPT_DIR/restore-manifest.sh" --verify-only'),
			script.index('"$SCRIPT_DIR/migrate-all-sites.sh"'),
		)

	def test_integration_workflow_checks_firebase_import_and_worker_secrets(self):
		workflow = (ROOT / ".github" / "workflows" / "production-build.yml").read_text(encoding="utf-8")
		startup_start = workflow.index("      - name: Start database and Frappe site")
		publish_start = workflow.index("      - name: Publish reviewed main-branch image")
		startup = workflow[startup_start:publish_start]

		self.assertIn("./env/bin/python -c", startup)
		self.assertIn("import firebase_admin", startup)
		self.assertIn('test -r "$GOOGLE_APPLICATION_CREDENTIALS"', startup)
		self.assertIn("for worker in queue-short queue-long", startup)

	def test_runtime_image_installs_procps_for_flow_process_checks(self):
		containerfile = (PRODUCTION / "Containerfile").read_text(encoding="utf-8")
		self.assertRegex(
			containerfile,
			r"(?s)apt-get install.*?procps",
		)

	def test_feature_branch_runs_integration_without_publishing_or_deploying(self):
		workflow = (ROOT / ".github" / "workflows" / "production-build.yml").read_text(encoding="utf-8")
		self.assertIn("branches: [main, 'fix/**', 'feat/**']", workflow)
		self.assertIn("python -m unittest discover -s production/tests -v", workflow)
		self.assertEqual(
			workflow.count("if: github.event_name == 'push' && github.ref == 'refs/heads/main'"),
			3,
		)
		self.assertEqual(workflow.count("push: true"), 2)
		deploy_workflow = (ROOT / ".github" / "workflows" / "production-deploy.yml").read_text(
			encoding="utf-8"
		)
		self.assertIn("branches: [main]", deploy_workflow)

	def test_custom_image_is_immutable_and_frappe_host_routing_is_dynamic(self):
		services = self.compose["services"]
		self.assertEqual(services["backend"]["image"], services["frontend"]["image"])
		self.assertEqual(
			services["frontend"]["environment"]["FRAPPE_SITE_NAME_HEADER"],
			"$$host",
		)
		self.assertNotEqual(services["backend"]["image"].rsplit(":", 1)[-1], "latest")
		caddyfile = (PRODUCTION / "Caddyfile").read_text(encoding="utf-8")
		self.assertIn(":443 {", caddyfile)
		self.assertIn("on_demand_tls", caddyfile)
		self.assertIn("forward_auth tenant-registry:8080", caddyfile)
		self.assertIn("@landing host {$LANDING_DOMAIN}", caddyfile)
		self.assertIn("reverse_proxy saas-portal:3000", caddyfile)
		self.assertNotIn("{$DOMAIN}", caddyfile)
		workflow = (ROOT / ".github" / "workflows" / "production-build.yml").read_text(encoding="utf-8")
		self.assertIn("caddy:2.10.2-alpine caddy validate", workflow)

	def test_provisioning_worker_shares_maintenance_lock_and_is_not_public(self):
		compose = self.compose["services"]
		registry_mount = next(
			mount for mount in compose["provisioner"]["volumes"] if mount["target"] == "/etc/zhrms"
		)
		self.assertEqual(registry_mount["type"], "bind")
		self.assertEqual(registry_mount["source"], str(PRODUCTION / "tenant-registry"))
		self.assertFalse(registry_mount.get("read_only", False))
		self.assertEqual(
			compose["provisioner"]["command"], ["bench", "worker", "--queue", "saas-provisioning"]
		)
		self.assertNotIn("ports", compose["provisioner"])
		lib = (PRODUCTION / "scripts" / "lib.sh").read_text(encoding="utf-8")
		provisioner = (ROOT / "hrms" / "api" / "saas_provisioning.py").read_text(encoding="utf-8")
		self.assertIn("$PRODUCTION_DIR/tenant-registry/.deploy.lock", lib)
		self.assertIn('"/etc/zhrms/.deploy.lock"', provisioner)
		self.assertIn("fcntl.LOCK_EX", provisioner)
		self.assertIn(
			'queue="saas-provisioning"',
			(ROOT / "hrms" / "api" / "saas_control.py").read_text(encoding="utf-8"),
		)

	def test_tenant_registry_and_backup_restore_are_exact_and_locked(self):
		registry = (PRODUCTION / "tenant_registry.py").read_text(encoding="utf-8")
		self.assertIn('parsed.path != "/authorize"', registry)
		self.assertIn("domain in authorized_domains()", registry)
		self.assertIn("self.send_error(403)", registry)

		backup = (PRODUCTION / "scripts" / "backup-all-sites.sh").read_text(encoding="utf-8")
		restore = (PRODUCTION / "scripts" / "restore-manifest.sh").read_text(encoding="utf-8")
		deploy = (PRODUCTION / "scripts" / "deploy.sh").read_text(encoding="utf-8")
		migrate = (PRODUCTION / "scripts" / "migrate-all-sites.sh").read_text(encoding="utf-8")
		self.assertIn("acquire_deploy_lock", backup)
		self.assertIn("acquire_deploy_lock", deploy)
		self.assertIn("acquire_deploy_lock", migrate)
		self.assertIn('"$SCRIPT_DIR/list-sites.sh"', migrate)
		self.assertIn("printf '%s\\n' \"$snapshot\"", backup)
		self.assertNotIn("printf '%s\\n' \"$MANIFEST\"", backup)
		self.assertIn("seen_sites != expected", restore)
		self.assertIn('expected_path not in entry.get("paths", [])', restore)
		self.assertIn('bench --site "$SITE_NAME" restore', restore)
		self.assertNotIn("compose up -d", restore)

	def test_multitenant_workflow_exercises_isolation_backups_migrations_and_restore(self):
		workflow = (ROOT / ".github" / "workflows" / "production-build.yml").read_text(encoding="utf-8")
		self.assertIn("SECOND_SITE_NAME", workflow)
		self.assertIn("ci_tenant_marker", workflow)
		self.assertIn("backup-all-sites.sh ci --manifest", workflow)
		self.assertIn("migrate-all-sites.sh", workflow)
		self.assertIn("restore-manifest.sh", workflow)
		self.assertIn(
			"SITE_NAME=tenant.example.com production/scripts/backup.sh manual",
			(ROOT / "DEPLOYMENT.md").read_text(encoding="utf-8"),
		)

	def test_required_pinned_dependencies_are_declared(self):
		apps = json.loads((PRODUCTION / "apps.json").read_text(encoding="utf-8"))
		self.assertEqual(
			apps["frappe"]["ref"],
			"b10c3263c6c1ea2c64cae1e5cbdec8a67d080f58",
		)
		self.assertEqual(
			apps["erpnext"]["ref"],
			"c40c6db67087d1766d1e64bf8e650ee941076f9d",
		)
		self.assertEqual(
			apps["india_payroll"]["ref"],
			"70d65b57b13add91cfe2904bd01b7eddc12a7647",
		)
		self.assertEqual(
			apps["frappe_ui"]["ref"],
			"863eaae9ada2edb287fc09fb21d05212bb5eebe9",
		)
		self.assertEqual(apps["hrms"]["path"], ".")
		self.assertEqual(apps["smart_attendance"]["path"], "smart_attendance")

	def test_hrms_launcher_uses_company_brand_without_removing_attribution(self):
		hooks = (ROOT / "hrms" / "hooks.py").read_text(encoding="utf-8")

		self.assertIn('app_title = "THE AFTER HRMS"', hooks)
		self.assertIn(
			'app_logo_url = "/assets/smart_attendance/images/the-after-hrms.svg"',
			hooks,
		)
		self.assertIn('"title": "THE AFTER HRMS"', hooks)
		self.assertIn('app_publisher = "Frappe Technologies Pvt. Ltd."', hooks)
		self.assertIn('app_license = "GNU General Public License (v3)"', hooks)

	def test_local_compose_mounts_this_checkout_and_binds_dev_ports_to_loopback(self):
		result = subprocess.run(
			[
				"docker",
				"compose",
				"-f",
				str(ROOT / "docker" / "docker-compose.yml"),
				"config",
				"--format",
				"json",
			],
			cwd=ROOT,
			capture_output=True,
			text=True,
			check=False,
		)
		self.assertEqual(result.returncode, 0, result.stderr)
		compose = json.loads(result.stdout)
		frappe = compose["services"]["frappe"]
		mounts = frappe["volumes"]
		self.assertIn(str(ROOT), {mount["source"] for mount in mounts})
		self.assertTrue(all(port.get("host_ip") == "127.0.0.1" for port in frappe["ports"]))


if __name__ == "__main__":
	unittest.main()
