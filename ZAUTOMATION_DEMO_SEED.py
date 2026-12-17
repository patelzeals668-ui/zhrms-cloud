"""Idempotently seed the local Zautomation HRMS demonstration site.

Run from the site's Bench console as Administrator:
    exec(open("/workspace/ZAUTOMATION_DEMO_SEED.py", encoding="utf-8").read())
"""

import csv
import json
import secrets
import string
import traceback
from datetime import date, datetime, time, timedelta
from pathlib import Path

import frappe
from frappe.utils import getdate, now_datetime, today as frappe_today
from frappe.utils.password import update_password


COMPANY = "Zautomation"
DEMO_DOMAIN = "zautomation.example.com"
DEMO_LOCATION = (12.9716, 77.5946)
EXISTING_EMPLOYEE = "HR-EMP-00004"
PROJECT_NAMES = [
    "Pharmaceutical SCADA Integration",
    "PLC Control Panel Development",
    "Temperature Monitoring System",
    "Instrument Calibration Project",
    "Industrial Drive Commissioning",
    "Manufacturing Process Automation",
    "Energy Monitoring System",
    "HMI Development and Retrofit",
]


def _today():
    return getdate(frappe_today())


ROSTER = [
    {
        "first": "Zeals",
        "last": "Patel",
        "department": "Purchase & Inventory",
        "designation": "Purchase Manager",
        "shift": "General Office B",
        "salary": 32000,
        "manager": "Operations Manager",
        "existing": True,
        "department_manager": True,
        "roles": ["Purchase Manager", "Leave Approver", "Expense Approver"],
    },
    {
        "first": "Ananya",
        "last": "Rao",
        "department": "Management",
        "designation": "Managing Director",
        "shift": "General Office A",
        "salary": 90000,
        "manager": "HR Manager",
        "department_manager": True,
        "roles": ["Leave Approver", "Expense Approver"],
    },
    {
        "first": "Vikram",
        "last": "Mehta",
        "department": "Management",
        "designation": "Operations Manager",
        "shift": "General Office A",
        "salary": 76000,
        "manager": "Ananya Rao",
        "department_manager": True,
        "roles": ["Leave Approver", "Expense Approver"],
    },
    {
        "first": "Kavya",
        "last": "Nair",
        "department": "HR & Administration",
        "designation": "HR Manager",
        "shift": "General Office A",
        "salary": 35000,
        "manager": "Vikram Mehta",
        "department_manager": True,
        "roles": ["HR User", "HR Manager", "Leave Approver", "Expense Approver"],
    },
    {
        "first": "Rohan",
        "last": "Kulkarni",
        "department": "HR & Administration",
        "designation": "HR Operations Specialist",
        "shift": "General Office A",
        "salary": 24000,
        "manager": "Kavya Nair",
    },
    {
        "first": "Meera",
        "last": "Iyer",
        "department": "Accounts & Finance",
        "designation": "Accounts Manager",
        "shift": "General Office B",
        "salary": 35000,
        "manager": "Vikram Mehta",
        "department_manager": True,
        "roles": ["Accounts User", "Accounts Manager", "Payroll Manager", "Leave Approver", "Expense Approver"],
    },
    {
        "first": "Arjun",
        "last": "Shah",
        "department": "Accounts & Finance",
        "designation": "Payroll Officer",
        "shift": "General Office B",
        "salary": 28000,
        "manager": "Meera Iyer",
        "roles": ["Accounts User"],
    },
    {
        "first": "Neel",
        "last": "Desai",
        "department": "PLC, HMI & SCADA Engineering",
        "designation": "Lead PLC Programmer",
        "shift": "Engineering & Field Service",
        "salary": 52000,
        "manager": "Vikram Mehta",
        "department_manager": True,
        "roles": ["Leave Approver", "Expense Approver"],
    },
    {
        "first": "Tanvi",
        "last": "Rao",
        "department": "PLC, HMI & SCADA Engineering",
        "designation": "PLC Programmer",
        "shift": "Engineering & Field Service",
        "salary": 34000,
        "manager": "Neel Desai",
    },
    {
        "first": "Kabir",
        "last": "Mehta",
        "department": "PLC, HMI & SCADA Engineering",
        "designation": "Automation Engineer",
        "shift": "Engineering & Field Service",
        "salary": 33000,
        "manager": "Neel Desai",
    },
    {
        "first": "Aditi",
        "last": "Shah",
        "department": "PLC, HMI & SCADA Engineering",
        "designation": "HMI Engineer",
        "shift": "Engineering & Field Service",
        "salary": 32000,
        "manager": "Neel Desai",
    },
    {
        "first": "Ishaan",
        "last": "Patel",
        "department": "PLC, HMI & SCADA Engineering",
        "designation": "SCADA Engineer",
        "shift": "Engineering & Field Service",
        "salary": 31000,
        "manager": "Neel Desai",
    },
    {
        "first": "Mira",
        "last": "Joshi",
        "department": "PLC, HMI & SCADA Engineering",
        "designation": "Automation Engineer",
        "shift": "Engineering & Field Service",
        "salary": 29000,
        "manager": "Neel Desai",
    },
    {
        "first": "Dev",
        "last": "Kulkarni",
        "department": "Instrumentation & Calibration",
        "designation": "Lead Instrumentation Engineer",
        "shift": "Engineering & Field Service",
        "salary": 42000,
        "manager": "Vikram Mehta",
        "department_manager": True,
        "roles": ["Leave Approver", "Expense Approver"],
    },
    {
        "first": "Sana",
        "last": "Iyer",
        "department": "Instrumentation & Calibration",
        "designation": "Calibration Technician",
        "shift": "Engineering & Field Service",
        "salary": 24000,
        "manager": "Dev Kulkarni",
    },
    {
        "first": "Aarav",
        "last": "Nair",
        "department": "Instrumentation & Calibration",
        "designation": "Calibration Technician",
        "shift": "Engineering & Field Service",
        "salary": 22000,
        "manager": "Dev Kulkarni",
    },
    {
        "first": "Priya",
        "last": "Rao",
        "department": "Instrumentation & Calibration",
        "designation": "Instrumentation Engineer",
        "shift": "Engineering & Field Service",
        "salary": 33000,
        "manager": "Dev Kulkarni",
    },
    {
        "first": "Ritesh",
        "last": "Shah",
        "department": "Field Service & Commissioning",
        "designation": "Commissioning Manager",
        "shift": "Engineering & Field Service",
        "salary": 45000,
        "manager": "Vikram Mehta",
        "department_manager": True,
        "roles": ["Leave Approver", "Expense Approver"],
    },
    {
        "first": "Pooja",
        "last": "Mehta",
        "department": "Field Service & Commissioning",
        "designation": "Commissioning Engineer",
        "shift": "Engineering & Field Service",
        "salary": 32000,
        "manager": "Ritesh Shah",
    },
    {
        "first": "Nikhil",
        "last": "Joshi",
        "department": "Field Service & Commissioning",
        "designation": "Field Service Engineer",
        "shift": "Engineering & Field Service",
        "salary": 29000,
        "manager": "Ritesh Shah",
    },
    {
        "first": "Rhea",
        "last": "Kulkarni",
        "department": "Field Service & Commissioning",
        "designation": "Commissioning Engineer",
        "shift": "Engineering & Field Service",
        "salary": 27000,
        "manager": "Ritesh Shah",
    },
    {
        "first": "Om",
        "last": "Desai",
        "department": "Field Service & Commissioning",
        "designation": "Field Service Technician",
        "shift": "Engineering & Field Service",
        "salary": 23000,
        "manager": "Ritesh Shah",
    },
    {
        "first": "Karan",
        "last": "Patel",
        "department": "Electrical & Panel Engineering",
        "designation": "Lead Electrical Engineer",
        "shift": "Engineering & Field Service",
        "salary": 43000,
        "manager": "Vikram Mehta",
        "department_manager": True,
        "roles": ["Leave Approver", "Expense Approver"],
    },
    {
        "first": "Isha",
        "last": "Shah",
        "department": "Electrical & Panel Engineering",
        "designation": "Senior Panel Engineer",
        "shift": "Engineering & Field Service",
        "salary": 35000,
        "manager": "Karan Patel",
    },
    {
        "first": "Manav",
        "last": "Iyer",
        "department": "Electrical & Panel Engineering",
        "designation": "Panel Design Engineer",
        "shift": "Engineering & Field Service",
        "salary": 30000,
        "manager": "Karan Patel",
    },
    {
        "first": "Aditya",
        "last": "Rao",
        "department": "Sales & Business Development",
        "designation": "Sales Manager",
        "shift": "General Office B",
        "salary": 35000,
        "manager": "Vikram Mehta",
        "department_manager": True,
        "roles": ["Sales User", "Sales Manager", "Leave Approver", "Expense Approver"],
    },
    {
        "first": "Diya",
        "last": "Desai",
        "department": "Sales & Business Development",
        "designation": "Technical Sales Engineer",
        "shift": "General Office B",
        "salary": 30000,
        "manager": "Aditya Rao",
        "roles": ["Sales User"],
    },
    {
        "first": "Yash",
        "last": "Mehta",
        "department": "Sales & Business Development",
        "designation": "Technical Sales Engineer",
        "shift": "General Office B",
        "salary": 28000,
        "manager": "Aditya Rao",
        "roles": ["Sales User"],
    },
    {
        "first": "Nisha",
        "last": "Kapoor",
        "department": "Purchase & Inventory",
        "designation": "Purchase & Inventory Coordinator",
        "shift": "General Office B",
        "salary": 22000,
        "manager": "Zeals Patel",
        "roles": ["Purchase User", "Stock User"],
    },
    {
        "first": "Rahul",
        "last": "Nair",
        "department": "IT & Technical Support",
        "designation": "IT Support Engineer",
        "shift": "General Office A",
        "salary": 28000,
        "manager": "Vikram Mehta",
        "department_manager": True,
        "roles": ["Leave Approver", "Expense Approver"],
    },
]


def _has_field(doctype, fieldname):
    return any(field.fieldname == fieldname for field in frappe.get_meta(doctype).fields)


def _set_if_present(doc, values):
    for fieldname, value in values.items():
        if _has_field(doc.doctype, fieldname):
            doc.set(fieldname, value)


def _ensure_named(doctype, values, filters):
    rows = frappe.get_all(doctype, filters=filters, pluck="name", limit=1)
    if rows:
        doc = frappe.get_doc(doctype, rows[0])
        _set_if_present(doc, values)
        doc.save()
        return doc
    doc = frappe.new_doc(doctype)
    _set_if_present(doc, values)
    if "name" in filters:
        doc.name = filters["name"]
    doc.insert()
    return doc


def _add_role(user_doc, role):
    if not frappe.db.exists("Role", role):
        raise frappe.DoesNotExistError("Required role is not installed: " + role)
    if role not in {row.role for row in user_doc.roles}:
        user_doc.append("roles", {"role": role})


