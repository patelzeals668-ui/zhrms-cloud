import json
import subprocess
import os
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
env={
    key: value
    for key, value in os.environ.items()
    if key not in {"SITE_NAME", "DOMAIN"}
},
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
            }.issubset(self.compose["services"])
        )

    def test_configurator_has_a_valid_internal_backend_address(self):
        environment = self.compose["services"]["configurator"]["environment"]
        self.assertEqual(environment["BACKEND"], "backend:8000")
        self.assertIn("PUSH_RELAY_SERVER_URL", environment)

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

    def test_custom_image_and_site_are_immutable_domain_specific(self):
        services = self.compose["services"]
        self.assertEqual(services["backend"]["image"], services["frontend"]["image"])
        self.assertEqual(
            services["frontend"]["environment"]["FRAPPE_SITE_NAME_HEADER"],
            "hrms.zautomation.tech",
        )
        self.assertNotEqual(services["backend"]["image"].rsplit(":", 1)[-1], "latest")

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
        self.assertTrue(
            all(
                port.get("host_ip") == "127.0.0.1"
                for port in frappe["ports"]
            )
        )


if __name__ == "__main__":
    unittest.main()