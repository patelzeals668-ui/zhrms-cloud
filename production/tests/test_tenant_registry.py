import importlib.util
from http.server import ThreadingHTTPServer
from pathlib import Path
import os
import tempfile
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[2]
MODULE_PATH = ROOT / "production" / "tenant_registry.py"


class TenantRegistryTests(unittest.TestCase):
	def test_authorization_accepts_registered_hosts_and_rejects_unknown_hosts(self):
		with tempfile.TemporaryDirectory(prefix="zhrms-tenant-registry-") as directory:
			registry = Path(directory) / "domains.txt"
			registry.write_text(
				"tenant-a.example.test\ntenant-b.example.test\n",
				encoding="utf-8",
			)
			previous = os.environ.get("TENANT_REGISTRY_FILE")
			os.environ["TENANT_REGISTRY_FILE"] = str(registry)
			try:
				spec = importlib.util.spec_from_file_location("tenant_registry_test", MODULE_PATH)
				module = importlib.util.module_from_spec(spec)
				spec.loader.exec_module(module)
			finally:
				if previous is None:
					os.environ.pop("TENANT_REGISTRY_FILE", None)
				else:
					os.environ["TENANT_REGISTRY_FILE"] = previous

			server = ThreadingHTTPServer(("127.0.0.1", 0), module.Handler)
			thread = threading.Thread(target=server.serve_forever, daemon=True)
			thread.start()
			try:
				base_url = f"http://127.0.0.1:{server.server_port}/authorize?domain="
				with urlopen(base_url + "tenant-a.example.test", timeout=3) as response:
					self.assertEqual(response.status, 204)
				with self.assertRaises(HTTPError) as error:
					urlopen(base_url + "unknown.example.test", timeout=3)
				self.assertEqual(error.exception.code, 403)
				error.exception.close()
			finally:
				server.shutdown()
				thread.join(timeout=3)
				server.server_close()


if __name__ == "__main__":
	unittest.main()
