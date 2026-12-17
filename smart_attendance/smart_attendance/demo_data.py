import math
import os

import frappe
from frappe import _
from frappe.utils import today


COMPANY_NAME = "THE AFTER HRMS Demo Private Limited"

DEMO_EMPLOYEES = [
	{
		"email": "riya.sharma@example.com",
		"first_name": "Riya",
		"last_name": "Sharma",
		"gender": "Female",
		"date_of_birth": "1990-04-12",
		"date_of_joining": "2022-04-01",
		"roles": ["HR Manager", "HR User", "Employee"],
	},
	{
		"email": "arjun.mehta@example.com",
		"first_name": "Arjun",
		"last_name": "Mehta",
		"gender": "Male",
		"date_of_birth": "1988-09-06",
		"date_of_joining": "2021-08-16",
		"roles": ["HR User", "Employee"],
	},
	{
		"email": "ananya.rao@example.com",
		"first_name": "Ananya",
		"last_name": "Rao",
		"gender": "Female",
		"date_of_birth": "1998-02-20",
		"date_of_joining": "2024-06-03",
		"roles": ["Employee"],
	},
]


def create_demo_data(password: str) -> dict:
	if not password or len(password) < 20:
		frappe.throw(_("Use a generated demo password with at least 20 characters."))

	ensure_demo_fixtures()
	company = ensure_demo_company()
	frappe.defaults.set_global_default("company", company)
	frappe.defaults.set_global_default("currency", "INR")
	created = []
	employees = {}

	for data in DEMO_EMPLOYEES:
		user = ensure_demo_user(data, password)
		employee = frappe.db.get_value("Employee", {"user_id": user}, "name")
		if not employee:
			doc = frappe.get_doc(
				{
					"doctype": "Employee",
					"first_name": data["first_name"],
					"last_name": data["last_name"],
					"gender": data["gender"],
					"date_of_birth": data["date_of_birth"],
					"date_of_joining": data["date_of_joining"],
					"status": "Active",
					"company": company,
					"user_id": user,
				}
			).insert(ignore_permissions=True)
			employee = doc.name
			created.append(employee)
		employees[data["email"]] = employee

	employee_doc = frappe.get_doc("Employee", employees["ananya.rao@example.com"])
	if not employee_doc.reports_to:
		employee_doc.reports_to = employees["arjun.mehta@example.com"]
		employee_doc.save(ignore_permissions=True)

	frappe.db.commit()
	ensure_demo_attendance(employees)
	return {
		"company": company,
		"currency": frappe.db.get_value("Company", company, "default_currency"),
		"employees": list(employees.values()),
		"created_employees": created,
	}


def create_demo_data_from_environment() -> dict:
	password = os.environ.pop("HRMS_DEMO_PASSWORD", "")
	return create_demo_data(password)


def ensure_demo_company() -> str:
	if company := frappe.db.exists("Company", {"company_name": COMPANY_NAME}):
		return company

	from erpnext.setup.setup_wizard.setup_wizard import setup_company

	setup_company(
		frappe._dict(
			{
				"fy_start_date": "2026-04-01",
				"fy_end_date": "2027-03-31",
				"company_name": COMPANY_NAME,
				"company_abbr": "TAH",
				"country": "India",
				"currency": "INR",
				"chart_of_accounts": "India - Chart of Accounts",
				"domain": "Services",
			}
		)
	)
	return frappe.db.get_value("Company", {"company_name": COMPANY_NAME}, "name")


def ensure_demo_fixtures() -> None:
	from erpnext.setup.setup_wizard.operations.install_fixtures import install

	install("India")
	for gender in ("Female", "Male"):
		if not frappe.db.exists("Gender", gender):
			frappe.get_doc({"doctype": "Gender", "gender": gender}).insert(ignore_permissions=True)


