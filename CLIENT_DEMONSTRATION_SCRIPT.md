# Client Demonstration Script - Frappe HRMS

**Version:** 1.0  
**Date:** 2026-12-16  
**Duration:** 15-20 minutes  
**Audience:** Business Owner, HR Manager, IT Decision Makers

---

## Pre-Demo Checklist (30 minutes before)

### Environment Setup
- [ ] HRMS running at http://hrms.localhost:8000
- [ ] Demo data seeded (run ZAUTOMATION_DEMO_SEED.py)
- [ ] All demo accounts verified working
- [ ] Browser tabs prepared for each role
- [ ] Screen recording ready (optional)

### Demo Accounts Ready
| Role | Email | Password Location |
|------|-------|-------------------|
| Administrator | `Administrator` | `admin` (default) |
| HR Manager | `kavya.nair@zautomation.example.com` | `demo_credentials.json` |
| Department Manager | `neel.desai@zautomation.example.com` | `demo_credentials.json` |
| Employee | `tanvi.rao@zautomation.example.com` | `demo_credentials.json` |

### Browser Setup
- [ ] Chrome/Edge with DevTools closed
- [ ] Incognito/Private window for each role
- [ ] Bookmarks: Dashboard, Employee Portal, Attendance, Leave, Payroll

---

## Demo Script

### Introduction (2 minutes)

**Presenter:** "Welcome to the Frappe HRMS demonstration. Today I'll show you a complete HR and Payroll solution built on the Frappe Framework - open source, modern, and designed for growing companies like yours."

**Key Points to Emphasize:**
- Single integrated platform (no multiple tools)
- Employee self-service portal
- Mobile-responsive (works on phones/tablets)
- GPS-verified attendance with photo capture
- Complete payroll with Indian statutory compliance
- Open source - no vendor lock-in

---

### 1. Administrator Setup (3 minutes)

**Scenario:** Initial company configuration

| Step | Action | Screen | Talking Points |
|------|--------|--------|----------------|
| 1.1 | Login as Administrator | Login page | "Default credentials: Administrator / admin" |
| 1.2 | Navigate to Company > Zautomation | Company List | "Pre-configured demo company: Zautomation (industrial automation)" |
| 1.3 | Open HR Settings | HR Settings | "Central HR configuration" |
| 1.4 | Enable GPS Tracking | HR Settings > Allow Geolocation Tracking | "Required for mobile check-in verification" |
| 1.5 | Enable Mobile Check-in | HR Settings > Allow Employee Checkin from Mobile App | "Employees can punch from phones" |
| 1.6 | Show Leave/Expense Approver settings | HR Settings | "Mandatory approvers prevent unauthorized submissions" |

**Demo Tip:** Keep HR Settings open to show the breadth of configuration options.

---

### 2. HR Manager Dashboard (3 minutes)

**Scenario:** Daily HR operations

| Step | Action | Screen | Talking Points |
|------|--------|--------|----------------|
| 2.1 | Login as HR Manager (kavya.nair) | Login page | "Role-based access - HR Manager sees HR modules" |
| 2.2 | Show HR Dashboard | Desk > HR Setup | "Overview of pending approvals, birthdays, anniversaries" |
| 2.3 | Open Employee List | HR > Employee > Employee List | "37 employees across 9 departments" |
| 2.4 | Click Organizational Chart | HR > Organizational Chart | "Interactive org chart - click to navigate" |
| 2.5 | Open Employee Profile (Neel Desai) | Employee Profile Island | "Tabbed view: Personal, Employment, Payroll, Documents, Assets" |
| 2.6 | Show Leave Balance | Employee > Leave Balance | "Real-time leave balances per type" |

**Highlight:** "Notice the modern UI - this is the new Frappe UI with React Islands for complex views."

---

### 3. Employee Self-Service Portal (4 minutes)

**Scenario:** Employee daily workflow

