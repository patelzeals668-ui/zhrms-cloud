import fcntl
import json
import os
import re
import secrets
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from contextlib import contextmanager
from datetime import timedelta
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import frappe
from frappe import _
from frappe.utils import add_to_date, get_datetime, now_datetime, today

APPS = ("erpnext", "india_payroll", "hrms", "smart_attendance")
DOMAIN_PATTERN = re.compile(
	r"(?=.{1,253}\Z)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+" r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\Z"
)


def _require_control_site():
	control_site = frappe.conf.get("saas_control_site") or os.getenv("SAAS_CONTROL_SITE")
	if not control_site or frappe.local.site != control_site:
		frappe.throw(
			_("Provisioning can only run on the configured control-plane site."), frappe.PermissionError
		)


def process_job(job_name: str):
	_require_control_site()
	with _maintenance_lock():
		_process_job_locked(job_name)


def _process_job_locked(job_name):
	job = frappe.get_doc("SaaS Provisioning Job", job_name)
	frappe.db.get_value("SaaS Provisioning Job", job.name, "name", for_update=True)
	job.reload()
	if job.status == "Succeeded":
		return
	if job.status == "Running":
		if job.started_at and get_datetime(job.started_at) > now_datetime() - timedelta(minutes=45):
			return
	if job.status not in {"Queued", "Failed", "Running"}:
		frappe.throw(_("Provisioning job is not in a retryable state."))

	tenant = frappe.get_doc("SaaS Tenant", job.tenant)
	if tenant.provisioning_status not in {"Queued", "Failed", "Provisioning"}:
		frappe.throw(_("Tenant is not in a provisionable state."))

	job.status = "Running"
	job.attempts = (job.attempts or 0) + 1
	job.started_at = now_datetime()
	job.finished_at = None
	job.last_error = ""
	job.save(ignore_permissions=True)
	tenant.provisioning_status = "Provisioning"
	tenant.save(ignore_permissions=True)
	frappe.db.commit()

	try:
		_provision_site(tenant)
	except Exception as error:
		job.reload()
		tenant.reload()
		job.status = "Failed"
		job.last_error = _("Provisioning failed ({0}). Check the protected worker logs.").format(
			type(error).__name__
		)
		job.finished_at = now_datetime()
		job.save(ignore_permissions=True)
		tenant.provisioning_status = "Failed"
		tenant.health_status = "Unhealthy"
		tenant.save(ignore_permissions=True)
		frappe.db.commit()
		raise

	job.reload()
	tenant.reload()
	started = today()
	tenant.provisioning_status = "Active"
	tenant.subscription_status = "Trial"
	tenant.trial_started_on = started
	tenant.trial_expires_on = add_to_date(started, days=tenant.trial_days)
	tenant.health_status = "Healthy"
	tenant.last_health_check = now_datetime()
	tenant.save(ignore_permissions=True)
	job.status = "Succeeded"
	job.finished_at = now_datetime()
	job.save(ignore_permissions=True)
	frappe.db.commit()


