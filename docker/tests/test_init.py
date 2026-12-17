import os
from pathlib import Path
import subprocess
import tempfile
import unittest


INIT_SCRIPT = Path(__file__).resolve().parents[1] / "init.sh"


class InitStartupTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.bench_dir = self.root / "bench"
        self.fake_bin = self.root / "bin"
        self.fake_bin.mkdir()
        self.bench_log = self.root / "bench.log"
        self.bench_cwd_log = self.root / "bench-cwd.log"
        fake_bench = self.fake_bin / "bench"
        fake_bench.write_text(
            '#!/bin/sh\nprintf "%s\\n" "$*" >> "$BENCH_LOG"\n'
            'printf "%s\\n" "$PWD" >> "$BENCH_CWD_LOG"\n',
            encoding="utf-8",
        )
        fake_bench.chmod(0o755)

    def tearDown(self):
        self.temp_dir.cleanup()

    def run_init(self):
        env = os.environ.copy()
        env.update(
            {
                "FRAPPE_BENCH_DIR": str(self.bench_dir),
                "BENCH_LOG": str(self.bench_log),
                "BENCH_CWD_LOG": str(self.bench_cwd_log),
                "DB_HOST": "mariadb",
                "DB_PORT": "3306",
                "REDIS_CACHE": "redis://redis:6379",
                "REDIS_QUEUE": "redis://redis:6379",
                "PATH": f"{self.fake_bin}{os.pathsep}{env['PATH']}",
            }
        )
        return subprocess.run(
            ["bash", str(INIT_SCRIPT)],
            cwd=self.root,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def bench_calls(self):
        if not self.bench_log.exists():
            return []
        return self.bench_log.read_text(encoding="utf-8").splitlines()

    def bench_working_directories(self):
        if not self.bench_cwd_log.exists():
            return []
        return self.bench_cwd_log.read_text(encoding="utf-8").splitlines()

    def test_existing_bench_executes_start_only(self):
        (self.bench_dir / "apps" / "frappe").mkdir(parents=True)

        result = self.run_init()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.bench_calls(),
            [
                "set-config -g db_host mariadb",
                "set-config -gp db_port 3306",
                "set-config -g redis_cache redis://redis:6379",
                "set-config -g redis_queue redis://redis:6379",
                "set-config -g redis_socketio redis://redis:6379",
                "set-config -gp socketio_port 9000",
                "start",
            ],
        )
        self.assertEqual(
            (self.bench_dir / "sites" / "apps.txt").read_text(encoding="utf-8"),
            "frappe\nerpnext\nindia_payroll\nhrms\nsmart_attendance\n",
        )
        self.assertEqual(
            set(self.bench_working_directories()),
            {str(self.bench_dir)},
        )

    def test_missing_bench_fails_without_bootstrap(self):
        result = self.run_init()

        self.assertNotEqual(result.returncode, 0)
        calls = self.bench_calls()
        self.assertFalse(
            any(
                "init" in call.split()
                or "new-site" in call.split()
                or "--force" in call.split()
                for call in calls
            ),
            calls,
        )


if __name__ == "__main__":
    unittest.main()
