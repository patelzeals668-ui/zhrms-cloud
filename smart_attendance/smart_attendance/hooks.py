app_name = "smart_attendance"
app_title = "Smart Attendance"
app_publisher = "THE AFTER HRMS"
app_description = "Secure GPS and camera evidence for native HRMS employee check-ins"
app_email = "support@example.com"
app_license = "GNU General Public License v3"
app_logo_url = "/assets/smart_attendance/images/the-after-hrms.svg"

required_apps = ["hrms"]

after_install = "smart_attendance.install.after_install"
after_migrate = [
	"smart_attendance.install.after_migrate",
	"smart_attendance.branding.apply_branding",
]

doc_events = {
	"Employee Checkin": {
		"validate": "smart_attendance.validation.validate_employee_checkin",
	}
}