def _provision_site(tenant):
	site_name = tenant.domain.strip().lower()
	if not DOMAIN_PATTERN.fullmatch(site_name):
		frappe.throw(_("Tenant domain is invalid; refusing to create a site."))
	firebase_settings = _firebase_web_settings(tenant.workspace_slug)

	root_password = os.getenv("DB_ROOT_PASSWORD")
	if not root_password:
		frappe.throw(_("Database provisioning credentials are not configured."))

	bench_path = Path(frappe.utils.get_bench_path()).resolve()
	site_path = bench_path / "sites" / site_name
	config_path = site_path / "site_config.json"
	bench = ["bench"]

	_claim_site(bench_path, site_name, tenant.name)
	if config_path.exists():
		if config_path.is_symlink():
			frappe.throw(_("Tenant configuration must not be a symbolic link."))
		config = json.loads(config_path.read_text(encoding="utf-8"))
		if config.get("saas_tenant_id") not in {None, tenant.name}:
			frappe.throw(
				_("An unregistered site already uses this domain; refusing to adopt or overwrite it.")
			)
		if not config.get("saas_tenant_id"):
			_set_config(bench, bench_path, site_name, "saas_tenant_id", tenant.name)
	else:
		admin_password = secrets.token_urlsafe(48)
		_run(
			[
				*bench,
				"new-site",
				site_name,
				"--db-host",
				os.getenv("DB_HOST", "db"),
				"--mariadb-root-username",
				"root",
				"--mariadb-root-password",
				root_password,
				"--mariadb-user-host-login-scope",
				"%",
				"--admin-password",
				admin_password,
			],
			cwd=bench_path,
		)
		_set_config(bench, bench_path, site_name, "saas_tenant_id", tenant.name)

	apps_output = _run([*bench, "--site", site_name, "list-apps"], cwd=bench_path)
	installed_apps = {line.strip() for line in apps_output.splitlines()}
	for app in APPS:
		if app not in installed_apps:
			_run([*bench, "--site", site_name, "install-app", app], cwd=bench_path)

	_set_config(bench, bench_path, site_name, "host_name", f"https://{site_name}")
	_set_config(bench, bench_path, site_name, "cookie_secure", "true", parse=True)
	_set_config(bench, bench_path, site_name, "saas_subscription_status", "Trial")
	_set_config(
		bench,
		bench_path,
		site_name,
		"firebase_web_config",
		json.dumps(firebase_settings["config"]),
		parse=True,
	)
	_set_config(
		bench,
		bench_path,
		site_name,
		"firebase_vapid_public_key",
		firebase_settings["vapid"],
	)
	_set_config(
		bench,
		bench_path,
		site_name,
		"saas_trial_expires_on",
		str(add_to_date(today(), days=tenant.trial_days)),
	)
	_set_config(bench, bench_path, site_name, "saas_owner_email", tenant.owner_email)
	_run([*bench, "--site", site_name, "migrate"], cwd=bench_path)
	_run([*bench, "--site", site_name, "enable-scheduler"], cwd=bench_path)
	_wait_for_site(site_name)
	_create_owner_and_send_invite(bench, bench_path, site_name, tenant)
	_register_domain(site_name)


def _firebase_web_settings(workspace):
	value = frappe.conf.get("saas_firebase_web_configs") or os.getenv("SAAS_FIREBASE_WEB_CONFIGS_JSON")
	try:
		configurations = value if isinstance(value, dict) else json.loads(value or "{}")
	except (TypeError, json.JSONDecodeError):
		frappe.throw(_("Tenant Firebase web configuration is invalid."))
	settings = configurations.get(workspace)
	if not isinstance(settings, dict):
		frappe.throw(_("Firebase web settings are not configured for this workspace."))
	web_config = settings.get("config")
	vapid_key = settings.get("vapid")
	required = ("projectId", "appId", "messagingSenderId", "apiKey")
	if (
		not isinstance(web_config, dict)
		or any(
			not isinstance(web_config.get(field), str) or not web_config[field].strip() for field in required
		)
		or not isinstance(vapid_key, str)
		or not vapid_key.strip()
	):
		frappe.throw(_("Firebase web settings are incomplete for this workspace."))
	return {"config": {field: web_config[field] for field in required}, "vapid": vapid_key.strip()}


@contextmanager
def _maintenance_lock():
	lock_path = Path(os.getenv("DEPLOY_LOCK_FILE", "/etc/zhrms/.deploy.lock"))
	lock_path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
	with lock_path.open("a", encoding="utf-8") as lock_file:
		fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
		try:
			yield
		finally:
			fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)


def _claim_site(bench_path, site_name, tenant_id):
	claims_dir = bench_path / "sites" / ".saas-provisioning-claims"
	if claims_dir.is_symlink():
		frappe.throw(_("Provisioning claims directory must not be a symbolic link."))
	claims_dir.mkdir(mode=0o700, exist_ok=True)
	claim_file = claims_dir / f"{site_name}.json"
	site_path = bench_path / "sites" / site_name
	if site_path.is_symlink() or claim_file.is_symlink():
		frappe.throw(_("Provisioning sites and claims must not be symbolic links."))
	if site_path.exists():
		if not claim_file.is_file():
			frappe.throw(_("An unclaimed site already uses this domain; refusing to adopt or overwrite it."))
		claim = json.loads(claim_file.read_text(encoding="utf-8"))
		if claim.get("tenant") != tenant_id:
			frappe.throw(_("The existing provisioning claim belongs to another tenant."))
		return

	fd, temporary_name = tempfile.mkstemp(prefix=".claim-", dir=claims_dir)
	try:
		with os.fdopen(fd, "w", encoding="utf-8") as temporary:
			json.dump({"tenant": tenant_id, "domain": site_name}, temporary)
			temporary.flush()
			os.fsync(temporary.fileno())
		os.chmod(temporary_name, 0o600)
		os.replace(temporary_name, claim_file)
	finally:
		if os.path.exists(temporary_name):
			os.unlink(temporary_name)