| Step | Action | Screen | Talking Points |
|------|--------|--------|----------------|
| 3.1 | Login as Employee (tanvi.rao) | Employee Portal Login | "Clean, mobile-first employee portal" |
| 3.2 | Show Home Dashboard | Home | "My attendance, leave balance, pending approvals" |
| 3.3 | Navigate to Attendance | Attendance tab | "Check-in/out with GPS verification" |
| 3.4 | **LIVE DEMO: Check In** | Attendance > Check In button | "Tap Check In - browser requests location" |
| 3.5 | Allow Location Permission | Browser prompt | "GPS coordinates captured with accuracy" |
| 3.6 | **LIVE DEMO: Capture Photo** | Camera preview appears | "Front camera captures photo (EXIF stripped for privacy)" |
| 3.7 | Confirm Check In | Submit button | "Server timestamp recorded, stored securely" |
| 3.8 | Show Check-in History | Employee Checkin List | "History with map links, accuracy, photos" |
| 3.9 | Navigate to Leave | Leave tab | "Apply leave, see balance, track status" |
| 3.10 | Apply for Leave | Leave Application form | "Select type, dates, half-day option, reason" |
| 3.11 | Show Salary Slips | Salary Slips tab | "View/download payslips, tax breakdown" |
| 3.12 | Change Password | Profile > Change Password | "Self-service password management" |

**Critical Demo Moment:** The Check In flow - show GPS accuracy, map preview, photo capture. This is the Smart Attendance differentiator.

**Talking Points During Check In:**
- "GPS accuracy shown in real-time (e.g., 8.2m - well within 100m requirement)"
- "Map preview confirms location visually"
- "Photo captured, re-encoded to remove metadata, stored as private file"
- "Server timestamp prevents time manipulation"
- "Request ID prevents duplicate submissions"
- "Face verification and liveness are explicitly DISABLED - we don't claim biometric verification"

---

### 4. Leave Management Workflow (3 minutes)

**Scenario:** End-to-end leave request and approval

| Step | Action | Screen | Talking Points |
|------|--------|--------|----------------|
| 4.1 | As Employee: Submit Leave | Leave > Apply | "Employee applies for 2 days Casual Leave" |
| 4.2 | As HR Manager: View Pending | Leave > Leave Applications | "HR sees all pending applications" |
| 4.3 | As HR Manager: Approve | Leave Application > Approve | "One-click approve/reject with comments" |
| 4.4 | As Employee: See Status | Leave > My Applications | "Status updates in real-time" |
| 4.5 | Show Leave Balance Report | Reports > Leave Balance | "Department-wise leave balances" |
| 4.6 | Show Leave Ledger | Reports > Leave Ledger | "Complete audit trail of all leave transactions" |
| 4.7 | Show Holiday Calendar | Holiday List | "Country-specific holidays, weekly offs" |

**Key Feature:** "Leave Policy engine handles accrual, carry-forward, encashment automatically via scheduled jobs."

---

### 5. Payroll Processing (3 minutes)

**Scenario:** Monthly payroll run

| Step | Action | Screen | Talking Points |
|------|--------|--------|----------------|
| 5.1 | Show Salary Structures | Payroll > Salary Structure | "Component-based: Earnings, Deductions, Employer Contributions" |
| 5.2 | Show Salary Assignments | Payroll > Salary Structure Assignment | "Employees assigned to structures with effective dates" |
| 5.3 | Create Payroll Entry | Payroll > Payroll Entry > New | "Select period, department, employees" |
| 5.4 | Process Payroll | Payroll Entry > Process | "Calculates all salary slips in batch" |
| 5.5 | View Generated Slips | Payroll Entry > Salary Slips | "All slips created, submitted automatically" |
| 5.6 | Open Sample Salary Slip | Salary Slip | "Detailed breakdown: earnings, deductions, tax, net pay" |
| 5.7 | Show Tax Computation | Salary Slip > Income Tax | "Indian tax regime: old/new, HRA exemption, marginal relief" |
| 5.8 | Show Payroll Reports | Reports > Payroll Reports | "Bank advice, component-wise, department-wise" |

**India Payroll Highlight:** "Built-in Indian statutory components: PF, ESI, PT, TDS, Gratuity. HRA exemption calculated per Section 10(13A). Marginal relief for income > ₹50L/₹1Cr."

---

### 6. Expense Claims (2 minutes)

**Scenario:** Employee expense reimbursement

