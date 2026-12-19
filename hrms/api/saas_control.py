import hashlib
import hmac
import html
import os
import re
import secrets
from datetime import timedelta
from urllib.parse import quote

import frappe
from frappe import _
from frappe.rate_limiter import rate_limit
from frappe.utils import add_to_date, get_datetime, now_datetime, today

RESERVED_WORKSPACES = {
	"admin",
	"api",
	"assets",
	"control",
	"mail",
	"status",
	"support",
	"www",
}
DOMAIN_PATTERN = re.compile(
	r"(?=.{1,253}\Z)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+" r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\Z"
)
WORKSPACE_PATTERN = re.compile(r"^[a-z0-9](?:[a-z0-9-]{1,30}[a-z0-9])$")
GENERIC_REGISTRATION_MESSAGE = _("If the details are eligible, an email verification link will be sent.")


def _require_control_site():
	control_site = frappe.conf.get("saas_control_site") or os.getenv("SAAS_CONTROL_SITE")
	if not control_site or frappe.local.site != control_site:
		frappe.throw(_("SaaS control-plane operations are unavailable on this site."), frappe.PermissionError)


def _configured_tenant_domain():
	domain = (frappe.conf.get("saas_tenant_domain") or os.getenv("SAAS_TENANT_DOMAIN") or "").strip().lower()
	if not DOMAIN_PATTERN.fullmatch(domain):
		frappe.throw(_("Tenant domain configuration is missing or invalid."), frappe.ValidationError)
	return domain


def _normalize_workspace(workspace: str) -> str:
	if not isinstance(workspace, str):
		frappe.throw(_("Workspace name is invalid."))
	workspace = workspace.strip().lower()
	if (
		not WORKSPACE_PATTERN.fullmatch(workspace)
		or ".." in workspace
		or "--" in workspace
		or workspace in RESERVED_WORKSPACES
	):
		frappe.throw(_("Use 3-32 lowercase letters, numbers, or single hyphens for the workspace name."))
	control_site = frappe.conf.get("saas_control_site") or os.getenv("SAAS_CONTROL_SITE") or ""
	if control_site.split(".", 1)[0].lower() == workspace:
		frappe.throw(_("That workspace name is reserved for the control plane."))
	return workspace


def _has_outgoing_email():
	return frappe.db.exists(
		"Email Account",
		{"enable_outgoing": 1, "default_outgoing": 1},
	)


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=5, seconds=60)
def register_customer(
	email: str,
	first_name: str,
	company_name: str,
	workspace: str,
	last_name: str = "",
):
	_require_control_site()
	if not _has_outgoing_email():
		frappe.throw(_("Customer registration is unavailable until outgoing email is configured."))

	email = (email or "").strip().lower()
	first_name = (first_name or "").strip()
	last_name = (last_name or "").strip()
	company_name = (company_name or "").strip()
	workspace = _normalize_workspace(workspace)
	domain = _configured_tenant_domain()

	if (
		not email
		or len(email) > 140
		or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email)
		or not first_name
		or len(first_name) > 140
		or len(last_name) > 140
		or not company_name
		or len(company_name) > 140
	):
		frappe.throw(_("Enter a valid email address, name, and company name."))

	if frappe.db.exists("User", email):
		return {"message": GENERIC_REGISTRATION_MESSAGE}
	if frappe.db.exists("SaaS Customer", {"email": email}):
		return {"message": GENERIC_REGISTRATION_MESSAGE}

	token = secrets.token_urlsafe(32)
	customer = frappe.get_doc(
		{
			"doctype": "SaaS Customer",
			"email": email,
			"first_name": first_name,
			"last_name": last_name,
			"company_name": company_name,
			"workspace_slug": workspace,
			"status": "Pending Verification",
			"verification_token_hash": hashlib.sha256(token.encode()).hexdigest(),
			"verification_expires_at": add_to_date(now_datetime(), hours=24),
		}
	)

	try:
		customer.insert(ignore_permissions=True)
		tenant = frappe.get_doc(
			{
				"doctype": "SaaS Tenant",
				"workspace_slug": workspace,
				"domain": f"{workspace}.{domain}",
				"customer": customer.name,
				"owner_email": email,
				"company_name": company_name,
				"provisioning_status": "Pending Verification",
				"subscription_status": "Pending",
				"trial_days": 15,
			}
		).insert(ignore_permissions=True)
		customer.db_set("tenant", tenant.name, update_modified=False)
	except frappe.DuplicateEntryError:
		frappe.db.rollback()
		return {"message": _("That workspace could not be reserved. Choose another workspace name.")}

	public_url = (frappe.conf.get("saas_public_url") or os.getenv("SAAS_PUBLIC_URL") or "").rstrip("/")
	if not public_url.startswith("https://"):
		frappe.throw(_("The secure public website URL is not configured."))
	verification_url = (
		f"{public_url}/verify-email?email={quote(email, safe='')}&token={quote(token, safe='')}"
	)
	frappe.sendmail(
		recipients=[email],
		subject=_("Verify your zHRMS account"),
		message=_(
			"Hello {0},<br><br>Verify your email address to continue setting up your workspace: "
			'<a href="{1}">Verify email</a><br><br>This link expires in 24 hours.'
		).format(html.escape(first_name), verification_url),
	)
	_record_audit("customer-registration-requested", customer.name, {"workspace": workspace})

	return {"message": GENERIC_REGISTRATION_MESSAGE}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=5, seconds=60)
