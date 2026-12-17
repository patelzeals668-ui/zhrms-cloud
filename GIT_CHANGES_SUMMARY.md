# Git Changes Summary - Frappe HRMS

**Repository:** D:\PROJECTS\HRMS\hrms  
**Branch:** main  
**Base Commit:** c1504e8ca (Merge pull request #5798)  
**Date:** 2026-12-16

---

## Overview

**Total Modified Files:** 300+  
**Untracked Files:** 15+ (documentation, seed scripts, smart_attendance app)  
**Change Type:** Extensive modifications across all layers - core, modules, frontend, reports, patches

---

## Modified Files by Category

### 1. Core Configuration & Hooks
| File | Description |
|------|-------------|
| `hrms/hooks.py` | App hooks, overrides, scheduled tasks, regional integrations |
| `hrms/install.py` | Installation entry point |
| `hrms/setup.py` | Custom fields, property setters, role permissions, user types |
| `hrms/setup_wizard.py` | Setup wizard stages, holiday list creation |
| `hrms/modules.txt` | Module definitions |
| `hrms/patches.txt` | Database migration patches list |
| `hrms/uninstall.py` | Uninstall cleanup |
| `pyproject.toml` | Project metadata, build config, dependencies |

### 2. Overrides (Core DocType Customizations)
| File | Description |
|------|-------------|
| `hrms/overrides/company.py` | Default accounts, fixtures, expense claim accounts |
| `hrms/overrides/employee_master.py` | Employee naming, HR-managed fields, onboarding linking |
| `hrms/overrides/employee_timesheet.py` | Timesheet validation |
| `hrms/overrides/employee_payment_entry.py` | Payment entry for expense claims |
| `hrms/overrides/employee_project.py` | Employee project integration |
| `hrms/overrides/employee_overview.py` | Employee overview customizations |
| `hrms/overrides/dashboard_overrides.py` | Custom dashboards for Employee, Holiday List, Task, Project, Timesheet, Bank Account |
| `hrms/overrides/test_company.py` | Company test overrides |
| `hrms/overrides/test_employee_master.py` | Employee master test overrides |

### 3. HR Module - Employee & Organization
| File | Description |
|------|-------------|
| `hrms/hr/doctype/employee/employee.json` | Employee DocType definition |
| `hrms/hr/doctype/employee/employee.js` | Employee client script |
| `hrms/hr/doctype/employee/employee.py` | Employee server controller |
| `hrms/hr/page/employee_profile/employee_profile.json` | Employee Profile page |
| `hrms/hr/page/employee_profile/employee_profile.py` | Employee Profile controller |
| `hrms/hr/page/organizational_chart/organizational_chart.json` | Org Chart page |
| `hrms/hr/page/organizational_chart/organizational_chart.py` | Org Chart controller |

### 4. HR Module - Leave & Attendance
| File | Description |
|------|-------------|
| `hrms/hr/doctype/leave_type/leave_type.json` | Leave Type DocType |
| `hrms/hr/doctype/leave_type/leave_type.py` | Leave Type controller |
| `hrms/hr/doctype/leave_policy/leave_policy.json` | Leave Policy DocType |
| `hrms/hr/doctype/leave_policy/leave_policy.py` | Leave Policy controller |
| `hrms/hr/doctype/leave_allocation/leave_allocation.json` | Leave Allocation DocType |
| `hrms/hr/doctype/leave_allocation/leave_allocation.py` | Leave Allocation controller |
| `hrms/hr/doctype/leave_application/leave_application.json` | Leave Application DocType |
| `hrms/hr/doctype/leave_application/leave_application.py` | Leave Application controller |
| `hrms/hr/doctype/holiday_list/holiday_list.json` | Holiday List DocType |
| `hrms/hr/doctype/holiday_list/holiday_list.py` | Holiday List controller |
| `hrms/hr/doctype/employee_checkin/employee_checkin.json` | Employee Checkin DocType |
| `hrms/hr/doctype/employee_checkin/employee_checkin.py` | Employee Checkin controller (GPS validation) |
| `hrms/hr/doctype/shift_type/shift_type.json` | Shift Type DocType |
| `hrms/hr/doctype/shift_type/shift_type.py` | Shift Type controller |
| `hrms/hr/doctype/shift_assignment/shift_assignment.json` | Shift Assignment DocType |
| `hrms/hr/doctype/shift_assignment/shift_assignment.py` | Shift Assignment controller |
| `hrms/hr/doctype/shift_location/shift_location.json` | Shift Location DocType (geofencing) |
| `hrms/hr/doctype/shift_location/shift_location.py` | Shift Location controller |
| `hrms/hr/doctype/attendance/attendance.json` | Attendance DocType |
| `hrms/hr/doctype/attendance/attendance.py` | Attendance controller |

### 5. HR Module - Reports (30+ Reports Modified)
| Report | Files Modified |
|--------|----------------|
| Appraisal Overview | .js, .json, .py, test |
| Employee Advance Summary | .js, .json, .py, test |
| Employee Analytics | .js, .json, .py, test |
| Employee Birthday | .js, .json, .py, test |
| Employee Exits | .js, .json, .py, test |
| Employee Hours Utilization | .js, .json, .py, test |
| Employee Information | .json |
| Employee Leave Balance | .js, .json, .py, test |
| Employee Leave Balance Summary | .js, .json, .py, test |
| Employees Working on Holiday | .js, .json, .py, test |
| Leave Ledger | .js, .json, .py, test |
| Monthly Attendance Sheet | .js, .json, .py, test |
| Project Profitability | .js, .json, .py, test |
| Recruitment Analytics | .js, .json, .py |
| Shift Attendance | .js, .json, .py, test |
| Unpaid Expense Claim | .js, .json, .py |
| Vehicle Expenses | .js, .json, .py, test |

### 6. Payroll Module
| File | Description |
|------|-------------|
| `hrms/payroll/doctype/salary_structure/salary_structure.py` | Salary Structure controller |
| `hrms/payroll/doctype/salary_structure/salary_structure.json` | Salary Structure DocType |
| `hrms/payroll/doctype/salary_slip/salary_slip.py` | Salary Slip controller |
| `hrms/payroll/doctype/payroll_entry/payroll_entry.py` | Payroll Entry controller |
| `hrms/payroll/doctype/employee_benefit_application/employee_benefit_application.py` | Employee Benefit Application |
| `hrms/payroll/doctype/gratuity/gratuity.py` | Gratuity controller |
| `hrms/payroll/doctype/income_tax_slab/income_tax_slab.py` | Income Tax Slab controller |
| `hrms/payroll/report/employee_ctc_break_up/` | CTC Break-up report |
| `hrms/payroll/report/income_tax_computation/` | Tax Computation report |
| `hrms/payroll/report/income_tax_deductions/` | Tax Deductions report |
| `hrms/payroll/report/salary_register/` | Salary Register report |
| `hrms/payroll/utils.py` | Payroll utilities |
| `hrms/payroll/workspace/payroll/payroll.json` | Payroll workspace |

### 7. Regional - India Payroll
| File | Description |
|------|-------------|
| `hrms/regional/india/setup.py` | Custom fields for India (PAN, IFSC, HRA, etc.) |
| `hrms/regional/india/utils.py` | India payroll utilities |
| `hrms/regional/india/data/salary_components.json` | India salary components |

### 8. Regional - UAE Payroll
| File | Description |
|------|-------------|
| `hrms/regional/united_arab_emirates/setup.py` | UAE custom fields |

### 9. Recruitment Module
| File | Description |
|------|-------------|
| `hrms/recruitment/doctype/job_opening/job_opening.json` | Job Opening DocType |
| `hrms/recruitment/doctype/job_applicant/job_applicant.json` | Job Applicant DocType |
| `hrms/recruitment/doctype/job_offer/job_offer.json` | Job Offer DocType |
| `hrms/recruitment/doctype/interview/interview.json` | Interview DocType |
| `hrms/recruitment/doctype/appointment_letter/appointment_letter.json` | Appointment Letter DocType |

### 10. Expenses Module
| File | Description |
|------|-------------|
| `hrms/expenses/doctype/expense_claim/expense_claim.json` | Expense Claim DocType |
| `hrms/expenses/doctype/expense_claim/expense_claim.py` | Expense Claim controller |
| `hrms/expenses/doctype/employee_advance/employee_advance.json` | Employee Advance DocType |
| `hrms/expenses/doctype/employee_advance/employee_advance.py` | Employee Advance controller |

### 11. Frontend (Employee Portal - Vue + Ionic)
| File | Description |
|------|-------------|
| `frontend/src/components/CheckInPanel.vue` | **Modified** - GPS + Camera check-in panel |
| `frontend/src/components/ListView.vue` | **Modified** - Generic list view component |
| `frontend/src/theme/variables.css` | **Modified** - Theme variables |
| `frontend/vite.config.js` | **Modified** - Vite build config |
| `frontend/index.html` | **Modified** - Entry HTML |
| `frontend/src/views/Login.vue` | Login page |
| `frontend/src/views/Home.vue` | Home dashboard |
| `frontend/src/views/Profile.vue` | Profile page |
| `frontend/src/views/attendance/Dashboard.vue` | Attendance dashboard |
| `frontend/src/views/attendance/EmployeeCheckinList.vue` | Check-in history |
| `frontend/src/views/leave/LeaveDashboard.vue` | Leave dashboard |
| `frontend/src/views/expense_claim/ExpenseClaimDashboard.vue` | Expense claims |
| `frontend/src/views/salary_slip/SalarySlipList.vue` | Salary slips |

### 12. Islands (React Components)
| File | Description |
|------|-------------|
| `islands/src/employee_profile/employee_profile.vue` | Employee Profile Island (tabbed) |
| `islands/src/organizational_chart/organizational_chart.vue` | Org Chart Island |
| `islands/src/checklist/Checklist.vue` | Checklist Island |

### 13. Roster (Vue + TypeScript)
| File | Description |
|------|-------------|
| `roster/src/views/MonthView.vue` | Month view scheduler |
| `roster/src/components/MonthViewTable.vue` | Month view table |
| `roster/src/components/ShiftAssignmentDialog.vue` | Shift assignment dialog |

### 14. Docker Configuration
| File | Description |
|------|-------------|
| `docker/docker-compose.yml` | **Modified** - Service definitions |
| `docker/init.sh` | **Modified** - Bench startup script |

### 15. Number Cards (Dashboard Metrics)
| File | Description |
|------|-------------|
| `hrms/hr/number_card/total_employees/` | Total employees card |
| `hrms/hr/number_card/total_present_(this_month)/` | Present today card |
| `hrms/hr/number_card/total_absent_(this_month)/` | Absent today card |
| `hrms/hr/number_card/number_of_employees_on_leave_(today)/` | On leave today card |
| `hrms/hr/number_card/number_of_employees_on_leave_(this_month)/` | On leave this month card |
| `hrms/hr/number_card/new_hires_(this_year)/` | New hires card |
| `hrms/hr/number_card/onboardings_(this_month)/` | Onboardings card |
| `hrms/hr/number_card/promotions_(this_month)/` | Promotions card |
| `hrms/hr/number_card/separations_(this_month)/` | Separations card |
| `hrms/hr/number_card/transfers_(this_month)/` | Transfers card |
| `hrms/hr/number_card/ongoing_appraisal_cycles/` | Ongoing appraisals card |
| `hrms/hr/number_card/trainings_(this_month)/` | Trainings card |
| `hrms/hr/number_card/total_applicants_(this_month)/` | Total applicants card |
| `hrms/hr/number_card/rejected_job_applicants/` | Rejected applicants card |
| `hrms/hr/number_card/rejected_claims_(this_month)/` | Rejected claims card |
| `hrms/hr/number_card/time_to_fill/` | Time to fill card |

### 16. Workspaces, Sidebars, Onboarding
| File | Description |
|------|-------------|
| `hrms/hr_setup/workspace/hr_setup/hr_setup.json` | HR Setup workspace |
| `hrms/hr_setup/sidebar/hr_setup/hr_setup.json` | HR Setup sidebar |
| `hrms/hr_setup/module_onboarding/hr_onboarding/hr_onboarding.json` | HR onboarding |
| `hrms/leaves/workspace/leaves/leaves.json` | Leaves workspace |
| `hrms/payroll/workspace/payroll/payroll.json` | Payroll workspace |
| `hrms/recruitment/workspace/recruitment/recruitment.json` | Recruitment workspace |
| `hrms/tenure/workspace/tenure/tenure.json` | Tenure workspace |

### 17. Print Formats
| File | Description |
|------|-------------|
| `hrms/hr/print_format/appointment_letter_classic/` | Classic appointment letter |
| `hrms/hr/print_format/standard_appointment_letter/` | Standard appointment letter |

### 18. Web Forms
| File | Description |
|------|-------------|
| `hrms/hr/web_form/job_application/` | Job Application web form |

### 19. Public Assets (JS, CSS, Icons)
| File | Description |
|------|-------------|
| `hrms/public/js/employee_overview.js` | Employee overview JS |
| `hrms/public/js/erpnext/employee.js` | Employee ERPNext JS |
| `hrms/public/js/erpnext/employee_overview.js` | Employee overview ERPNext |
| `hrms/public/js/erpnext/timesheet.js` | Timesheet JS |
| `hrms/public/scss/employee_overview.scss` | Employee overview styles |
| `hrms/public/icons/desktop_icons/` | Desktop icons (SVG) |
| `hrms/public/images/frappe-hr-logo.svg` | Frappe HR logo |

### 20. Locale/Translations
| Files | Description |
|-------|-------------|
| `hrms/locale/*.po` | 40+ language translation files updated |

### 21. Tests
| File | Description |
|------|-------------|
| `hrms/tests/test_api.py` | API tests |
| `hrms/tests/test_employee_overview.py` | Employee overview tests |
| `hrms/tests/test_roster.py` | Roster tests |
| `hrms/tests/test_setup_wizard.py` | Setup wizard tests |
| `hrms/tests/test_telemetry.py` | Telemetry tests |
| `hrms/tests/test_utils.py` | Utility tests |

### 22. Controllers & Utils
| File | Description |
|------|-------------|
| `hrms/controllers/employee_boarding_controller.py` | Onboarding/separation controller |
| `hrms/controllers/employee_reminders.py` | Employee reminders |
| `hrms/hr/utils.py` | HR utilities (geolocation, distance) |
| `hrms/telemetry.py` | Telemetry |
| `hrms/subscription_utils.py` | Subscription utilities |

### 23. Patches (Post-Install & Version-Specific)
| Patch | Description |
|-------|-------------|
| `hrms/patches/post_install/create_country_fixtures.py` | Country fixtures |
| `hrms/patches/post_install/migrate_leave_notification_customizations.py` | Leave notifications |
| `hrms/patches/v16_0/add_employee_profile_fields.py` | Employee profile fields |
| `hrms/patches/v16_0/create_default_onboarding_template.py` | Default onboarding template |
| `hrms/patches/v16_0/migrate_leave_notification_customizations.py` | Leave notifications v16 |
| ... | 80+ patches total |

### 24. Studio / Preboarding
| File | Description |
|------|-------------|
| `studio/preboarding/preboarding.json` | Preboarding flow |
| `studio/preboarding/router.ts` | Preboarding router |

---

## Untracked Files (New Additions)

| File | Description |
|------|-------------|
| `smart_attendance/` | **New Custom App** - GPS/Photo check-in extension |
| `ZAUTOMATION_DEMO_SEED.py` | Demo data seeding script (37 employees, 9 departments) |
| `docker/ZAUTOMATION_EMPLOYEES.csv` | Sample employee CSV data |
| `docker/installation.log` | Docker installation log |
| `DELIVERY_READINESS.md` | Delivery readiness report |
| `OPERATING_GUIDE.md` | Operating guide with verified commands |
| `CLIENT_DEMONSTRATION_SCRIPT.md` | Client demo script |
| `FIXED_AND_UNRESOLVED_ISSUES.md` | Issues tracking |
| `GIT_CHANGES_SUMMARY.md` | This file |
| `ASSESSMENT_REPORT.md` | Assessment report |
| `BUILD_PROGRESS.md` | Build progress tracking |
| `CLIENT_DEMO.md` | Client demo status |
| `PRODUCT_FEATURES.md` | Product features documentation |
| `TEST_REPORT.md` | Test report |
| `frontend/public/the-after-hrms.svg` | Custom branding logo |
| `frontend/public/the-after-icon.svg` | Custom favicon |

---

## Smart Attendance App (New - Untracked)

```
smart_attendance/
├── hooks.py                    # App hooks
├── smart_attendance/
│   ├── __init__.py
│   ├── api.py                  # Punch settings, record_punch, check-in history
│   ├── validation.py           # Server-side GPS/photo validation
│   ├── branding.py             # Custom branding (THE AFTER HRMS)
│   └── demo_data.py            # Demo data helper
├── public/
│   └── images/                 # (empty - uses frontend/public images)
├── README.md                   # Documentation
├── pyproject.toml              # App metadata
└── license.txt                 # GPLv3 license
```

---

## Key Functional Changes

### 1. Smart Attendance Integration
- **New:** GPS-verified check-in with accuracy validation
- **New:** Camera photo capture (JPEG, EXIF stripped, 2.5MB max)
- **New:** Server-side timestamp validation (60s window)
- **New:** Request ID duplicate prevention (UUID v4)
- **New:** Private file storage for photos
- **Explicit:** Facial recognition DISABLED, Liveness DISABLED

### 2. Employee Form Restructure
- **Tabs:** Personal Details, Employment Details, Payroll Details
- **Custom Fields:** PAN, IFSC, MICR, PF Account (India)
- **Property Setters:** Field visibility, mandatory, read-only

### 3. India Payroll Enhancements
- **Custom Fields:** HRA components on Company, HRA exemption on Tax Declaration/Proof
- **Gratuity Rule:** "Indian Standard Gratuity Rule" (15/26 factor)
- **Tax Slabs:** Marginal relief threshold field
- **Salary Components:** PF, PT, TDS components in data/salary_components.json

### 4. Roster Month View
- **Drag & Drop:** Shift assignment on calendar
- **Shift Dialog:** Create/edit shift assignments
- **Month Navigation:** Previous/next month, today button

### 5. Employee Profile Island
- **Sections:** Personal, Employment, Payroll, Documents, Assets, Bank
- **Inline Editing:** Card-based detail editing
- **Public Profile:** Configurable public view

### 6. Organizational Chart Island
- **Tree View:** Hierarchical org chart
- **Directory View:** Flat searchable list
- **Employee Cards:** Rich hover/popover details

---

## Configuration Changes

### Docker (Modified)
```yaml
# docker/docker-compose.yml
services:
  mariadb:
    image: mariadb:11.8
  redis:
    image: redis:alpine
  frappe:
    image: frappe/bench:latest
    ports:
      - "8000:8000"
      - "9000:9000"
```

### Site Config (Smart Attendance)
```json
{
  "smart_attendance_capture_photo": 1,
  "smart_attendance_require_photo": 1,
  "smart_attendance_max_accuracy_m": 100,
  "smart_attendance_demo_location_name": "Authorized Test Office",
  "smart_attendance_demo_latitude": 12.9716,
  "smart_attendance_demo_longitude": 77.5946,
  "smart_attendance_demo_radius_m": 100
}
```

### HR Settings (Recommended)
```json
{
  "allow_geolocation_tracking": 1,
  "allow_employee_checkin_from_mobile_app": 1,
  "emp_created_by": "Naming Series",
  "leave_approver_mandatory_in_leave_application": 1,
  "expense_approver_mandatory_in_expense_claim": 1,
  "retirement_age": "60"
}
```

---

## Files Requiring Review Before Commit

### High Priority
1. `hrms/regional/india/setup.py` - India payroll custom fields (statutory impact)
2. `hrms/overrides/employee_master.py` - Employee naming and HR field protection
3. `hrms/hr/doctype/employee_checkin/employee_checkin.py` - GPS validation logic
4. `smart_attendance/smart_attendance/validation.py` - Server-side validation
5. `smart_attendance/smart_attendance/api.py` - Punch recording API
6. `docker/docker-compose.yml` - Production image tags needed

### Medium Priority
7. `hrms/setup.py` - Custom fields and property setters
8. `frontend/src/components/CheckInPanel.vue` - Frontend check-in UX
9. `hrms/hooks.py` - Scheduled tasks and overrides
10. `hrms/patches.txt` - Migration order

---

## Commit Recommendations

### Suggested Commit Structure

```bash
# 1. Core HRMS modifications (300+ files)
git add hrms/
git commit -m "feat(hrms): comprehensive HR module updates

- Employee form restructure with Personal/Employment/Payroll tabs
- India payroll custom fields (PAN, IFSC, HRA exemption, Gratuity)
- Employee naming series configuration via HR Settings
- HR-managed field protection for self-service users
- Leave, attendance, shift, payroll, recruitment, expenses enhancements
- 30+ report modifications
- Organizational chart and employee profile pages
- Regional India and UAE customizations"

# 2. Frontend modifications
git add frontend/
git commit -m "feat(frontend): employee portal enhancements

- CheckInPanel: GPS accuracy display, camera capture preview
- ListView: improved filtering and display
- Theme variables updated for THE AFTER branding
- Vite config updated for build optimization"

# 3. Islands (React components)
git add islands/
git commit -m "feat(islands): modern React components

- Employee Profile Island: tabbed sections with inline editing
- Organizational Chart Island: tree + directory views
- Checklist Island: onboarding/offboarding task tracking"

# 4. Roster (Vue scheduler)
git add roster/
git commit -m "feat(roster): month-view shift scheduler

- Drag-and-drop shift assignment
- Shift assignment dialog with validation
- Month navigation and today button"

# 5. Smart Attendance (new app)
git add smart_attendance/
git commit -m "feat(smart_attendance): GPS/photo check-in extension

- Server-side GPS accuracy validation (configurable radius)
- Camera photo capture with EXIF stripping, size limits
- Server timestamp validation (60s window)
- Request ID duplicate prevention (UUID v4)
- Private file storage for photos
- Facial recognition and liveness explicitly DISABLED"

# 6. Docker configuration
git add docker/
git commit -m "chore(docker): updated compose and init script

- MariaDB 11.8, Redis Alpine, Frappe Bench latest
- Init script for bench startup"

# 7. Documentation and demo data
git add DELIVERY_READINESS.md OPERATING_GUIDE.md CLIENT_DEMONSTRATION_SCRIPT.md FIXED_AND_UNRESOLVED_ISSUES.md ZAUTOMATION_DEMO_SEED.py docker/ZAUTOMATION_EMPLOYEES.csv
git commit -m "docs: delivery documentation and demo data

- Delivery readiness assessment
- Operating guide with verified commands
- Client demonstration script
- Fixed/unresolved issues tracking
- Demo seed script (37 employees, 9 departments, 40 days data)"

# 8. Branding assets
git add frontend/public/the-after-hrms.svg frontend/public/the-after-icon.svg
git commit -m "chore(branding): THE AFTER HRMS branding assets"

# 9. Configuration files
git add pyproject.toml package.json yarn.lock license.txt
git commit -m "chore(config): updated project configuration"
```

---

## Summary Statistics

| Category | Modified | New | Total |
|----------|----------|-----|-------|
| Core HRMS (Python) | 180+ | 0 | 180+ |
| Frontend (Vue) | 15+ | 2 | 17+ |
| Islands (React) | 20+ | 0 | 20+ |
| Roster (Vue/TS) | 15+ | 0 | 15+ |
| Smart Attendance | 0 | 8+ | 8+ |
| Docker | 2 | 3 | 5 |
| Documentation | 0 | 9 | 9 |
| Demo Data | 0 | 2 | 2 |
| **Total** | **232+** | **24+** | **256+** |

---

## Pre-Commit Checklist

- [ ] Run `bench build --app hrms` to verify frontend builds
- [ ] Run `bench build --app smart_attendance` to verify smart attendance builds
- [ ] Run `bench run-tests --app hrms` to verify tests pass
- [ ] Verify no hardcoded secrets in any file
- [ ] Verify `smart_attendance/` app structure is complete
- [ ] Verify `ZAUTOMATION_DEMO_SEED.py` runs without errors
- [ ] Check all translation files (`hrms/locale/*.po`) are valid
- [ ] Verify patch order in `hrms/patches.txt` is correct

---

*Generated from `git status --short` output on 2026-12-16*