| Step | Action | Screen | Talking Points |
|------|--------|--------|----------------|
| 6.1 | As Employee: Create Claim | Expense Claims > New | "Select expense type, attach receipts" |
| 6.2 | As Manager: Approve | Expense Claims > Pending Approval | "Multi-level approval workflow" |
| 6.3 | As Accounts: Process Payment | Expense Claim > Make Payment | "Integrated with ERPNext accounting" |
| 6.4 | Show Employee Advance | Employee Advance | "Advances tracked, deducted from future claims" |

---

### 7. Attendance & Shift Management (2 minutes)

**Scenario:** Shift scheduling and attendance tracking

| Step | Action | Screen | Talking Points |
|------|--------|--------|----------------|
| 7.1 | Show Shift Types | Shift & Attendance > Shift Type | "Define timings, grace periods, auto-attendance rules" |
| 7.2 | Show Shift Assignments | Shift Assignment | "Assign shifts to employees with locations" |
| 7.3 | Open Roster | HR > Roster (month view) | "Visual monthly scheduler - drag & drop shifts" |
| 7.4 | Show Monthly Attendance | Reports > Monthly Attendance Sheet | "Complete attendance register" |
| 7.5 | Show Who Is In | Employee Checkin real-time | "Live view of who's checked in" |

**Roster Demo:** "Drag shifts between days, copy week patterns, publish to employees."

---

### 8. Mobile Responsiveness (1 minute)

**Scenario:** Mobile access demonstration

| Step | Action | Screen | Talking Points |
|------|--------|--------|----------------|
| 8.1 | Open Chrome DevTools (F12) | Toggle device toolbar | "Responsive design - works on all screen sizes" |
| 8.2 | Select iPhone/Android | Device selector | "Touch-optimized Ionic components" |
| 8.3 | Navigate Employee Portal | Mobile view | "Check-in, leave, payslips all accessible" |
| 8.4 | Mention PWA | Application tab | "Installable as Progressive Web App" |

---

### 9. Reporting & Analytics (2 minutes)

**Scenario:** Business insights

| Step | Action | Screen | Talking Points |
|------|--------|--------|----------------|
| 9.1 | Employee Analytics | Reports > Employee Analytics | "Headcount, turnover, tenure, department distribution" |
| 9.2 | Attendance Analytics | Reports > Shift Attendance | "Punctuality, overtime, shift adherence" |
| 9.3 | Leave Analytics | Reports > Leave Balance Summary | "Leave utilization trends" |
| 9.4 | Payroll Analytics | Reports > Employee CTC Break-up | "Cost-to-company analysis" |
| 9.5 | Recruitment Analytics | Reports > Recruitment Analytics | "Time-to-fill, source effectiveness" |

---

### Closing (1 minute)

**Summary Points:**
1. **Complete HRMS** - All modules integrated, no data silos
2. **Employee-Centric** - Self-service portal reduces HR admin burden
3. **Verified Attendance** - GPS + Photo capture with accuracy tracking
4. **Statutory Compliant** - Indian payroll built-in (PF, ESI, PT, TDS, Gratuity)
5. **Open Source** - No license fees, full code access, community support
6. **Extensible** - Frappe Framework allows custom apps and integrations
7. **Modern Stack** - Vue/React frontend, Python backend, REST/GraphQL APIs

**Call to Action:**
- "We can set up a pilot with your data in 2 weeks"
- "Frappe Cloud offers managed hosting starting at $X/month"
- "Source code available at github.com/frappe/hrms"

---

## Demo Troubleshooting

### If Check In Fails:
- "GPS accuracy requirement not met - move to open area or increase max_accuracy_m"
- "Camera permission denied - enable in browser settings"
- "HTTPS required for camera/geolocation on production (localhost works)"

### If Payroll Shows Errors:
- "Salary Structure not assigned - check Assignment effective date"
- "Missing payroll accounts - configure in Company > Default Accounts"

### If Mobile View Broken:
- "Clear browser cache, hard refresh (Ctrl+Shift+R)"
- "Check Vite dev server running (bench start)"

---

## Demo Data Reference