def verify_customer_email(email: str, token: str, password: str):
	_require_control_site()
	email = (email or "").strip().lower()
	if not email or not token or not isinstance(password, str) or len(password) < 12:
		frappe.throw(_("The verification link or password is invalid."))

	customer_name = frappe.db.get_value(
		"SaaS Customer",
		{"email": email, "status": "Pending Verification"},
		"name",
	)
	if not customer_name:
		frappe.throw(_("The verification link is invalid or has expired."), frappe.PermissionError)

	customer = frappe.get_doc("SaaS Customer", customer_name)
	expected = customer.verification_token_hash or ""
	actual = hashlib.sha256(token.encode()).hexdigest()
	if (
		not hmac.compare_digest(expected, actual)
		or not customer.verification_expires_at
		or get_datetime(customer.verification_expires_at) <= now_datetime()
	):
		frappe.throw(_("The verification link is invalid or has expired."), frappe.PermissionError)
	if frappe.db.exists("User", email):
		frappe.throw(_("This account cannot be activated. Contact support."), frappe.PermissionError)

	user = frappe.get_doc(
		{
			"doctype": "User",
			"email": email,
			"first_name": customer.first_name,
			"last_name": customer.last_name,
			"user_type": "Website User",
			"enabled": 1,
			"new_password": password,
		}
	).insert(ignore_permissions=True)

	tenant = frappe.get_doc("SaaS Tenant", customer.tenant)
	tenant.trial_days = _default_trial_days()
	tenant.provisioning_status = "Queued"
	tenant.save(ignore_permissions=True)

	job = frappe.get_doc(
		{
			"doctype": "SaaS Provisioning Job",
			"idempotency_key": tenant.name,
			"tenant": tenant.name,
			"status": "Queued",
		}
	).insert(ignore_permissions=True)

	customer.user = user.name
	customer.status = "Active"
	customer.verified_at = now_datetime()
	customer.verification_token_hash = ""
	customer.verification_expires_at = None
	customer.save(ignore_permissions=True)
	_record_audit("customer-email-verified", customer.name, {"workspace": tenant.name})

	frappe.enqueue(
		"hrms.api.saas_provisioning.process_job",
		job_name=job.name,
		queue="saas-provisioning",
		timeout=3600,
		job_id=f"saas-provision-{job.name}-attempt-1",
		enqueue_after_commit=True,
	)
	return {"message": _("Email verified. Workspace provisioning has started.")}