def ensure_demo_attendance(employees: dict | None = None) -> None:
	location = _get_demo_office_config()
	location_name = location.location_name
	previous_location = "THE AFTER Demo Office - Bengaluru"
	if (
		frappe.db.exists("Shift Location", previous_location)
		and previous_location != location_name
		and not frappe.db.exists("Shift Location", location_name)
	):
		frappe.rename_doc("Shift Location", previous_location, location_name, force=True)

	if frappe.db.exists("Shift Location", location_name):
		shift_location = frappe.get_doc("Shift Location", location_name)
		shift_location.latitude = location.latitude
		shift_location.longitude = location.longitude
		shift_location.checkin_radius = location.radius_m
		shift_location.save(ignore_permissions=True)
	else:
		frappe.get_doc(
			{
				"doctype": "Shift Location",
				"location_name": location_name,
				"latitude": location.latitude,
				"longitude": location.longitude,
				"checkin_radius": location.radius_m,
			}
		).insert(ignore_permissions=True)

	shifts = {
		"Demo Day Shift": ("09:00:00", "17:00:00"),
		"Demo Late Shift": ("12:00:00", "20:00:00"),
	}
	for shift_name, (start_time, end_time) in shifts.items():
		if not frappe.db.exists("Shift Type", shift_name):
			frappe.get_doc(
				{
					"doctype": "Shift Type",
					"name": shift_name,
					"start_time": start_time,
					"end_time": end_time,
					"determine_check_in_and_check_out": "Strictly based on Log Type in Employee Checkin",
					"working_hours_calculation_based_on": "First Check-in and Last Check-out",
				}
			).insert(ignore_permissions=True)

	assignments = {
		"riya.sharma@example.com": "Demo Day Shift",
		"arjun.mehta@example.com": "Demo Late Shift",
		"ananya.rao@example.com": "Demo Day Shift",
	}
	if employees:
		for email, shift_name in assignments.items():
			employee = employees[email]
			if frappe.db.exists("Shift Assignment", {"employee": employee, "start_date": today()}):
				continue
			assignment = frappe.get_doc(
				{
					"doctype": "Shift Assignment",
					"employee": employee,
					"shift_type": shift_name,
					"shift_location": location_name,
					"start_date": today(),
				}
			).insert(ignore_permissions=True)
			assignment.submit()

	settings = frappe.get_single("HR Settings")
	settings.allow_employee_checkin_from_mobile_app = 1
	settings.allow_geolocation_tracking = 1
	settings.save(ignore_permissions=True)


def reconfigure_demo_attendance_from_site_config() -> None:
	ensure_demo_attendance()


def _get_demo_office_config() -> dict:
	location_name = frappe.conf.get("smart_attendance_demo_location_name")
	latitude = frappe.conf.get("smart_attendance_demo_latitude")
	longitude = frappe.conf.get("smart_attendance_demo_longitude")
	radius_m = frappe.conf.get("smart_attendance_demo_radius_m")
	if not all((location_name, latitude is not None, longitude is not None, radius_m is not None)):
		frappe.throw(
			_("Set the authorized demo office name, coordinates, and radius in site configuration.")
		)

	try:
		latitude = float(latitude)
		longitude = float(longitude)
		radius_m = int(radius_m)
	except (TypeError, ValueError):
		frappe.throw(_("Demo office coordinates and radius must be numeric."))
	if (
		not math.isfinite(latitude)
		or not math.isfinite(longitude)
		or not -90 <= latitude <= 90
		or not -180 <= longitude <= 180
		or radius_m <= 0
	):
		frappe.throw(_("Demo office coordinates or radius are out of range."))

	return frappe._dict(
		location_name=location_name,
		latitude=latitude,
		longitude=longitude,
		radius_m=radius_m,
	)


def ensure_demo_user(data: dict, password: str) -> str:
	email = data["email"]
	existing_user = frappe.db.get_value("User", {"email": email}, "name")
	if existing_user:
		return existing_user

	user = frappe.get_doc(
		{
			"doctype": "User",
			"email": email,
			"first_name": data["first_name"],
			"last_name": data["last_name"],
			"user_type": "System User",
			"enabled": 1,
			"send_welcome_email": 0,
			"new_password": password,
			"roles": [{"role": role} for role in data["roles"]],
		}
	)
	user.insert(ignore_permissions=True)
	return user.name