def _create_owner_and_send_invite(bench, bench_path, site_name, tenant):
	result = _run(
		[
			*bench,
			"--site",
			site_name,
			"execute",
			"hrms.api.saas_provisioning.create_tenant_owner",
			"--kwargs",
			json.dumps(
				{
					"email": tenant.owner_email,
					"first_name": frappe.db.get_value("SaaS Customer", tenant.customer, "first_name"),
					"last_name": frappe.db.get_value("SaaS Customer", tenant.customer, "last_name"),
				}
			),
		],
		cwd=bench_path,
	)
	reset_url = _extract_reset_url(result, site_name)
	frappe.sendmail(
		recipients=[tenant.owner_email],
		subject=_("Your zHRMS workspace is ready"),
		message=_(
			'Your workspace is ready at <a href="https://{0}">https://{0}</a>. '
			'Set your password using this secure, one-time link: <a href="{1}">Set password</a>.'
		).format(site_name, reset_url),
	)


def create_tenant_owner(email: str, first_name: str, last_name: str = ""):
	if not frappe.conf.get("saas_tenant_id") or frappe.local.site == (
		frappe.conf.get("saas_control_site") or os.getenv("SAAS_CONTROL_SITE")
	):
		frappe.throw(_("Owner accounts must be created on the tenant site."), frappe.PermissionError)

	email = (email or "").strip().lower()
	user_name = frappe.db.get_value("User", {"email": email}, "name")
	if user_name:
		user = frappe.get_doc("User", user_name)
		if not user.enabled or not any(role.role == "HR Manager" for role in user.roles):
			frappe.throw(
				_("An existing account cannot be adopted as the tenant owner."), frappe.PermissionError
			)
	else:
		user = frappe.get_doc(
			{
				"doctype": "User",
				"email": email,
				"first_name": first_name,
				"last_name": last_name,
				"user_type": "System User",
				"enabled": 1,
				"send_welcome_email": 0,
				"new_password": secrets.token_urlsafe(48),
				"roles": [{"role": "HR Manager"}],
			}
		)
		user.flags.no_welcome_mail = True
		user.insert(ignore_permissions=True)

	link = user._reset_password(send_email=False)
	return {"reset_url": link}


def sync_tenant_subscription(tenant_name: str):
	_require_control_site()
	tenant = frappe.get_doc("SaaS Tenant", tenant_name)
	with _maintenance_lock():
		bench_path = Path(frappe.utils.get_bench_path()).resolve()
		site_name = tenant.domain
		if not DOMAIN_PATTERN.fullmatch(site_name):
			frappe.throw(_("Tenant domain is invalid; refusing to update its subscription state."))
		config_path = bench_path / "sites" / site_name / "site_config.json"
		if not config_path.is_file():
			frappe.throw(_("Tenant site configuration is missing; subscription state was not synchronized."))
		config = json.loads(config_path.read_text(encoding="utf-8"))
		if config.get("saas_tenant_id") != tenant.name:
			frappe.throw(_("Tenant site identity does not match the control-plane record."))

		_set_config(["bench"], bench_path, site_name, "saas_subscription_status", tenant.subscription_status)
		if tenant.subscription_status == "Trial":
			if not tenant.trial_expires_on:
				frappe.throw(_("A trial end date is required before activating a trial."))
			_set_config(
				["bench"],
				bench_path,
				site_name,
				"saas_trial_expires_on",
				str(tenant.trial_expires_on),
			)