def _default_trial_days():
	try:
		days = int(frappe.conf.get("saas_default_trial_days") or os.getenv("SAAS_DEFAULT_TRIAL_DAYS") or 15)
	except (TypeError, ValueError):
		frappe.throw(_("The configured trial duration is invalid."))
	if not 1 <= days <= 90:
		frappe.throw(_("The configured trial duration must be from 1 to 90 days."))
	return days


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=3, seconds=60)
def request_password_reset(email: str):
	_require_control_site()
	email = (email or "").strip().lower()
	customer = frappe.db.get_value(
		"SaaS Customer",
		{"email": email, "status": "Active"},
		"user",
	)
	if customer and frappe.db.get_value("User", customer, "enabled"):
		user = frappe.get_doc("User", customer)
		user.validate_reset_password()
		user._reset_password(send_email=True)
	return {"message": _("If the account is eligible, password-reset instructions will be sent.")}


@frappe.whitelist(methods=["GET"])
def get_customer_workspace():
	_require_control_site()
	if frappe.session.user == "Guest":
		frappe.throw(_("Please sign in."), frappe.PermissionError)
	customer_name = frappe.db.get_value("SaaS Customer", {"user": frappe.session.user}, "name")
	if not customer_name:
		frappe.throw(_("No customer workspace is linked to this account."), frappe.PermissionError)
	tenant = frappe.db.get_value(
		"SaaS Tenant",
		{"customer": customer_name},
		[
			"name",
			"domain",
			"provisioning_status",
			"subscription_status",
			"trial_started_on",
			"trial_expires_on",
			"health_status",
		],
		as_dict=True,
	)
	if not tenant:
		frappe.throw(_("No workspace is linked to this account."), frappe.DoesNotExistError)
	return tenant


def _require_super_admin():
	_require_control_site()
	configured = frappe.conf.get("saas_super_admin_emails") or os.getenv("SAAS_SUPER_ADMIN_EMAILS") or ""
	admin_emails = {address.strip().lower() for address in configured.split(",") if address.strip()}
	if frappe.session.user != "Administrator" and frappe.session.user.lower() not in admin_emails:
		frappe.throw(_("SaaS administrator access is required."), frappe.PermissionError)


def _record_audit(action, target, details):
	frappe.get_doc(
		{
			"doctype": "SaaS Audit Event",
			"actor": frappe.session.user or "Guest",
			"action": action,
			"target": target,
			"details": frappe.as_json(details),
		}
	).insert(ignore_permissions=True)


@frappe.whitelist(methods=["GET"])
def get_admin_overview():
	_require_super_admin()
	return {
		"customers": frappe.get_all(
			"SaaS Customer",
			fields=["name", "email", "company_name", "workspace_slug", "status", "verified_at"],
			order_by="creation desc",
			limit_page_length=500,
		),
		"tenants": frappe.get_all(
			"SaaS Tenant",
			fields=[
				"name",
				"domain",
				"provisioning_status",
				"subscription_status",
				"trial_expires_on",
				"employee_count",
				"health_status",
			],
			order_by="creation desc",
			limit_page_length=500,
		),
		"jobs": frappe.get_all(
			"SaaS Provisioning Job",
			fields=["name", "tenant", "status", "attempts", "last_error", "started_at", "finished_at"],
			order_by="creation desc",
			limit_page_length=500,
		),
		"audit_events": frappe.get_all(
			"SaaS Audit Event",
			fields=["name", "actor", "action", "target", "details", "creation"],
			order_by="creation desc",
			limit_page_length=500,
		),
	}


@frappe.whitelist(methods=["POST"])
def set_tenant_subscription(tenant: str, status: str, trial_days: int | None = None):
	_require_super_admin()
	if status not in {"Trial", "Active", "Expired", "Suspended"}:
		frappe.throw(_("Subscription status is invalid."))
	doc = frappe.get_doc("SaaS Tenant", tenant)
	if doc.provisioning_status != "Active":
		frappe.throw(_("Subscription changes require a successfully provisioned tenant."))
	previous_status = doc.subscription_status
	if status == "Trial":
		try:
			days = int(trial_days or doc.trial_days or 15)
		except (TypeError, ValueError):
			frappe.throw(_("Trial duration must be a whole number."))
		if not 1 <= days <= 365:
			frappe.throw(_("Trial duration must be from 1 to 365 days."))
		doc.trial_days = days
		start = frappe.utils.getdate(doc.trial_expires_on) if doc.trial_expires_on else today()
		if start < frappe.utils.getdate(today()):
			start = today()
		doc.trial_started_on = doc.trial_started_on or start
		doc.trial_expires_on = add_to_date(start, days=days)
	doc.subscription_status = status
	doc.save(ignore_permissions=True)
	_record_audit(
		"tenant-subscription-updated",
		doc.name,
		{"previous_status": previous_status, "status": status, "trial_days": doc.trial_days},
	)
	frappe.enqueue(
		"hrms.api.saas_provisioning.sync_tenant_subscription",
		tenant_name=doc.name,
		queue="saas-provisioning",
		job_id=f"saas-subscription-{doc.name}-{now_datetime().timestamp()}",
		enqueue_after_commit=True,
	)
	return {"tenant": doc.name, "status": doc.subscription_status}