def _write_secret_file(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    try:
        path.chmod(0o600)
    except OSError:
        pass


def _get_credentials(path):
    if not path.exists():
        return {}
    with path.open(encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError("Stored demo credential data is not a JSON object")
    return data


def _new_password():
    alphabet = string.ascii_letters + string.digits + "!@#$%_-"
    return "".join(secrets.choice(alphabet) for _ in range(24))


def _ensure_department(name):
    names = frappe.get_all(
        "Department",
        filters={"department_name": name, "company": COMPANY},
        pluck="name",
        limit=1,
    )
    if names:
        return names[0]
    values = {"department_name": name, "company": COMPANY, "is_group": 0}
    if frappe.db.exists("Department", "All Departments"):
        values["parent_department"] = "All Departments"
    return _ensure_named("Department", values, {"department_name": name, "company": COMPANY}).name


def _ensure_designation(name):
    if frappe.db.exists("Designation", name):
        return name
    return _ensure_named("Designation", {"designation_name": name}, {"designation_name": name}).name


def _ensure_simple_master(doctype, field, value, filters=None):
    if not _has_field(doctype, field):
        raise ValueError("%s has no %s field" % (doctype, field))
    filters = filters or {field: value}
    if frappe.db.exists(doctype, value):
        return value
    values = {field: value}
    doc = _ensure_named(doctype, values, filters)
    return doc.name


def _ensure_user(employee, roles, credential_map, credential_path):
    existing_user = employee.user_id
    username = existing_user or employee.personal_email
    if not username:
        raise ValueError("Employee account needs an email address: " + employee.name)

    if frappe.db.exists("User", username):
        user = frappe.get_doc("User", username)
    else:
        email = employee.personal_email or employee.company_email or username
        matching = frappe.get_all("User", filters={"email": email}, pluck="name", limit=1)
        if matching:
            user = frappe.get_doc("User", matching[0])
        else:
            user = frappe.new_doc("User")
            user.update(
                {
                    "email": email,
                    "first_name": employee.first_name,
                    "last_name": employee.last_name or "",
                    "user_type": "System User",
                    "enabled": 1,
                    "send_welcome_email": 0,
                }
            )
            user.insert()

    user.enabled = 1
    if _has_field("User", "user_type"):
        user.user_type = "System User"
    for role in ["Employee", "Employee Self Service"] + roles:
        _add_role(user, role)
    user.save()

    login_name = user.email or user.name
    password = credential_map.get(login_name) or credential_map.get(user.name) or credential_map.get(username)
    if not password:
        password = _new_password()
        update_password(user.name, password)
    credential_map[login_name] = password
    credential_map[user.name] = password
    _write_secret_file(credential_path, credential_map)
    return user, login_name, password


def _ensure_shift_type(name, start, end, holiday_list, location):
    start_time = (
        timedelta(hours=start.hour, minutes=start.minute, seconds=start.second, microseconds=start.microsecond)
        if isinstance(start, time)
        else start
    )
    end_time = (
        timedelta(hours=end.hour, minutes=end.minute, seconds=end.second, microseconds=end.microsecond)
        if isinstance(end, time)
        else end
    )
    values = {
        "shift_type_name": name,
        "start_time": start_time,
        "end_time": end_time,
        "enable_auto_attendance": 1,
        "determine_check_in_and_check_out": "Strictly based on Log Type in Employee Checkin",
        "working_hours_calculation_based_on": "First Check-in and Last Check-out",
        "working_hours_threshold_for_half_day": 4,
        "working_hours_threshold_for_absent": 2,
        "late_entry_grace_period": 10,
        "early_exit_grace_period": 10,
        "begin_check_in_before_shift_start_time": 120,
        "allow_check_out_after_shift_end_time": 120,
        "process_attendance_after": _today() - timedelta(days=40),
        "holiday_list": holiday_list,
        "mark_auto_attendance_on_holidays": 0,
    }
    doc = _ensure_named("Shift Type", values, {"name": name})
    if _has_field("Shift Type", "shift_location"):
        doc.shift_location = location
    if _has_field("Shift Type", "last_sync_of_checkin") and not doc.last_sync_of_checkin:
        doc.last_sync_of_checkin = datetime.combine(_today() - timedelta(days=40), time.min)
    doc.save()
    return doc.name


def _ensure_shift_assignment(employee, shift_type, location, start_date):
    active = frappe.get_all(
        "Shift Assignment",
        filters={"employee": employee.name, "status": "Active", "docstatus": 1},
        fields=["name", "shift_type", "start_date", "end_date"],
        order_by="start_date desc",
        limit=1,
    )
    if active and active[0].shift_type == shift_type:
        return active[0].name
    if active:
        old = frappe.get_doc("Shift Assignment", active[0].name)
        if old.start_date >= _today():
            old.cancel()
        else:
            return old.name

    doc = frappe.new_doc("Shift Assignment")
    doc.update(
        {
            "employee": employee.name,
            "company": COMPANY,
            "department": employee.department,
            "shift_type": shift_type,
            "start_date": max(start_date, employee.date_of_joining),
            "status": "Active",
        }
    )
    if _has_field("Shift Assignment", "shift_location"):
        doc.shift_location = location
    doc.insert()
    doc.submit()
    return doc.name


def _ensure_permission(user, employee_name):
    filters = {
        "user": user,
        "allow": "Employee",
        "for_value": employee_name,
    }
    if frappe.db.exists("User Permission", filters):
        return
    doc = frappe.new_doc("User Permission")
    doc.update(
        {
            "user": user,
            "allow": "Employee",
            "for_value": employee_name,
            "apply_to_all_doctypes": 1,
            "hide_descendants": 1,
        }
    )
    doc.insert()


def _ensure_holiday_list_assignment(employee, holiday_list, start_date):
    filters = {
        "applicable_for": "Employee",
        "assigned_to": employee.name,
        "holiday_list": holiday_list,
        "from_date": start_date,
    }
    existing = frappe.get_all("Holiday List Assignment", filters=filters, pluck="name", limit=1)
    if existing:
        assignment = frappe.get_doc("Holiday List Assignment", existing[0])
        if assignment.docstatus == 0:
            assignment.submit()
        return
    assignment = frappe.new_doc("Holiday List Assignment")
    assignment.update(
        {
            "applicable_for": "Employee",
            "assigned_to": employee.name,
            "employee_company": COMPANY,
            "holiday_list": holiday_list,
            "from_date": start_date,
        }
    )
    assignment.insert()
    assignment.submit()


def _ensure_leave_types():
    expected = [
        ("Casual Leave", 0, 0),
        ("Sick Leave", 0, 0),
        ("Earned Leave", 0, 1),
        ("Compensatory Leave", 0, 0),
        ("Leave Without Pay", 1, 0),
    ]
    result = {}
    for name, is_lwp, is_earned in expected:
        if frappe.db.exists("Leave Type", name):
            result[name] = name
            continue
        values = {
            "leave_type_name": name,
            "is_lwp": is_lwp,
            "is_earned_leave": is_earned,
        }
        result[name] = _ensure_named("Leave Type", values, {"leave_type_name": name}).name
    return result


def _ensure_grade(name):
    if frappe.db.exists("Employee Grade", name):
        return name
    doc = frappe.new_doc("Employee Grade")
    doc.name = name
    doc.insert()
    return doc.name


def _ensure_leave_allocations(employees, leave_types, start, end):
    allocations = 0
    amounts = {
        "Casual Leave": 8,
        "Sick Leave": 8,
        "Earned Leave": 12,
        "Compensatory Leave": 3,
    }
    for employee in employees:
        for leave_name, amount in amounts.items():
            leave_type = leave_types[leave_name]
            filters = {
                "employee": employee.name,
                "leave_type": leave_type,
                "from_date": start,
                "to_date": end,
            }
            if frappe.db.exists("Leave Allocation", filters):
                continue
            doc = frappe.new_doc("Leave Allocation")
            doc.update(
                {
                    "employee": employee.name,
                    "department": employee.department,
                    "company": COMPANY,
                    "leave_type": leave_type,
                    "from_date": start,
                    "to_date": end,
                    "new_leaves_allocated": amount,
                    "total_leaves_allocated": amount,
                }
            )
            doc.insert()
            doc.submit()
            allocations += 1
    return allocations


def _ensure_leave_application(employee, leave_type, start, end, approver, status, half_day=False):
    existing = frappe.get_all(
        "Leave Application",
        filters={
            "employee": employee.name,
            "leave_type": leave_type,
            "from_date": start,
            "to_date": end,
        },
        pluck="name",
        limit=1,
    )
    if existing:
        return existing[0]

    doc = frappe.new_doc("Leave Application")
    doc.update(
        {
            "employee": employee.name,
            "leave_type": leave_type,
            "company": COMPANY,
            "department": employee.department,
            "from_date": start,
            "to_date": end,
            "posting_date": _today(),
            "leave_approver": approver,
            "status": "Open",
            "half_day": 1 if half_day else 0,
        }
    )
    if half_day and _has_field("Leave Application", "half_day_date"):
        doc.half_day_date = start
    if status == "Open":
        old_user = frappe.session.user
        frappe.set_user(employee.user_id)
        try:
            doc.insert()
        finally:
            frappe.set_user(old_user)
        return doc.name

    old_user = frappe.session.user
    frappe.set_user(approver)
    try:
        doc.status = status
        doc.insert()
        doc.submit()
    finally:
        frappe.set_user(old_user)
    return doc.name


def _ensure_payroll_masters(employees):
    components = [
        ("Travel Allowance", "TRV", "Earning"),
        ("Special Allowance", "SPL", "Earning"),
        ("Demo Recovery", "DMR", "Deduction"),
    ]
    for name, abbreviation, component_type in components:
        if frappe.db.exists("Salary Component", name):
            continue
        doc = frappe.new_doc("Salary Component")
        doc.update(
            {
                "salary_component": name,
                "salary_component_abbr": abbreviation,
                "type": component_type,
                "is_tax_applicable": 0,
                "do_not_include_in_accounts": 1,
            }
        )
        doc.insert()

    gross_by_employee = {row["employee"].name: row["record"]["salary"] for row in employees}
    structure_by_employee = {}
    assignment_by_employee = {}
    for index, row in enumerate(employees, start=1):
        employee = row["employee"]
        gross = gross_by_employee[employee.name]
        structure_name = "ZA Demo " + employee.name
        if frappe.db.exists("Salary Structure", structure_name):
            structure = frappe.get_doc("Salary Structure", structure_name)
        else:
            structure = frappe.new_doc("Salary Structure")
            structure.update(
                {
                    "company": COMPANY,
                    "is_active": "Yes",
                    "currency": "INR",
                    "payroll_frequency": "Monthly",
                }
            )
            structure.name = structure_name
            for component, amount in [
                ("Basic", gross * 0.50),
                ("House Rent Allowance", gross * 0.20),
                ("Travel Allowance", gross * 0.10),
                ("Special Allowance", gross * 0.20),
            ]:
                structure.append(
                    "earnings",
                    {
                        "salary_component": component,
                        "amount": amount,
                        "depends_on_payment_days": 1,
                        "do_not_include_in_accounts": 1,
                    },
                )
            structure.append(
                "deductions",
                {
                    "salary_component": "Demo Recovery",
                    "amount": 500,
                    "depends_on_payment_days": 1,
                    "do_not_include_in_accounts": 1,
                },
            )
            structure.insert()

        if structure.docstatus == 0:
            structure.submit()

        assignment = frappe.get_all(
            "Salary Structure Assignment",
            filters={"employee": employee.name, "salary_structure": structure.name},
            pluck="name",
            limit=1,
        )
        if assignment:
            assignment_doc = frappe.get_doc("Salary Structure Assignment", assignment[0])
        else:
            assignment_doc = frappe.new_doc("Salary Structure Assignment")
            assignment_doc.update(
                {
                    "employee": employee.name,
                    "department": employee.department,
                    "designation": employee.designation,
                    "salary_structure": structure.name,
                    "from_date": employee.date_of_joining,
                    "company": COMPANY,
                    "currency": "INR",
                    "base": gross,
                }
            )
            assignment_doc.insert()
            assignment_doc.submit()
        structure_by_employee[employee.name] = structure.name
        assignment_by_employee[employee.name] = assignment_doc.name
    return structure_by_employee, assignment_by_employee


def _ensure_salary_slip(employee, structure, assignment, start, end, draft, refresh=False):
    existing = frappe.get_all(
        "Salary Slip",
        filters={
            "employee": employee.name,
            "start_date": start,
            "end_date": end,
            "docstatus": ["<", 2],
        },
        pluck="name",
        limit=1,
    )
    if existing:
        slip = frappe.get_doc("Salary Slip", existing[0])
        already_refreshed = slip.get("remarks") == "Synthetic demonstration payroll - attendance-based"
        if not refresh or already_refreshed or (not draft and slip.get("amended_from")):
            return slip.name
        if slip.docstatus == 1:
            amended_from = slip.name
            slip.cancel()
        else:
            slip.set("earnings", [])
            slip.set("deductions", [])
            if _has_field("Salary Slip", "employer_contributions"):
                slip.set("employer_contributions", [])
            slip.salary_structure = structure
            slip.get_emp_and_working_day_details()
            if _has_field("Salary Slip", "remarks"):
                slip.remarks = "Synthetic demonstration payroll - attendance-based"
            slip.save()
            return slip.name
    else:
        amended_from = None

    company = frappe.get_doc("Company", COMPANY)
    holiday_list = frappe.get_doc("Holiday List", company.default_holiday_list)
    weekly_off = holiday_list.weekly_off or "Sunday"
    weekday_index = {
        "Monday": 0,
        "Tuesday": 1,
        "Wednesday": 2,
        "Thursday": 3,
        "Friday": 4,
        "Saturday": 5,
        "Sunday": 6,
    }[weekly_off]
    holiday_dates = set(
        frappe.get_all(
            "Holiday",
            filters={"parent": company.default_holiday_list, "holiday_date": ["between", [start, end]]},
            pluck="holiday_date",
        )
    )
    workdays = sum(
        1
        for offset in range((end - start).days + 1)
        if (start + timedelta(days=offset)).weekday() != weekday_index
        and start + timedelta(days=offset) not in holiday_dates
    )
    attendance_days = frappe.get_all(
        "Attendance",
        filters={
            "employee": employee.name,
            "attendance_date": ["between", [start, end]],
            "docstatus": 1,
        },
        fields=["attendance_date", "status", "leave_type"],
    )
    paid = 0
    for attendance in attendance_days:
        if attendance.status in ["Present", "Work From Home"]:
            paid += 1
        elif attendance.status == "Half Day":
            paid += 0.5
        elif attendance.status == "On Leave" and attendance.leave_type:
            if not frappe.db.get_value("Leave Type", attendance.leave_type, "is_lwp"):
                paid += 1
    slip = frappe.new_doc("Salary Slip")
    _set_if_present(
        slip,
        {
            "employee": employee.name,
            "company": COMPANY,
            "posting_date": end,
            "currency": "INR",
            "exchange_rate": 1,
            "salary_structure": structure,
            "salary_structure_assignment": assignment,
            "amended_from": amended_from,
            "remarks": "Synthetic demonstration payroll - attendance-based",
            "start_date": start,
            "end_date": end,
            "payroll_frequency": "Monthly",
            "total_working_days": workdays,
            "payment_days": min(paid, workdays),
        },
    )
    slip.insert()
    if not draft:
        slip.submit()
    return slip.name


def _ensure_project(name, company, employees, department):
    rows = frappe.get_all("Project", filters={"project_name": name, "company": company}, pluck="name", limit=1)
    if rows:
        project = frappe.get_doc("Project", rows[0])
    else:
        project = frappe.new_doc("Project")
        project.update(
            {
                "project_name": name,
                "company": company,
                "department": department,
                "status": "Open",
                "priority": "Medium",
                "percent_complete_method": "Task Completion",
                "expected_start_date": _today() - timedelta(days=40),
                "expected_end_date": _today() + timedelta(days=90),
            }
        )
        for employee in employees:
            project.append("users", {"user": employee.user_id})
        project.insert()
        return project
    existing_users = {row.user for row in project.users}
    for employee in employees:
        if employee.user_id not in existing_users:
            project.append("users", {"user": employee.user_id})
    project.save()
    return project


def _ensure_task(subject, project, company, department):
    rows = frappe.get_all("Task", filters={"subject": subject, "project": project}, pluck="name", limit=1)
    if rows:
        return rows[0]
    task = frappe.new_doc("Task")
    task.update(
        {
            "subject": subject,
            "project": project,
            "company": company,
            "department": department,
            "status": "Working",
            "priority": "Medium",
            "exp_start_date": _today() - timedelta(days=40),
            "exp_end_date": _today() + timedelta(days=30),
        }
    )
    task.insert()
    return task.name


def _ensure_timesheet(employee, project, task, activity_type, time_logs):
    for row in frappe.get_all("Timesheet", filters={"employee": employee.name}, fields=["name", "start_date", "end_date"]):
        if row.start_date and row.end_date and row.start_date <= time_logs[0]["from_time"].date() and row.end_date >= time_logs[-1]["from_time"].date():
            return row.name
    timesheet = frappe.new_doc("Timesheet")
    timesheet.update(
        {
            "company": COMPANY,
            "employee": employee.name,
            "user": employee.user_id,
            "parent_project": project,
            "currency": "INR",
        }
    )
    for log in time_logs:
        timesheet.append(
            "time_logs",
            {
                "from_time": log["from_time"],
                "to_time": log["to_time"],
                "activity_type": activity_type,
                "project": project,
                "task": task,
                "hours": log["hours"],
                "description": log["description"],
                "is_billable": 0,
                "completed": 1,
            },
        )
    timesheet.insert()
    return timesheet.name


def _count(doctype, filters=None):
    return frappe.db.count(doctype, filters=filters or {})


def _record_failure(failures, module, exc):
    failure = {"module": module, "error": str(exc)}
    failures.append(failure)
    frappe.log_error(traceback.format_exc(), "Zautomation demo seed: " + module)
    print("SEED_MODULE_FAILED", module, type(exc).__name__)


def _ensure_training_data(employee_rows, history_end):
    skill = _ensure_named(
        "Skill",
        {"skill_name": "Industrial Automation"},
        {"skill_name": "Industrial Automation"},
    )
    program = _ensure_named(
        "Training Program",
        {
            "training_program": "Industrial Safety and PLC Troubleshooting",
            "status": "Completed",
            "company": COMPANY,
            "trainer_name": "Synthetic Demonstration Instructor",
            "description": "Synthetic training program for industrial safety and PLC troubleshooting.",
        },
        {"training_program": "Industrial Safety and PLC Troubleshooting"},
    )
    event_name = "ZA Demo Industrial Safety Workshop"
    events = frappe.get_all("Training Event", filters={"event_name": event_name}, pluck="name", limit=1)
    if events:
        event = frappe.get_doc("Training Event", events[0])
    else:
        event = frappe.new_doc("Training Event")
        event.update(
            {
                "event_name": event_name,
                "training_program": program.name,
                "event_status": "Completed",
                "type": "Workshop",
                "level": "Intermediate",
                "company": COMPANY,
                "location": "Bengaluru Demonstration Office",
                "start_time": datetime.combine(history_end - timedelta(days=5), time(13, 0)),
                "end_time": datetime.combine(history_end - timedelta(days=5), time(16, 0)),
                "introduction": "Synthetic demonstration training; no external provider or email delivery.",
            }
        )
        for row in employee_rows[:12]:
            event.append(
                "employees",
                {
                    "employee": row["employee"].name,
                    "department": row["employee"].department,
                    "status": "Completed",
                    "attendance": "Present",
                },
            )
        event.insert()
        event.submit()

    skill_maps = 0
    for row in employee_rows:
        employee = row["employee"]
        existing_maps = frappe.get_all(
            "Employee Skill Map",
            filters={"employee": employee.name},
            pluck="name",
            limit=1,
        )
        if existing_maps:
            skill_map = frappe.get_doc("Employee Skill Map", existing_maps[0])
        else:
            skill_map = frappe.new_doc("Employee Skill Map")
            skill_map.employee = employee.name
        if not any(item.skill == skill.name for item in skill_map.employee_skills):
            skill_map.append(
                "employee_skills",
                {
                    "skill": skill.name,
                    "proficiency": 3 + row["index"] % 3,
                    "evaluation_date": history_end,
                },
            )
        if not any(item.training == event.name for item in skill_map.trainings):
            skill_map.append("trainings", {"training": event.name, "training_date": history_end - timedelta(days=5)})
        if existing_maps:
            skill_map.save()
        else:
            skill_map.insert()
        skill_maps += 1

    if not frappe.db.exists("Training Result", {"training_event": event.name}):
        result = frappe.new_doc("Training Result")
        result.training_event = event.name
        for attendee in event.employees:
            result.append(
                "employees",
                {
                    "employee": attendee.employee,
                    "hours": 3,
                    "grade": "Completed",
                    "comments": "Synthetic demonstration completion record",
                },
            )
        result.insert()
        result.submit()

    return {
        "programs": _count("Training Program", {"company": COMPANY}),
        "events": _count("Training Event", {"company": COMPANY}),
        "results": _count("Training Result"),
        "employee_skill_maps": skill_maps,
    }


def _ensure_travel_and_advances(employee_rows, today, history_end):
    purpose = _ensure_named(
        "Purpose of Travel",
        {"purpose_of_travel": "Customer Factory Commissioning"},
        {"purpose_of_travel": "Customer Factory Commissioning"},
    )
    advances = 0
    travel_requests = 0
    selected_rows = [employee_rows[index] for index in (4, 12, 21)]
    for index, row in enumerate(selected_rows, start=1):
        employee = row["employee"]
        marker = "ZA-DEMO-ADV-%02d" % index
        advance_purpose = marker + " synthetic site-visit advance"
        existing = frappe.get_all(
            "Employee Advance",
            filters={"employee": employee.name, "purpose": advance_purpose},
            pluck="name",
            limit=1,
        )
        if not existing:
            advance = frappe.new_doc("Employee Advance")
            advance.update(
                {
                    "employee": employee.name,
                    "posting_date": history_end,
                    "company": COMPANY,
                    "department": employee.department,
                    "currency": "INR",
                    "purpose": advance_purpose,
                    "advance_amount": 3500 + index * 750,
                    "repay_unclaimed_amount_from_salary": 1,
                }
            )
            advance.insert()
        advances += 1

        request_marker = "ZA-DEMO-TRAVEL-%02d" % index
        request_description = request_marker + " customer commissioning visit"
        existing_request = frappe.get_all(
            "Travel Request",
            filters={"employee": employee.name, "description": request_description},
            pluck="name",
            limit=1,
        )
        if not existing_request:
            departure = today + timedelta(days=7 + index * 2)
            request = frappe.new_doc("Travel Request")
            request.update(
                {
                    "travel_type": "Domestic",
                    "travel_funding": "Require Full Funding",
                    "purpose_of_travel": purpose.name,
                    "employee": employee.name,
                    "company": COMPANY,
                    "description": request_description,
                    "other_details": "Synthetic demonstration request; no external booking.",
                }
            )
            request.append(
                "itinerary",
                {
                    "travel_from": "Bengaluru",
                    "travel_to": ["Pune", "Chennai", "Hyderabad"][index - 1],
                    "mode_of_travel": "Train",
                    "travel_advance_required": 1,
                    "advance_amount": str(4500 + index * 500),
                    "departure_date": datetime.combine(departure, time(8, 0)),
                    "arrival_date": datetime.combine(departure, time(18, 0)),
                    "lodging_required": 1,
                    "preferred_area_for_lodging": "Customer-approved area",
                    "check_in_date": departure,
                    "check_out_date": departure + timedelta(days=1),
                    "other_details": "Synthetic field-service travel itinerary.",
                },
            )
            request.insert()
        travel_requests += 1

    return {
        "employee_advances": _count("Employee Advance", {"company": COMPANY}),
        "travel_requests": _count("Travel Request", {"company": COMPANY}),
        "draft_advance_examples": advances,
        "travel_request_examples": travel_requests,
    }


def _ensure_boarding_data(today):
    title = "Zautomation Demo Onboarding and Separation"
    templates = frappe.get_all(
        "Employee Boarding Template",
        filters={"title": title},
        pluck="name",
        limit=1,
    )
    if templates:
        template = frappe.get_doc("Employee Boarding Template", templates[0])
    else:
        template = frappe.new_doc("Employee Boarding Template")
        template.update({"title": title, "company": COMPANY})
    for fieldname, activities in [
        (
            "onboarding_activities",
            ["Safety induction", "System access setup", "Mentor check-in"],
        ),
        (
            "offboarding_activities",
            ["Knowledge transfer", "Company asset return", "Access review"],
        ),
    ]:
        existing_activity_names = {activity.activity_name for activity in template.get(fieldname)}
        for activity_name in activities:
            if activity_name not in existing_activity_names:
                template.append(
                    fieldname,
                    {
                        "activity_name": activity_name,
                        "action": "Manual",
                        "duration": 1,
                        "description": "Synthetic demonstration checklist activity.",
                    },
                )
    if templates:
        template.save()
    else:
        template.insert()

    offers = frappe.get_all(
        "Job Offer",
        filters={"company": COMPANY},
        fields=["name", "job_applicant"],
        order_by="creation asc",
    )
    onboarding_count = _count("Employee Onboarding", {"company": COMPANY})
    if offers:
        selected_offer = offers[0]
        existing_onboarding = frappe.get_all(
            "Employee Onboarding",
            filters={"job_offer": selected_offer.name},
            pluck="name",
            limit=1,
        )
        if not existing_onboarding:
            applicant = frappe.get_doc("Job Applicant", selected_offer.job_applicant)
            onboarding = frappe.new_doc("Employee Onboarding")
            onboarding.update(
                {
                    "job_offer": selected_offer.name,
                    "job_applicant": applicant.name,
                    "employee_name": applicant.applicant_name,
                    "company": COMPANY,
                    "date_of_joining": today + timedelta(days=30),
                    "boarding_begins_on": today + timedelta(days=14),
                    "employee_boarding_template": template.name,
                    "boarding_status": "Pending",
                    "notify_users_by_email": 0,
                }
            )
            onboarding.insert()
            onboarding_count += 1

    separation_count = _count("Employee Separation", {"company": COMPANY})
    employees = frappe.get_all(
        "Employee",
        filters={"company": COMPANY, "status": "Active"},
        fields=["name", "company", "department", "designation", "grade"],
        order_by="name desc",
        limit=1,
    )
    if employees and not frappe.db.exists("Employee Separation", {"employee": employees[0].name}):
        separation = frappe.new_doc("Employee Separation")
        separation.update(
            {
                "employee": employees[0].name,
                "company": COMPANY,
                "department": employees[0].department,
                "designation": employees[0].designation,
                "employee_grade": employees[0].grade,
                "boarding_begins_on": today + timedelta(days=45),
                "employee_boarding_template": template.name,
                "boarding_status": "Pending",
                "notify_users_by_email": 0,
                "exit_interview": "Synthetic future separation workflow example; no employment status change.",
            }
        )
        separation.insert()
        separation_count += 1

    return {
        "boarding_templates": _count("Employee Boarding Template"),
        "onboarding_records": onboarding_count,
        "separation_workflows": separation_count,
        "active_employee_count_unchanged": _count("Employee", {"company": COMPANY, "status": "Active"}),
    }


def _ensure_grievance_data(employee_rows, history_end):
    grievance_type = _ensure_named(
        "Grievance Type",
        {"description": "Synthetic workplace support and resolution example."},
        {"name": "Workplace Support"},
    )
    specifications = [
        ("ZA Demo - Workplace Support Request", 2, "Open"),
        ("ZA Demo - Safety Concern Resolution", 8, "Resolved"),
    ]
    for subject, raised_by_index, status in specifications:
        if frappe.db.exists("Employee Grievance", {"subject": subject}):
            continue
        raised_by = employee_rows[raised_by_index]["employee"]
        manager = frappe.get_doc("Employee", raised_by.reports_to) if raised_by.reports_to else employee_rows[1]["employee"]
        grievance = frappe.new_doc("Employee Grievance")
        grievance.update(
            {
                "subject": subject,
                "raised_by": raised_by.name,
                "date": history_end - timedelta(days=3),
                "status": status,
                "grievance_against_party": "Employee",
                "grievance_against": manager.name,
                "grievance_type": grievance_type.name,
                "description": "Synthetic demonstration grievance; no real allegation or personal information.",
                "reports_to": manager.name,
                "employee_responsible": manager.name,
            }
        )
        if status == "Resolved" and _has_field("Employee Grievance", "resolution_date"):
            grievance.resolution_date = history_end
        grievance.insert()
    return {
        "grievance_types": _count("Grievance Type"),
        "grievances": _count("Employee Grievance"),
        "open_grievances": _count("Employee Grievance", {"status": "Open"}),
        "resolved_grievances": _count("Employee Grievance", {"status": "Resolved"}),
    }


def _ensure_appraisal_data(employee_rows, history_start, history_end):
    kras = []
    for title, description in [
        ("Industrial Safety and Quality", "Demonstration KRA for safe, high-quality field work."),
        ("Project Delivery", "Demonstration KRA for reliable engineering project delivery."),
    ]:
        kras.append(
            _ensure_named("KRA", {"title": title, "description": description}, {"title": title})
        )

    criteria = _ensure_named(
        "Employee Feedback Criteria",
        {"criteria": "Collaboration and communication"},
        {"criteria": "Collaboration and communication"},
    )
    template_title = "Zautomation Demo Engineering Appraisal"
    templates = frappe.get_all(
        "Appraisal Template",
        filters={"template_title": template_title},
        pluck="name",
        limit=1,
    )
    if templates:
        template = frappe.get_doc("Appraisal Template", templates[0])
    else:
        template = frappe.new_doc("Appraisal Template")
        template.update(
            {
                "template_title": template_title,
                "description": "Synthetic performance review template for the demonstration.",
            }
        )
    for kra in kras:
        if not any(row.key_result_area == kra.name for row in template.goals):
            template.append("goals", {"key_result_area": kra.name, "per_weightage": 50})
    if not any(row.criteria == criteria.name for row in template.rating_criteria):
        template.append("rating_criteria", {"criteria": criteria.name, "per_weightage": 100})
    if templates:
        template.save()
    else:
        template.insert()

    cycle_name = "Zautomation Demo FY2026 Review"
    cycles = frappe.get_all("Appraisal Cycle", filters={"cycle_name": cycle_name}, pluck="name", limit=1)
    if cycles:
        cycle = frappe.get_doc("Appraisal Cycle", cycles[0])
    else:
        cycle = frappe.new_doc("Appraisal Cycle")
        cycle.update(
            {
                "cycle_name": cycle_name,
                "company": COMPANY,
                "status": "In Progress",
                "start_date": history_start,
                "end_date": history_end,
                "kra_evaluation_method": "Manual Rating",
            }
        )
    selected_employees = employee_rows[:3]
    for row in selected_employees:
        employee = row["employee"]
        if not any(appraisee.employee == employee.name for appraisee in cycle.appraisees):
            cycle.append(
                "appraisees",
                {
                    "employee": employee.name,
                    "appraisal_template": template.name,
                    "department": employee.department,
                    "designation": employee.designation,
                    "branch": employee.branch,
                },
            )
    if cycles:
        cycle.save()
    else:
        cycle.insert()

    appraisals = 0
    feedback_count = 0
    for index, row in enumerate(selected_employees):
        employee = row["employee"]
        existing = frappe.get_all(
            "Appraisal",
            filters={"employee": employee.name, "appraisal_cycle": cycle.name},
            pluck="name",
            limit=1,
        )
        if existing:
            appraisal_name = existing[0]
        else:
            appraisal = frappe.new_doc("Appraisal")
            appraisal.update(
                {
                    "naming_series": "HR-APR-.YYYY.-",
                    "employee": employee.name,
                    "company": COMPANY,
                    "appraisal_cycle": cycle.name,
                    "start_date": history_start,
                    "end_date": history_end,
                    "appraisal_template": template.name,
                    "rate_goals_manually": 1,
                    "remarks": "Synthetic demonstration appraisal draft.",
                }
            )
            for kra in kras:
                appraisal.append(
                    "appraisal_kra",
                    {
                        "kra": kra.name,
                        "per_weightage": 50,
                        "goal_completion": 75 + index * 5,
                        "goal_score": 3 + index % 2,
                    },
                )
                appraisal.append(
                    "goals",
                    {
                        "kra": kra.title,
                        "per_weightage": 50,
                        "score": 3 + index % 2,
                        "score_earned": 75 + index * 5,
                    },
                )
            appraisal.insert()
            appraisal_name = appraisal.name
        appraisals += 1

        if not frappe.db.exists(
            "Employee Performance Feedback",
            {"employee": employee.name, "appraisal": appraisal_name},
        ):
            reviewer = (
                frappe.get_doc("Employee", employee.reports_to)
                if employee.reports_to and employee.reports_to != employee.name
                else next(
                    item["employee"]
                    for item in employee_rows
                    if item["employee"].name != employee.name
                )
            )
            feedback = frappe.new_doc("Employee Performance Feedback")
            feedback.update(
                {
                    "employee": employee.name,
                    "company": COMPANY,
                    "reviewer": reviewer.name,
                    "added_on": frappe.utils.now_datetime(),
                    "appraisal": appraisal_name,
                    "appraisal_cycle": cycle.name,
                    "feedback": "Synthetic demonstration feedback for professional development.",
                }
            )
            feedback.append(
                "feedback_ratings",
                {"criteria": criteria.name, "per_weightage": 100, "rating": 4},
            )
            feedback.insert()
        feedback_count += 1

    return {
        "appraisal_cycles": _count("Appraisal Cycle", {"company": COMPANY}),
        "appraisal_templates": _count("Appraisal Template"),
        "appraisals": _count("Appraisal", {"company": COMPANY}),
        "performance_feedback": _count("Employee Performance Feedback", {"company": COMPANY}),
        "sample_appraisals": appraisals,
        "sample_feedback": feedback_count,
    }


def seed():
    if not frappe.db.exists("Company", COMPANY):
        raise ValueError("The required existing company Zautomation was not found; no company was created.")
    if frappe.session.user != "Administrator":
        raise frappe.PermissionError("Run this seed through the native Bench console as Administrator.")

    today = _today()
    yesterday = today - timedelta(days=1)
    history_start = yesterday - timedelta(days=39)
    history_end = yesterday
    allocations_start = history_start
    allocations_end = date(today.year + 1, 3, 31) if today.month >= 4 else date(today.year, 3, 31)

    private_dir = Path(frappe.get_site_path("private", "files"))
    credential_path = private_dir / "zautomation_demo_credentials.json"
    credential_map = _get_credentials(credential_path)
    failures = []
    summary = {
        "site": frappe.local.site,
        "company": COMPANY,
        "generated_at": now_datetime().isoformat(timespec="seconds"),
        "history_start": history_start.isoformat(),
        "history_end": history_end.isoformat(),
        "modules": {},
        "failures": failures,
    }

    frappe.set_user("Administrator")
    frappe.flags.mute_emails = True

    try:
        company = frappe.get_doc("Company", COMPANY)
        holiday_list = company.default_holiday_list
        if not holiday_list or not frappe.db.exists("Holiday List", holiday_list):
            raise ValueError("Zautomation has no valid default Holiday List; it was not replaced.")

        departments = {}
        for department_name in sorted({row["department"] for row in ROSTER}):
            departments[department_name] = _ensure_department(department_name)

        designations = {}
        for designation_name in sorted({row["designation"] for row in ROSTER}):
            designations[designation_name] = _ensure_designation(designation_name)

        grades = {}
        for grade_name in ["Demo G1", "Demo G2", "Demo G3", "Demo G4", "Demo G5"]:
            grades[grade_name] = _ensure_grade(grade_name)

        branch = _ensure_simple_master("Branch", "branch", "Bengaluru Demo Office")
        location = _ensure_named(
            "Shift Location",
            {
                "location_name": "Bengaluru Demonstration Office",
                "latitude": DEMO_LOCATION[0],
                "longitude": DEMO_LOCATION[1],
                "checkin_radius": 150,
            },
            {"location_name": "Bengaluru Demonstration Office"},
        )

        shift_names = {
            "General Office A": _ensure_shift_type(
                "General Office A", time(10, 0), time(18, 0), holiday_list, location.name
            ),
            "General Office B": _ensure_shift_type(
                "General Office B", time(11, 0), time(19, 0), holiday_list, location.name
            ),
            "Engineering & Field Service": _ensure_shift_type(
                "Engineering & Field Service", time(9, 0), time(18, 0), holiday_list, location.name
            ),
        }
        summary["modules"]["organization"] = {
            "departments": len(departments),
            "designations": len(designations),
            "branches": _count("Branch"),
            "holiday_list": holiday_list,
            "shift_types": list(shift_names.values()),
            "shift_location": location.name,
        }
        frappe.db.commit()
    except Exception as exc:
        _record_failure(failures, "organization and shifts", exc)
        frappe.db.rollback()
        raise

    employee_rows = []
    try:
        for index, record in enumerate(ROSTER, start=1):
            if record.get("existing"):
                if not frappe.db.exists("Employee", EXISTING_EMPLOYEE):
                    raise ValueError("The previously identified Zautomation employee no longer exists.")
                employee = frappe.get_doc("Employee", EXISTING_EMPLOYEE)
                if employee.company != COMPANY or employee.status != "Active":
                    raise ValueError("The existing employee identity changed; refusing to replace it.")
                if not employee.department:
                    employee.department = departments[record["department"]]
                if not employee.designation:
                    employee.designation = designations[record["designation"]]
                if not employee.branch:
                    employee.branch = branch
                if not employee.holiday_list:
                    employee.holiday_list = holiday_list
                if not employee.grade:
                    employee.grade = grades["Demo G3"]
                employee.save()
                email = employee.user_id
                if not email:
                    raise ValueError("The existing employee is not linked to a User account.")
                profile_values = {}
            else:
                email = "employee%02d@%s" % (index, DEMO_DOMAIN)
                existing_emp = frappe.get_all(
                    "Employee", filters={"personal_email": email, "company": COMPANY}, pluck="name", limit=1
                )
                if not existing_emp:
                    existing_emp = frappe.get_all(
                        "Employee", filters={"user_id": email, "company": COMPANY}, pluck="name", limit=1
                    )
                if existing_emp:
                    employee = frappe.get_doc("Employee", existing_emp[0])
                else:
                    join_date = date(2024, 1, 1) + timedelta(days=index * 19)
                    birth_date = date(1981 + index % 20, 1 + index % 12, 5 + index % 20)
                    profile_values = {
                        "first_name": record["first"],
                        "last_name": record["last"],
                        "gender": "Female" if index % 2 == 0 else "Male",
                        "date_of_birth": birth_date,
                        "date_of_joining": join_date,
                        "status": "Active",
                        "company": COMPANY,
                        "department": departments[record["department"]],
                        "designation": designations[record["designation"]],
                        "employment_type": "Full-time",
                        "grade": grades["Demo G3"],
                        "branch": branch,
                        "holiday_list": holiday_list,
                        "personal_email": email,
                        "prefered_email": email,
                        "cell_number": "+1-202-555-%04d" % (100 + index),
                        "prefered_contact_email": "Personal Email",
                    }
                    employee = frappe.new_doc("Employee")
                    employee.update(profile_values)
                    employee.insert()
            employee_rows.append({"employee": employee, "record": record, "index": index})

        by_name = {}
        by_department_manager = {}
        for row in employee_rows:
            employee = row["employee"]
            employee.reload()
            employee.user_id = employee.user_id or "employee%02d@%s" % (row["index"], DEMO_DOMAIN)
            employee.department = departments[row["record"]["department"]]
            employee.designation = designations[row["record"]["designation"]]
            employee.holiday_list = holiday_list
            employee.reports_to = None
            employee.leave_approver = None
            employee.expense_approver = None
            row["user"], row["username"], row["password"] = _ensure_user(
                employee, row["record"].get("roles", []), credential_map, credential_path
            )
            employee.user_id = row["user"].name
            employee.company = COMPANY
            employee.status = "Active"
            employee.save()
            by_name[row["record"]["first"] + " " + row["record"]["last"]] = row
            if row["record"].get("department_manager"):
                by_department_manager[row["record"]["department"]] = row

        operations_manager = by_name["Vikram Mehta"]
        hr_manager = by_name["Kavya Nair"]
        finance_manager = by_name["Meera Iyer"]
        for row in employee_rows:
            record = row["record"]
            boss = by_name.get(record.get("manager", ""))
            if boss and boss["employee"].name != row["employee"].name:
                row["employee"].reports_to = boss["employee"].name
                row["employee"].leave_approver = boss["user"].name
                row["employee"].expense_approver = boss["user"].name
            else:
                row["employee"].leave_approver = hr_manager["user"].name
                row["employee"].expense_approver = finance_manager["user"].name
            row["employee"].save()
            _ensure_shift_assignment(
                row["employee"],
                shift_names[record["shift"]],
                location.name,
                row["employee"].date_of_joining,
            )
            _ensure_holiday_list_assignment(row["employee"], holiday_list, history_start)
            _ensure_permission(row["user"].name, row["employee"].name)

        for privileged in [hr_manager, finance_manager]:
            for row in employee_rows:
                _ensure_permission(privileged["user"].name, row["employee"].name)

        summary["modules"]["employees"] = {
            "active": _count("Employee", {"company": COMPANY, "status": "Active"}),
            "linked_users": _count("Employee", {"company": COMPANY, "status": "Active", "user_id": ["is", "set"]}),
            "new_accounts": len([row for row in employee_rows if not row["record"].get("existing")]),
            "retained_existing_employee": EXISTING_EMPLOYEE,
        }
        frappe.db.commit()
    except Exception as exc:
        _record_failure(failures, "employees and accounts", exc)
        frappe.db.rollback()
        raise

    try:
        leave_types = _ensure_leave_types()
        _ensure_leave_allocations(
            [row["employee"] for row in employee_rows],
            leave_types,
            allocations_start,
            allocations_end,
        )
        working_dates = []
        holiday_dates = set(
            frappe.get_all(
                "Holiday",
                filters={
                    "parent": holiday_list,
                    "holiday_date": ["between", [history_start, history_end]],
                },
                pluck="holiday_date",
            )
        )
        holiday_doc = frappe.get_doc("Holiday List", holiday_list)
        weekly_off = holiday_doc.weekly_off or "Sunday"
        weekday_index = {
            "Monday": 0,
            "Tuesday": 1,
            "Wednesday": 2,
            "Thursday": 3,
            "Friday": 4,
            "Saturday": 5,
            "Sunday": 6,
        }[weekly_off]
        cursor = history_start
        while cursor <= history_end:
            if cursor.weekday() != weekday_index and cursor not in holiday_dates:
                working_dates.append(cursor)
            cursor += timedelta(days=1)

        leave_records = 0
        approved_days = set()
        eligible_rows = [row for row in employee_rows if not row["record"].get("existing")]
        # A small deterministic sample keeps approved leave inside the 40-day window.
        approved_specs = []
        leave_names = ["Casual Leave", "Sick Leave", "Earned Leave", "Compensatory Leave"]
        for i, row in enumerate(eligible_rows[:16]):
            day = working_dates[(i * 3 + 2) % len(working_dates)]
            span = 2 if i in (4, 11) and working_dates.index(day) + 1 < len(working_dates) else 1
            end_day = working_dates[working_dates.index(day) + span - 1]
            leave_name = leave_names[i % len(leave_names)]
            half_day = i in (2, 8, 14)
            approved_specs.append((row, day, end_day, leave_name, half_day))
        for row, start, end, leave_name, half_day in approved_specs:
            approver = row["employee"].leave_approver
            _ensure_leave_application(
                row["employee"],
                leave_types[leave_name],
                start,
                end,
                approver,
                "Approved",
                half_day,
            )
            cursor = start
            while cursor <= end:
                approved_days.add((row["employee"].name, cursor))
                cursor += timedelta(days=1)
            leave_records += 1

        future_holiday_dates = set(
            frappe.get_all(
                "Holiday",
                filters={
                    "parent": holiday_list,
                    "holiday_date": [
                        "between",
                        [today + timedelta(days=1), today + timedelta(days=90)],
                    ],
                },
                pluck="holiday_date",
            )
        )
        future_workdays = []
        cursor = today + timedelta(days=1)
        while len(future_workdays) < 24:
            if cursor.weekday() != weekday_index and cursor not in future_holiday_dates:
                future_workdays.append(cursor)
            cursor += timedelta(days=1)
        for i, row in enumerate(eligible_rows[16:28]):
            start_index = i * 2
            start = future_workdays[start_index]
            end = future_workdays[start_index + 1] if i % 4 == 0 else start
            _ensure_leave_application(
                row["employee"],
                leave_types[leave_names[i % len(leave_names)]],
                start,
                end,
                row["employee"].leave_approver,
                "Open",
                i in (3, 9),
            )
            leave_records += 1

        for i, row in enumerate(eligible_rows[4:16]):
            day = working_dates[(i * 2 + 5) % len(working_dates)]
            _ensure_leave_application(
                row["employee"],
                leave_types[leave_names[(i + 1) % len(leave_names)]],
                day,
                day,
                row["employee"].leave_approver,
                "Rejected",
                False,
            )
            leave_records += 1

        summary["modules"]["leave"] = {
            "leave_types": len(leave_types),
            "allocations": _count("Leave Allocation", {"company": COMPANY}),
            "applications": _count("Leave Application", {"company": COMPANY}),
            "approved": _count("Leave Application", {"company": COMPANY, "status": "Approved"}),
            "pending": _count("Leave Application", {"company": COMPANY, "status": "Open"}),
            "rejected": _count("Leave Application", {"company": COMPANY, "status": "Rejected"}),
            "working_dates": len(working_dates),
        }
        frappe.db.commit()
    except Exception as exc:
        _record_failure(failures, "leave", exc)
        frappe.db.rollback()
        approved_days = set()
        working_dates = []
        holiday_dates = set()
        weekly_off = "Sunday"

    try:
        shift_by_employee = {}
        for row in employee_rows:
            assignment = frappe.get_all(
                "Shift Assignment",
                filters={"employee": row["employee"].name, "status": "Active", "docstatus": 1},
                fields=["shift_type"],
                order_by="start_date desc",
                limit=1,
            )
            shift_by_employee[row["employee"].name] = assignment[0].shift_type if assignment else None

        checkin_count = 0
        expected_statuses = {}
        for row in employee_rows:
            employee = row["employee"]
            if row["record"].get("existing"):
                continue
            shift_name = shift_by_employee[employee.name]
            shift_doc = frappe.get_doc("Shift Type", shift_name)
            shift_start = shift_doc.start_time
            if isinstance(shift_start, timedelta):
                shift_start = (datetime.min + shift_start).time()
            for day_index, workday in enumerate(working_dates):
                if (employee.name, workday) in approved_days:
                    continue
                code = (row["index"] * 17 + day_index * 23) % 101
                if code < 8:
                    expected_statuses[(employee.name, workday)] = ("Absent", False, False)
                    continue

                is_half = 8 <= code < 15
                late = code % 11 in (0, 1)
                early = code % 13 in (0, 1)
                missing_out = code % 37 == 0
                start_delta = 15 if late else (code % 6)
                in_dt = datetime.combine(workday, shift_start) + timedelta(minutes=start_delta)
                hours = 4 if is_half else 8
                out_dt = in_dt + timedelta(hours=hours)
                logs = [(in_dt, "IN")]
                if not missing_out:
                    if not is_half and code % 17 == 0:
                        logs.extend(
                            [
                                (in_dt + timedelta(hours=4), "OUT"),
                                (in_dt + timedelta(hours=4, minutes=45), "IN"),
                            ]
                        )
                    logs.append((out_dt - timedelta(minutes=45) if early else out_dt, "OUT"))

                for log_index, (punch_time, log_type) in enumerate(logs):
                    existing = frappe.get_all(
                        "Employee Checkin",
                        filters={"employee": employee.name, "time": punch_time, "log_type": log_type},
                        pluck="name",
                        limit=1,
                    )
                    if existing:
                        continue
                    checkin = frappe.new_doc("Employee Checkin")
                    checkin.update(
                        {
                            "employee": employee.name,
                            "time": punch_time,
                            "log_type": log_type,
                            "shift": shift_name,
                            "device_id": "DEMO-SYNTHETIC",
                        }
                    )
                    if _has_field("Employee Checkin", "custom_face_verification_status"):
                        checkin.custom_face_verification_status = "Disabled"
                    if _has_field("Employee Checkin", "custom_liveness_status"):
                        checkin.custom_liveness_status = "Disabled"
                    if _has_field("Employee Checkin", "latitude"):
                        checkin.latitude = DEMO_LOCATION[0]
                        checkin.longitude = DEMO_LOCATION[1]
                    if _has_field("Employee Checkin", "custom_gps_accuracy_m"):
                        checkin.custom_gps_accuracy_m = 35
                    if _has_field("Employee Checkin", "custom_gps_captured_at"):
                        checkin.custom_gps_captured_at = punch_time
                    if _has_field("Employee Checkin", "custom_client_request_id"):
                        checkin.custom_client_request_id = "demo-%s-%s-%s" % (
                            employee.name,
                            workday.strftime("%Y%m%d"),
                            log_index,
                        )
                    checkin.insert()
                    checkin_count += 1

                expected_statuses[(employee.name, workday)] = (
                    "Half Day" if is_half else "Present",
                    late,
                    early,
                )

        auto_attendance_processed = []
        for shift_name in shift_names.values():
            shift = frappe.get_doc("Shift Type", shift_name)
            process = getattr(shift, "process_auto_attendance", None)
            if callable(process):
                process()
                auto_attendance_processed.append(shift_name)

        manual_attendance = 0
        for row in employee_rows:
            employee = row["employee"]
            if row["record"].get("existing"):
                continue
            for workday in working_dates:
                if (employee.name, workday) in approved_days:
                    continue
                expected = expected_statuses.get((employee.name, workday))
                if not expected:
                    continue
                if frappe.db.exists("Attendance", {"employee": employee.name, "attendance_date": workday}):
                    continue
                status, late, early = expected
                attendance = frappe.new_doc("Attendance")
                attendance.update(
                    {
                        "employee": employee.name,
                        "employee_name": employee.employee_name,
                        "company": COMPANY,
                        "department": employee.department,
                        "attendance_date": workday,
                        "status": status,
                        "shift": shift_by_employee[employee.name],
                        "late_entry": 1 if late else 0,
                        "early_exit": 1 if early else 0,
                    }
                )
                if status == "Half Day":
                    attendance.half_day_status = "Present"
                if _has_field("Attendance", "remarks"):
                    attendance.remarks = "Synthetic demonstration attendance record"
                attendance.insert()
                attendance.submit()
                manual_attendance += 1

        summary["modules"]["attendance"] = {
            "history_start": history_start.isoformat(),
            "history_end": history_end.isoformat(),
            "working_dates": len(working_dates),
            "attendance_records": _count(
                "Attendance",
                {
                    "company": COMPANY,
                    "attendance_date": ["between", [history_start, history_end]],
                },
            ),
            "synthetic_checkins": _count(
                "Employee Checkin",
                {
                    "device_id": "DEMO-SYNTHETIC",
                    "time": ["between", [datetime.combine(history_start, time.min), datetime.combine(history_end, time.max)]],
                },
            ),
            "new_checkins_this_run": checkin_count,
            "manual_attendance_fallbacks": manual_attendance,
            "auto_attendance_processed_shifts": auto_attendance_processed,
            "approved_leave_days": len(approved_days),
            "photo_evidence_created": 0,
        }
        frappe.db.commit()
    except Exception as exc:
        _record_failure(failures, "attendance", exc)
        frappe.db.rollback()

    try:
        structures, assignments = _ensure_payroll_masters(employee_rows)
        payroll_settings = frappe.get_single("Payroll Settings")
        payroll_settings.payroll_based_on = "Attendance"
        payroll_settings.consider_unmarked_attendance_as = "Absent"
        payroll_settings.save()
        november_start = date(today.year, today.month - 1, 1) if today.month > 1 else date(today.year - 1, 12, 1)
        november_end = date(today.year, today.month, 1) - timedelta(days=1)
        period_filters = {"company": COMPANY, "start_date": november_start, "end_date": november_end}
        if not frappe.db.exists("Payroll Period", period_filters):
            payroll_period = frappe.new_doc("Payroll Period")
            payroll_period.update(
                {
                    "company": COMPANY,
                    "start_date": november_start,
                    "end_date": november_end,
                }
            )
            payroll_period.name = "ZA Demo Payroll %s" % november_start.strftime("%Y-%m")
            payroll_period.insert()

        historical_slips = 0
        current_drafts = 0
        for row_index, row in enumerate(employee_rows):
            employee = row["employee"]
            if employee.date_of_joining <= november_end:
                savepoint = "za_hist_slip_%02d" % row_index
                frappe.db.savepoint(savepoint)
                try:
                    _ensure_salary_slip(
                        employee,
                        structures[employee.name],
                        assignments[employee.name],
                        november_start,
                        november_end,
                        draft=False,
                        refresh=True,
                    )
                    historical_slips += 1
                except Exception as exc:
                    _record_failure(failures, "historical salary slip " + employee.name, exc)
                    frappe.db.rollback(save_point=savepoint)
            savepoint = "za_current_slip_%02d" % row_index
            frappe.db.savepoint(savepoint)
            try:
                _ensure_salary_slip(
                    employee,
                    structures[employee.name],
                    assignments[employee.name],
                    date(today.year, today.month, 1),
                    yesterday,
                    draft=True,
                    refresh=True,
                )
                current_drafts += 1
            except Exception as exc:
                _record_failure(failures, "current draft salary slip " + employee.name, exc)
                frappe.db.rollback(save_point=savepoint)
        summary["modules"]["payroll"] = {
            "salary_structures": _count("Salary Structure", {"company": COMPANY}),
            "salary_assignments": _count("Salary Structure Assignment", {"company": COMPANY}),
            "salary_slips": _count("Salary Slip", {"company": COMPANY, "docstatus": ["<", 2]}),
            "cancelled_salary_slips": _count("Salary Slip", {"company": COMPANY, "docstatus": 2}),
            "payroll_based_on": payroll_settings.payroll_based_on,
            "unmarked_attendance_as": payroll_settings.consider_unmarked_attendance_as,
            "historical_slips_created_or_reused": historical_slips,
            "current_period_draft_slips_created_or_reused": current_drafts,
            "statutory_components_enabled": False,
        }
        frappe.db.commit()
    except Exception as exc:
        _record_failure(failures, "payroll", exc)
        frappe.db.rollback()

    try:
        expense_types = [
            "Fuel",
            "Local Conveyance",
            "Hotel Accommodation",
            "Railway and Bus Travel",
            "Commissioning Expenses",
            "Instrument Calibration",
        ]
        for expense_type in expense_types:
            if not frappe.db.exists("Expense Claim Type", expense_type):
                doc = frappe.new_doc("Expense Claim Type")
                doc.expense_type = expense_type
                doc.insert()
        company_doc = frappe.get_doc("Company", COMPANY)
        expense_names = expense_types + ["Food", "Travel"]
        descriptions = [
            "Customer factory visit - synthetic demonstration",
            "Field fuel reimbursement - synthetic demonstration",
            "Local conveyance - synthetic demonstration",
            "Hotel stay for commissioning - synthetic demonstration",
            "Food allowance during site work - synthetic demonstration",
            "Rail or bus travel to customer site - synthetic demonstration",
            "Instrumentation calibration consumables - synthetic demonstration",
        ]
        claim_count = 0
        for i in range(36):
            row = employee_rows[i % len(employee_rows)]
            employee = row["employee"]
            claim_date = history_start + timedelta(days=(i * 7) % 40)
            status_type = i % 3
            approver = employee.expense_approver or finance_manager["user"].name
            existing = frappe.get_all(
                "Expense Claim",
                filters={
                    "employee": employee.name,
                    "posting_date": claim_date,
                    "remark": "ZA-DEMO-EXP-%02d" % i,
                },
                pluck="name",
                limit=1,
            )
            if existing:
                continue
            claim = frappe.new_doc("Expense Claim")
            claim.update(
                {
                    "employee": employee.name,
                    "department": employee.department,
                    "company": COMPANY,
                    "expense_approver": approver,
                    "currency": "INR",
                    "exchange_rate": 1,
                    "posting_date": claim_date,
                    "payable_account": company_doc.default_payable_account,
                    "cost_center": company_doc.cost_center,
                    "remark": "ZA-DEMO-EXP-%02d" % i,
                }
            )
            claim.append(
                "expenses",
                {
                    "expense_type": expense_names[i % len(expense_names)],
                    "description": descriptions[i % len(descriptions)],
                    "expense_date": claim_date,
                    "amount": 850 + (i % 9) * 275,
                    "sanctioned_amount": 850 + (i % 9) * 275,
                    "default_account": company_doc.default_expense_account,
                    "cost_center": company_doc.cost_center,
                },
            )
            if status_type == 0:
                claim.insert()
            else:
                old_user = frappe.session.user
                frappe.set_user(approver)
                try:
                    claim.approval_status = "Approved" if status_type == 1 else "Rejected"
                    claim.insert()
                    claim.submit()
                finally:
                    frappe.set_user(old_user)
            claim_count += 1
        summary["modules"]["expenses"] = {
            "claims": _count("Expense Claim", {"company": COMPANY}),
            "approved": _count("Expense Claim", {"company": COMPANY, "approval_status": "Approved"}),
            "pending": _count("Expense Claim", {"company": COMPANY, "approval_status": "Draft"}),
            "rejected": _count("Expense Claim", {"company": COMPANY, "approval_status": "Rejected"}),
            "claims_created_this_run": claim_count,
        }
        frappe.db.commit()
    except Exception as exc:
        _record_failure(failures, "expenses", exc)
        frappe.db.rollback()

    try:
        project_groups = [[] for _ in PROJECT_NAMES]
        for index, row in enumerate(employee_rows):
            project_groups[index % len(PROJECT_NAMES)].append(row["employee"])
        projects = []
        tasks = []
        for index, project_name in enumerate(PROJECT_NAMES):
            members = project_groups[index]
            department = members[0].department if members else departments["Management"]
            project = _ensure_project(project_name, COMPANY, members, department)
            projects.append(project)
            tasks.append(
                _ensure_task(
                    project_name + " - Design and commissioning",
                    project.name,
                    COMPANY,
                    department,
                )
            )

        if not frappe.db.exists("Activity Type", "Engineering Demo Activity"):
            activity = frappe.new_doc("Activity Type")
            activity.activity_type = "Engineering Demo Activity"
            activity.insert()

        work_dates = [day for day in working_dates if day not in holiday_dates]
        timesheet_count = 0
        log_index = 0
        for row_index, row in enumerate(employee_rows):
            employee = row["employee"]
            project_index = row_index % len(projects)
            logs = []
            count = 1 if row["record"].get("existing") else 5
            candidate_dates = [
                day
                for day in work_dates
                if day >= employee.date_of_joining and (employee.name, day) not in approved_days
            ][-count:]
            for day in candidate_dates:
                start_dt = datetime.combine(day, time(10, 0)) + timedelta(hours=(log_index % 3))
                logs.append(
                    {
                        "from_time": start_dt,
                        "to_time": start_dt + timedelta(hours=2),
                        "hours": 2,
                        "description": "Synthetic project engineering work",
                    }
                )
                log_index += 1
            if logs:
                _ensure_timesheet(
                    employee,
                    projects[project_index].name,
                    tasks[project_index],
                    "Engineering Demo Activity",
                    logs,
                )
                timesheet_count += 1

        summary["modules"]["projects_timesheets"] = {
            "projects": _count("Project", {"company": COMPANY}),
            "tasks": _count("Task", {"company": COMPANY}),
            "timesheets": _count("Timesheet", {"company": COMPANY}),
            "timesheet_detail_rows": _count("Timesheet Detail", {"parenttype": "Timesheet"}),
            "timesheets_created_or_reused": timesheet_count,
        }
        frappe.db.commit()
    except Exception as exc:
        _record_failure(failures, "projects and timesheets", exc)
        frappe.db.rollback()

    try:
        recruitment_counts = {
            "job_openings": 0,
            "job_applicants": 0,
            "interviews": 0,
            "interview_feedback": 0,
            "job_offers": 0,
        }
        job_titles = [
            ("Senior PLC Programmer", "Lead PLC Programmer", "PLC, HMI & SCADA Engineering"),
            ("Instrumentation Engineer", "Instrumentation Engineer", "Instrumentation & Calibration"),
            ("Commissioning Engineer", "Commissioning Engineer", "Field Service & Commissioning"),
            ("Panel Design Engineer", "Panel Design Engineer", "Electrical & Panel Engineering"),
            ("Technical Sales Engineer", "Technical Sales Engineer", "Sales & Business Development"),
        ]
        openings = []
        for title, designation, department in job_titles:
            existing = frappe.get_all("Job Opening", filters={"job_title": title, "company": COMPANY}, pluck="name", limit=1)
            if existing:
                opening = frappe.get_doc("Job Opening", existing[0])
            else:
                opening = frappe.new_doc("Job Opening")
                opening.update(
                    {
                        "job_title": title,
                        "designation": designations[designation],
                        "company": COMPANY,
                        "department": departments[department],
                        "employment_type": "Full-time",
                        "status": "Open",
                        "currency": "INR",
                    }
                )
                opening.insert()
            openings.append(opening)
            recruitment_counts["job_openings"] += 1

        applicant_names = [
            ("Aarohi Menon", "PLC", 0),
            ("Siddharth Bhat", "Controls", 0),
            ("Nandita Kulkarni", "Instrumentation", 1),
            ("Harsh Vora", "Calibration", 1),
            ("Pallavi Rao", "Commissioning", 2),
            ("Raghav Shetty", "Field Service", 2),
            ("Sneha Kapoor", "Electrical", 3),
            ("Abhinav Nair", "Panel Design", 3),
            ("Ira Desai", "Technical Sales", 4),
            ("Kunal Shah", "Technical Sales", 4),
            ("Leela Iyer", "SCADA", 0),
            ("Varun Joshi", "PLC", 0),
            ("Madhavi Rao", "Calibration", 1),
            ("Ritesh Menon", "Commissioning", 2),
            ("Tara Mehta", "Sales", 4),
        ]
        applicants = []
        for i, (name, role_name, opening_index) in enumerate(applicant_names, start=1):
            email = "candidate%02d@%s" % (i, DEMO_DOMAIN)
            existing = frappe.get_all("Job Applicant", filters={"email_id": email}, pluck="name", limit=1)
            if existing:
                applicant = frappe.get_doc("Job Applicant", existing[0])
            else:
                applicant = frappe.new_doc("Job Applicant")
                applicant.update(
                    {
                        "applicant_name": name,
                        "email_id": email,
                        "job_title": openings[opening_index].name,
                        "designation": openings[opening_index].designation,
                        "status": ["Open", "Shortlisted", "Rejected"][i % 3],
                        "currency": "INR",
                    }
                )
                applicant.insert()
            applicants.append(applicant)
            recruitment_counts["job_applicants"] += 1

        skill = _ensure_named(
            "Skill",
            {"skill_name": "Industrial Automation"},
            {"skill_name": "Industrial Automation"},
        )
        interview_types = frappe.get_all(
            "Interview Type",
            filters={"interview_type_name": "Technical Interview"},
            pluck="name",
            limit=1,
        )
        if interview_types:
            interview_type = interview_types[0]
        else:
            interview_type_doc = frappe.new_doc("Interview Type")
            interview_type_doc.interview_type_name = "Technical Interview"
            interview_type_doc.append(
                "expected_skill_set",
                {"skill": skill.name, "description": "Industrial automation fundamentals"},
            )
            interview_type_doc.insert()
            interview_type = interview_type_doc.name

        hr_interviewer = frappe.get_doc("User", hr_manager["user"].name)
        _add_role(hr_interviewer, "Interviewer")
        hr_interviewer.save()
        for i, applicant in enumerate(applicants[:8]):
            existing = frappe.get_all(
                "Interview",
                filters={"job_applicant": applicant.name},
                pluck="name",
                limit=1,
            )
            if existing:
                interview = frappe.get_doc("Interview", existing[0])
            else:
                interview = frappe.new_doc("Interview")
                interview.update(
                    {
                        "interview_type": interview_type,
                        "job_applicant": applicant.name,
                        "job_opening": applicant.job_title,
                        "designation": applicant.designation,
                        "status": "Cleared" if i % 2 else "Rejected",
                        "scheduled_on": history_end - timedelta(days=i + 1),
                        "from_time": time(10 + i % 5, 0),
                        "to_time": time(11 + i % 5, 0),
                    }
                )
                interview.insert()
            if not any(detail.interviewer == hr_interviewer.name for detail in interview.interview_details):
                interview.append("interview_details", {"interviewer": hr_interviewer.name})
                interview.save()
            recruitment_counts["interviews"] += 1
            if not frappe.db.exists("Interview Feedback", {"interview": interview.name}):
                feedback = frappe.new_doc("Interview Feedback")
                feedback.update(
                    {
                        "interview": interview.name,
                        "interview_type": interview_type,
                        "job_applicant": applicant.name,
                        "interviewer": hr_interviewer.name,
                        "result": "Cleared" if i % 2 else "Rejected",
                        "feedback": "Synthetic evaluation for demonstration only",
                    }
                )
                feedback.append("skill_assessment", {"skill": skill.name, "rating": 3})
                old_user = frappe.session.user
                frappe.set_user(hr_interviewer.name)
                try:
                    feedback.insert()
                finally:
                    frappe.set_user(old_user)
                recruitment_counts["interview_feedback"] += 1

        for i, applicant in enumerate(applicants[8:10]):
            if frappe.db.exists("Interview", {"job_applicant": applicant.name}):
                continue
            interview = frappe.new_doc("Interview")
            interview.update(
                {
                    "interview_type": interview_type,
                    "job_applicant": applicant.name,
                    "job_opening": applicant.job_title,
                    "designation": applicant.designation,
                    "status": "Pending",
                    "scheduled_on": today + timedelta(days=i + 1),
                    "from_time": time(10 + i, 0),
                    "to_time": time(11 + i, 0),
                }
            )
            interview.append("interview_details", {"interviewer": hr_interviewer.name})
            interview.insert()
            recruitment_counts["interviews"] += 1

        for i, applicant in enumerate(applicants[:4]):
            existing = frappe.get_all("Job Offer", filters={"job_applicant": applicant.name}, pluck="name", limit=1)
            if existing:
                continue
            offer = frappe.new_doc("Job Offer")
            offer.update(
                {
                    "job_applicant": applicant.name,
                    "applicant_name": applicant.applicant_name,
                    "applicant_email": applicant.email_id,
                    "offer_date": history_end - timedelta(days=2),
                    "company": COMPANY,
                    "department": departments[job_titles[i][2]],
                    "designation": applicant.designation,
                    "currency": "INR",
                    "status": "Draft",
                }
            )
            offer.insert()
            recruitment_counts["job_offers"] += 1
        applicant_names = [applicant.name for applicant in applicants]
        recruitment_counts["interviews"] = _count("Interview", {"job_applicant": ["in", applicant_names]})
        recruitment_counts["interview_feedback"] = _count(
            "Interview Feedback", {"job_applicant": ["in", applicant_names]}
        )
        recruitment_counts["job_offers"] = _count("Job Offer", {"company": COMPANY})
        summary["modules"]["recruitment"] = {
            **recruitment_counts,
            "interview_type_available": bool(interview_type),
        }
        frappe.db.commit()
    except Exception as exc:
        _record_failure(failures, "recruitment", exc)
        frappe.db.rollback()

    try:
        confirmation_records = 0
        for row in employee_rows:
            if row["record"].get("existing"):
                continue
            employee = row["employee"]
            changed = False
            confirmation_date = employee.date_of_joining + timedelta(days=180)
            if _has_field("Employee", "scheduled_confirmation_date") and not employee.scheduled_confirmation_date:
                employee.scheduled_confirmation_date = confirmation_date
                changed = True
            if _has_field("Employee", "final_confirmation_date") and not employee.final_confirmation_date:
                employee.final_confirmation_date = confirmation_date
                changed = True
            if changed:
                employee.save()
            if employee.final_confirmation_date or employee.scheduled_confirmation_date:
                confirmation_records += 1
        summary["modules"]["probation_confirmation"] = {
            "employee_profiles_with_confirmation_dates": confirmation_records,
        }
        frappe.db.commit()
    except Exception as exc:
        _record_failure(failures, "probation and confirmation", exc)
        frappe.db.rollback()

    try:
        summary["modules"]["training_skills"] = _ensure_training_data(employee_rows, history_end)
        frappe.db.commit()
    except Exception as exc:
        _record_failure(failures, "training and skills", exc)
        frappe.db.rollback()

    try:
        summary["modules"]["travel_and_advances"] = _ensure_travel_and_advances(
            employee_rows, today, history_end
        )
        frappe.db.commit()
    except Exception as exc:
        _record_failure(failures, "travel and advances", exc)
        frappe.db.rollback()

    try:
        summary["modules"]["boarding"] = _ensure_boarding_data(today)
        frappe.db.commit()
    except Exception as exc:
        _record_failure(failures, "boarding and separation", exc)
        frappe.db.rollback()

    try:
        summary["modules"]["grievances"] = _ensure_grievance_data(employee_rows, history_end)
        frappe.db.commit()
    except Exception as exc:
        _record_failure(failures, "grievances", exc)
        frappe.db.rollback()

    try:
        summary["modules"]["appraisals"] = _ensure_appraisal_data(
            employee_rows, history_start, history_end
        )
        frappe.db.commit()
    except Exception as exc:
        _record_failure(failures, "appraisals", exc)
        frappe.db.rollback()

    summary["modules"]["final_counts"] = {
        "active_employees": _count("Employee", {"company": COMPANY, "status": "Active"}),
        "linked_enabled_users": _count(
            "Employee",
            {"company": COMPANY, "status": "Active", "user_id": ["is", "set"]},
        ),
        "enabled_users": sum(
            1
            for row in frappe.get_all(
                "Employee",
                filters={"company": COMPANY, "status": "Active"},
                fields=["user_id"],
            )
            if row.user_id and frappe.db.get_value("User", row.user_id, "enabled")
        ),
        "attendance_40_day_records": _count(
            "Attendance",
            {
                "company": COMPANY,
                "attendance_date": ["between", [history_start, history_end]],
            },
        ),
        "checkins_40_day": _count(
            "Employee Checkin",
            {
                "device_id": "DEMO-SYNTHETIC",
                "time": ["between", [datetime.combine(history_start, time.min), datetime.combine(history_end, time.max)]],
            },
        ),
        "leave_applications": _count("Leave Application", {"company": COMPANY}),
        "salary_slips": _count("Salary Slip", {"company": COMPANY, "docstatus": ["<", 2]}),
        "cancelled_salary_slips": _count("Salary Slip", {"company": COMPANY, "docstatus": 2}),
        "expense_claims": _count("Expense Claim", {"company": COMPANY}),
        "projects": _count("Project", {"company": COMPANY}),
        "timesheets": _count("Timesheet", {"company": COMPANY}),
        "job_openings": _count("Job Opening", {"company": COMPANY}),
        "job_applicants": _count("Job Applicant"),
        "employee_advances": _count("Employee Advance", {"company": COMPANY}),
        "travel_requests": _count("Travel Request", {"company": COMPANY}),
        "training_events": _count("Training Event", {"company": COMPANY}),
        "appraisals": _count("Appraisal", {"company": COMPANY}),
        "grievances": _count("Employee Grievance"),
        "onboarding_records": _count("Employee Onboarding", {"company": COMPANY}),
        "separation_workflows": _count("Employee Separation", {"company": COMPANY}),
    }
    summary["department_counts"] = {
        department: _count("Employee", {"company": COMPANY, "status": "Active", "department": department_id})
        for department, department_id in departments.items()
    }
    summary["roles_by_user"] = {
        row["username"]: sorted({role.role for role in row["user"].roles})
        for row in employee_rows
    }
    _write_secret_file(private_dir / "zautomation_demo_seed_summary.json", summary)

    csv_path = Path("/workspace/ZAUTOMATION_EMPLOYEES.csv")
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "No.",
                "Employee ID",
                "Name",
                "Department",
                "Designation",
                "Username",
                "Shift",
                "Roles",
                "Email",
                "Mobile",
                "Joining Date",
                "Status",
            ]
        )
        for index, row in enumerate(employee_rows, start=1):
            employee = row["employee"]
            writer.writerow(
                [
                    index,
                    employee.name,
                    employee.employee_name,
                    employee.department,
                    employee.designation,
                    row["username"],
                    row["record"]["shift"],
                    ", ".join(sorted({role.role for role in row["user"].roles})),
                    employee.personal_email or "",
                    employee.cell_number or "",
                    employee.date_of_joining,
                    employee.status,
                ]
            )

    credential_rows = [
        (
            index,
            row["employee"].name,
            row["employee"].employee_name,
            row["employee"].department,
            row["employee"].designation,
            row["username"],
            row["password"],
            row["record"]["shift"],
            ", ".join(sorted({role.role for role in row["user"].roles})),
        )
        for index, row in enumerate(employee_rows, start=1)
    ]
    manager_rows = [row for row in employee_rows if row["record"].get("department_manager")]
    handoff = [
        "# Zautomation Demo Credentials",
        "",
        "> Local demonstration only. Synthetic passwords are sensitive. Rotate all credentials before any public or production deployment.",
        "> Administrator and employee testing must use separate browser profiles or separate browsers.",
        "",
        "## Administrator",
        "",
        "- Login URL: http://hrms.localhost:8000/",
        "- Username: Administrator",
        "- Password: admin",
        "- Warning: `admin` is intentionally weak and must not be used in a public or production deployment.",
        "",
        "## HR Manager",
        "",
    ]
    hr_row = next(row for row in manager_rows if row["record"]["designation"] == "HR Manager")
    handoff.extend(
        [
            "- Name: " + hr_row["employee"].employee_name,
            "- Employee ID: " + hr_row["employee"].name,
            "- Login URL: http://hrms.localhost:8000/hrms",
            "- Username: " + hr_row["username"],
            "- Password: " + hr_row["password"],
            "- Assigned roles: " + ", ".join(sorted({role.role for role in hr_row["user"].roles})),
            "",
            "## Department Managers",
            "",
        ]
    )
    for row in manager_rows:
        handoff.extend(
            [
                "- **%s — %s**: %s / %s (roles: %s)"
                % (
                    row["record"]["department"],
                    row["employee"].employee_name,
                    row["username"],
                    row["password"],
                    ", ".join(sorted({role.role for role in row["user"].roles})),
                )
            ]
        )
    handoff.extend(["", "## Accounts and Payroll", ""])
    for row in employee_rows:
        if "Accounts Manager" in {role.role for role in row["user"].roles} or "Accounts User" in {
            role.role for role in row["user"].roles
        }:
            handoff.append(
                "- %s (%s): %s / %s; roles: %s"
                % (
                    row["employee"].employee_name,
                    row["employee"].name,
                    row["username"],
                    row["password"],
                    ", ".join(sorted({role.role for role in row["user"].roles})),
                )
            )
    handoff.extend(
        [
            "",
            "## All Employees",
            "",
            "| No. | Employee ID | Name | Department | Designation | Username | Password | Shift | Roles |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for values in credential_rows:
        handoff.append("| " + " | ".join(str(value).replace("|", "/") for value in values) + " |")
    handoff.extend(
        [
            "",
            "## Individual Testing Instructions",
            "",
            "- Open the employee portal at http://hrms.localhost:8000/hrms and sign in with that employee's username and password.",
            "- Check profile, attendance history/calendar, leave balances/applications, expense claims, employee advances, salary slips, notifications, and check-in/out controls available to the role.",
            "- Expected restrictions: ordinary employees can access only their own employee-linked records; they must not see another employee's salary slip or private attendance photo.",
            "- Test a check-in/out only after browser GPS/camera permission and location are authorized; historical seed records do not contain photographs or fabricated biometric results.",
            "- Managers can inspect and approve direct-report leave and expense requests; HR Manager can inspect HR workflows; Accounts/Payroll roles can inspect payroll records.",
            "- Test approvals from the manager account by opening the pending approval lists and submitting the normal approve/reject action. Inspect the seeded Open leave applications and Draft expense claims.",
            "- Download available payslips from the Salary Slip list after opening the individual slip. November payroll excludes the preserved employee whose recorded joining date is December 10.",
            "- The Administrator portal is http://hrms.localhost:8000/; use the Administrator section above.",
            "- Use separate browser profiles or separate browsers for Administrator and Employee tests to avoid sharing sessions.",
            "- Expected Administrator views: exactly 30 active Zautomation employees, distribution by department, organization chart, historical attendance, pending approvals, and project/recruitment records.",
            "- These are synthetic data checks. Physical-device GPS/camera behavior requires separate real-device validation.",
            "",
        ]
    )
    handoff_path = private_dir / "ZAUTOMATION_DEMO_CREDENTIALS.md"
    handoff_path.write_text("\n".join(handoff), encoding="utf-8")
    try:
        handoff_path.chmod(0o600)
    except OSError:
        pass

    frappe.db.commit()
    print("SEED_SUMMARY", json.dumps(summary, sort_keys=True))
    print("CSV_WRITTEN", str(csv_path))
    print("CREDENTIAL_HANDOFF_WRITTEN_TO_PRIVATE_STORAGE", handoff_path.name)


if __name__ == "__main__":
    seed()