@frappe.whitelist(methods=["GET"])
def get_billing_state():
	if frappe.session.user == "Guest":
		frappe.throw(_("Please sign in."), frappe.PermissionError)
	owner = frappe.conf.get("saas_owner_email")
	if not owner or frappe.session.user.lower() != owner.lower():
		frappe.throw(_("Only the workspace owner can view billing status."), frappe.PermissionError)
	return {
		"status": frappe.conf.get("saas_subscription_status", "Trial"),
		"trial_expires_on": frappe.conf.get("saas_trial_expires_on"),
	}


def get_tenant_metrics():
	return {"employee_count": frappe.db.count("Employee", {"status": "Active"})}


def sync_control_plane_tenants():
	control_site = frappe.conf.get("saas_control_site") or os.getenv("SAAS_CONTROL_SITE")
	if not control_site:
		frappe.throw(_("SaaS control-plane site is not configured."))
	if frappe.local.site != control_site:
		return

	for name in frappe.get_all("SaaS Tenant", pluck="name", order_by="modified asc"):
		tenant = frappe.get_doc("SaaS Tenant", name)
		if (
			tenant.subscription_status == "Trial"
			and tenant.trial_expires_on
			and frappe.utils.getdate(tenant.trial_expires_on) < frappe.utils.getdate(today())
		):
			tenant.subscription_status = "Expired"
			tenant.save(ignore_permissions=True)
			frappe.get_doc(
				{
					"doctype": "SaaS Audit Event",
					"actor": "Scheduler",
					"action": "tenant-trial-expired",
					"target": tenant.name,
					"details": frappe.as_json({"trial_expires_on": str(tenant.trial_expires_on)}),
				}
			).insert(ignore_permissions=True)
			frappe.enqueue(
				"hrms.api.saas_provisioning.sync_tenant_subscription",
				tenant_name=tenant.name,
				queue="saas-provisioning",
				job_id=f"saas-expiration-{tenant.name}-{tenant.trial_expires_on}",
				enqueue_after_commit=True,
			)

		if tenant.provisioning_status != "Active":
			continue
		try:
			metrics = _read_tenant_metrics(tenant)
			tenant.employee_count = metrics["employee_count"]
			tenant.health_status = "Healthy" if _is_site_healthy(tenant.domain) else "Unhealthy"
		except (KeyError, RuntimeError, subprocess.SubprocessError, OSError, ValueError):
			tenant.health_status = "Unhealthy"
		tenant.last_health_check = now_datetime()
		tenant.save(ignore_permissions=True)
		frappe.db.commit()


def _read_tenant_metrics(tenant):
	site_name = tenant.domain
	if not DOMAIN_PATTERN.fullmatch(site_name):
		raise ValueError("Invalid tenant domain")
	config_path = Path(frappe.utils.get_bench_path()).resolve() / "sites" / site_name / "site_config.json"
	config = json.loads(config_path.read_text(encoding="utf-8"))
	if config.get("saas_tenant_id") != tenant.name:
		raise ValueError("Tenant site identity mismatch")
	result = _run(
		[
			"bench",
			"--site",
			site_name,
			"execute",
			"hrms.api.saas_provisioning.get_tenant_metrics",
			"--kwargs",
			"{}",
		],
		cwd=Path(frappe.utils.get_bench_path()).resolve(),
	)
	for line in reversed(result.splitlines()):
		try:
			metrics = json.loads(line)
		except json.JSONDecodeError:
			continue
		if isinstance(metrics, dict) and isinstance(metrics.get("employee_count"), int):
			return metrics
	raise ValueError("Tenant metrics response is invalid")