@frappe.whitelist(methods=["POST"])
def retry_provisioning(tenant: str):
	_require_super_admin()
	doc = frappe.get_doc("SaaS Tenant", tenant)
	if doc.provisioning_status != "Failed":
		frappe.throw(_("Only failed tenant provisioning can be retried."))
	job_name = frappe.db.get_value("SaaS Provisioning Job", {"tenant": tenant}, "name")
	if not job_name:
		frappe.throw(_("No provisioning job exists for this tenant."))
	job = frappe.get_doc("SaaS Provisioning Job", job_name)
	if job.status not in {"Failed", "Queued"}:
		frappe.throw(_("The provisioning job is not in a retryable state."))
	job.status = "Queued"
	job.last_error = ""
	job.save(ignore_permissions=True)
	doc.provisioning_status = "Queued"
	doc.save(ignore_permissions=True)
	frappe.enqueue(
		"hrms.api.saas_provisioning.process_job",
		job_name=job.name,
		queue="saas-provisioning",
		timeout=3600,
		job_id=f"saas-provision-{job.name}-attempt-{job.attempts + 1}",
		enqueue_after_commit=True,
	)
	_record_audit("tenant-provisioning-retried", tenant, {"job": job.name})
	return {"tenant": tenant, "status": doc.provisioning_status}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=3, seconds=60)
def submit_contact_request(name: str, email: str, message: str):
	_require_control_site()
	recipient = frappe.conf.get("saas_contact_email") or os.getenv("SAAS_CONTACT_EMAIL")
	if not recipient:
		frappe.throw(_("Contact requests are unavailable until a support email is configured."))
	name = (name or "").strip()
	email = (email or "").strip()
	message = (message or "").strip()
	if (
		not name
		or len(name) > 140
		or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email)
		or not message
		or len(message) > 5000
	):
		frappe.throw(_("Enter a valid name, email address, and message."))
	frappe.sendmail(
		recipients=[recipient],
		reply_to=email,
		subject=_("zHRMS website enquiry"),
		message=_("Name: {0}<br>Email: {1}<br><br>{2}").format(
			html.escape(name),
			html.escape(email),
			html.escape(message).replace("\n", "<br>"),
		),
	)
	return {"message": _("Your enquiry has been sent.")}


def enforce_tenant_subscription():
	request = getattr(frappe.local, "request", None)
	if not request or frappe.session.user == "Guest":
		return

	control_site = frappe.conf.get("saas_control_site") or os.getenv("SAAS_CONTROL_SITE")
	if control_site and frappe.local.site == control_site:
		return

	status = frappe.conf.get("saas_subscription_status")
	if status not in {"Expired", "Suspended"} and not (
		status == "Trial"
		and frappe.conf.get("saas_trial_expires_on")
		and frappe.utils.getdate() > frappe.utils.getdate(frappe.conf.get("saas_trial_expires_on"))
	):
		return

	allowed_paths = {
		"/login",
		"/update-password",
		"/api/method/login",
		"/api/method/logout",
		"/api/method/frappe.core.doctype.user.user.update_password",
		"/api/method/hrms.api.saas_provisioning.get_billing_state",
	}
	if request.path not in allowed_paths:
		frappe.throw(
			_("This workspace is {0}. Contact your SaaS administrator to restore access.").format(
				_(status.lower())
			),
			frappe.PermissionError,
		)