### Zautomation Company Structure
```
Management (3)
  ├── Ananya Rao - Managing Director
  ├── Vikram Mehta - Operations Manager
  └── Rahul Nair - IT Support Engineer

HR & Administration (2)
  ├── Kavya Nair - HR Manager
  └── Rohan Kulkarni - HR Operations Specialist

Accounts & Finance (2)
  ├── Meera Iyer - Accounts Manager
  └── Arjun Shah - Payroll Officer

PLC, HMI & SCADA Engineering (7)
  ├── Neel Desai - Lead PLC Programmer (Dept Manager)
  ├── Tanvi Rao - PLC Programmer
  ├── Kabir Mehta - Automation Engineer
  ├── Aditi Shah - HMI Engineer
  ├── Ishaan Patel - SCADA Engineer
  ├── Mira Joshi - Automation Engineer
  └── [more...]

Instrumentation & Calibration (4)
  ├── Dev Kulkarni - Lead Instrumentation Engineer (Dept Manager)
  ├── Sana Iyer - Calibration Technician
  ├── Aarav Nair - Calibration Technician
  └── Priya Rao - Instrumentation Engineer

Field Service & Commissioning (5)
  ├── Ritesh Shah - Commissioning Manager (Dept Manager)
  ├── Pooja Mehta - Commissioning Engineer
  ├── Nikhil Joshi - Field Service Engineer
  ├── Rhea Kulkarni - Commissioning Engineer
  └── Om Desai - Field Service Technician

Electrical & Panel Engineering (3)
  ├── Karan Patel - Lead Electrical Engineer (Dept Manager)
  ├── Isha Shah - Senior Panel Engineer
  └── Manav Iyer - Panel Design Engineer

Sales & Business Development (3)
  ├── Aditya Rao - Sales Manager (Dept Manager)
  ├── Diya Desai - Technical Sales Engineer
  └── Yash Mehta - Technical Sales Engineer

Purchase & Inventory (2)
  ├── Zeals Patel - Purchase Manager (Dept Manager)
  └── Nisha Kapoor - Purchase & Inventory Coordinator
```

### Shifts Configured
| Shift | Timing | Type | Location |
|-------|--------|------|----------|
| General Office A | 9:00-18:00 | Office | Main Office (geofenced) |
| General Office B | 9:30-18:30 | Office | Main Office (geofenced) |
| Engineering & Field Service | 8:00-17:00 | Field | Site locations (geofenced) |

### Leave Types
- Casual Leave (8 days/year)
- Sick Leave (8 days/year)
- Earned Leave (12 days/year, accrual)
- Compensatory Leave (3 days, on approval)
- Leave Without Pay (unlimited, no pay)

---

## Post-Demo Follow-Up

### Immediate (Same Day)
- [ ] Send demo recording/link to attendees
- [ ] Share demo_credentials.json (securely) for self-exploration
- [ ] Document questions/requirements raised

### Within 1 Week
- [ ] Technical deep-dive session (if requested)
- [ ] Pilot scope definition
- [ ] Pricing proposal (Frappe Cloud vs self-hosted)

### Ongoing
- [ ] GitHub repo access for code review
- [ ] Community forum introduction
- [ ] Implementation timeline planning

---

## Appendix: Key Differentiators to Highlight

| Feature | Frappe HRMS | Typical Competitors |
|---------|-------------|---------------------|
| License | Open Source (GPLv3) | Proprietary, per-user fees |
| Attendance Verification | GPS + Photo + Server Timestamp | GPS only, or manual |
| Facial Recognition | Explicitly NOT claimed | Often marketed (unreliable) |
| Indian Payroll | Built-in statutory components | Add-on module, extra cost |
| Mobile App | PWA (installable, no app store) | Native apps (separate builds) |
| Customization | Full framework access | Limited configuration |
| Data Ownership | Your database, your server | Vendor cloud, export fees |
| Integration | REST/GraphQL, ERPNext accounting | Limited APIs |
| Community | 500+ contributors, active forum | Vendor support only |

---

*End of Demonstration Script*

**Note:** This script assumes a functional HRMS instance. If Docker is blocked, use local bench setup per OPERATING_GUIDE.md.