def enqueue_queued_provisioning_jobs():
	control_site = frappe.conf.get("saas_control_site") or os.getenv("SAAS_CONTROL_SITE")
	if not control_site:
		frappe.throw(_("SaaS control-plane site is not configured."))
	if frappe.local.site != control_site:
		return

	for job in frappe.get_all(
		"SaaS Provisioning Job",
		filters={"status": "Queued"},
		fields=["name", "attempts"],
		order_by="creation asc",
		limit_page_length=100,
	):
		frappe.enqueue(
			"hrms.api.saas_provisioning.process_job",
			job_name=job.name,
			queue="saas-provisioning",
			timeout=3600,
			job_id=f"saas-provision-{job.name}-attempt-{job.attempts + 1}",
			deduplicate=True,
			enqueue_after_commit=True,
		)

	stale_before = now_datetime() - timedelta(minutes=45)
	for job_name in frappe.get_all(
		"SaaS Provisioning Job",
		filters={"status": "Running", "started_at": ["<", stale_before]},
		pluck="name",
		limit_page_length=100,
	):
		job = frappe.get_doc("SaaS Provisioning Job", job_name)
		frappe.db.get_value("SaaS Provisioning Job", job.name, "name", for_update=True)
		job.reload()
		if job.status != "Running" or not job.started_at or get_datetime(job.started_at) >= stale_before:
			continue
		job.status = "Queued"
		job.last_error = _("Previous worker stopped; safe retry queued.")
		job.save(ignore_permissions=True)
		tenant = frappe.get_doc("SaaS Tenant", job.tenant)
		tenant.provisioning_status = "Queued"
		tenant.save(ignore_permissions=True)
		frappe.get_doc(
			{
				"doctype": "SaaS Audit Event",
				"actor": "Scheduler",
				"action": "stale-provisioning-requeued",
				"target": tenant.name,
				"details": frappe.as_json({"job": job.name, "attempts": job.attempts}),
			}
		).insert(ignore_permissions=True)
		frappe.db.commit()


def _is_site_healthy(site_name):
	request = urllib.request.Request(
		"http://backend:8000/api/method/ping",
		headers={"Host": site_name},
	)
	try:
		with urllib.request.urlopen(request, timeout=5) as response:
			return response.status == 200
	except (urllib.error.URLError, TimeoutError):
		return False


def _extract_reset_url(result, site_name):
	for line in reversed(result.splitlines()):
		match = re.search(r"https://[^\s'\"}]+", line)
		if not match:
			continue
		url = match.group(0)
		parsed = urlparse(url)
		if (
			parsed.scheme == "https"
			and parsed.netloc == site_name
			and parsed.path == "/update-password"
			and parse_qs(parsed.query).get("key")
		):
			return url
	frappe.throw(_("Tenant password-reset link could not be verified; refusing activation."))


def _run(command, cwd):
	result = subprocess.run(
		command,
		cwd=cwd,
		check=False,
		capture_output=True,
		text=True,
		timeout=1800,
	)
	if result.returncode:
		raise RuntimeError(f"Command failed with exit code {result.returncode}")
	return result.stdout


def _set_config(bench, cwd, site_name, key, value, parse=False):
	command = [*bench, "--site", site_name, "set-config", key, value]
	if parse:
		command.append("--parse")
	_run(command, cwd=cwd)


def _wait_for_site(site_name):
	deadline = time.monotonic() + 180
	while time.monotonic() < deadline:
		request = urllib.request.Request(
			"http://backend:8000/api/method/ping",
			headers={"Host": site_name},
		)
		try:
			with urllib.request.urlopen(request, timeout=5) as response:
				if response.status == 200:
					return
		except (urllib.error.URLError, TimeoutError):
			time.sleep(3)
	frappe.throw(_("Tenant health check did not succeed; the domain will not be registered."))


def _register_domain(domain):
	registry_value = os.getenv("TENANT_REGISTRY_FILE", "/etc/zhrms/tenant-domains.txt")
	registry = Path(registry_value)
	if not DOMAIN_PATTERN.fullmatch(domain) or registry.is_symlink() or not registry.is_file():
		frappe.throw(_("Tenant domain registry is unavailable or invalid."))

	lock_path = registry.with_name(f"{registry.name}.lock")
	with lock_path.open("a", encoding="utf-8") as lock_file:
		fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
		lines = registry.read_text(encoding="utf-8").splitlines()
		registered = {
			line.strip().lower() for line in lines if line.strip() and not line.lstrip().startswith("#")
		}
		if domain in registered:
			return

		contents = "\n".join([*lines, domain]).rstrip() + "\n"
		fd, temporary_name = tempfile.mkstemp(prefix=f".{registry.name}.", dir=registry.parent)
		try:
			with os.fdopen(fd, "w", encoding="utf-8") as temporary:
				temporary.write(contents)
				temporary.flush()
				os.fsync(temporary.fileno())
			os.chmod(temporary_name, registry.stat().st_mode & 0o777)
			os.replace(temporary_name, registry)
		finally:
			if os.path.exists(temporary_name):
				os.unlink(temporary_name)
