# Fixed and Unresolved Issues - Frappe HRMS

**Date:** 2026-12-16  
**Repository:** D:\PROJECTS\HRMS\hrms  
**Assessment Method:** Code review, static analysis, documentation review

---

## Fixed Issues (Code Review Verification)

These issues were identified in the codebase and have been addressed in the current implementation.

### ✅ Smart Attendance - GPS Validation
**File:** `smart_attendance/smart_attendance/validation.py`
- **Issue:** GPS accuracy validation missing
- **Fix:** Server-side validation of `custom_gps_accuracy_m` against configurable `smart_attendance_max_accuracy_m` (default 100m)
- **Status:** Implemented in `validate_employee_checkin()`

### ✅ Smart Attendance - Duplicate Prevention
**File:** `smart_attendance/smart_attendance/api.py`
- **Issue:** Replay attacks possible
- **Fix:** UUID v4 `client_request_id` required, checked for uniqueness before insert
- **Status:** Implemented in `record_punch()`

### ✅ Smart Attendance - Photo Handling
**File:** `smart_attendance/smart_attendance/api.py`
- **Issue:** Photo metadata privacy, size limits, format validation
- **Fix:** 
  - EXIF stripped via `ImageOps.exif_transpose().convert("RGB")`
  - Re-encoded as JPEG quality 85
  - Max 2.5MB decoded, 4MB base64 input
  - Only JPEG/PNG accepted
  - Stored as private File records
- **Status:** Implemented in `_decode_photo()`

### ✅ Smart Attendance - Timestamp Validation
**File:** `smart_attendance/smart_attendance/api.py`
- **Issue:** Client timestamp manipulation
- **Fix:** Server timestamp (`now_datetime()`) used for record; client `gps_captured_at` validated within 60 seconds
- **Status:** Implemented in `record_punch()`

### ✅ Smart Attendance - Honest Facial Recognition Claims
**File:** `smart_attendance/smart_attendance/api.py`, `README.md`
- **Issue:** False facial recognition marketing
- **Fix:** Explicitly set `custom_face_verification_status: "Disabled"` and `custom_liveness_status: "Disabled"` on all check-ins; API returns `face_verification_enabled: false`, `liveness_enabled: false`
- **Status:** Implemented - no false claims

### ✅ Smart Attendance - Geofence Integration
**File:** `hrms/hr/doctype/employee_checkin/employee_checkin.py`
- **Issue:** Geofence validation only in Smart Attendance
- **Fix:** Native HRMS `validate_distance_from_shift_location()` uses `Shift Location` doctype with `checkin_radius`
- **Status:** Native HRMS feature, enhanced by Smart Attendance

### ✅ Employee Form Layout
**File:** `hrms/setup.py`
- **Issue:** ERPNext Employee form tabs not grouped logically
- **Fix:** Tabs reorganized into Personal, Employment, Payroll sections with custom Property Setters
- **Status:** Implemented in `set_employee_form_layout()`

### ✅ Employee Naming Series
**File:** `hrms/overrides/employee_master.py`
- **Issue:** Hardcoded employee naming
- **Fix:** Configurable via HR Settings: Naming Series, Employee Number, or Full Name
- **Status:** Implemented in `EmployeeMaster.autoname()`

### ✅ HR-Managed Field Protection
**File:** `hrms/overrides/employee_master.py`
- **Issue:** Employees could modify own critical fields
- **Fix:** `validate_hr_managed_fields()` prevents self-service users from changing `user_id`, `company`, `leave_approver`, `expense_approver`, `shift_request_approver`, `create_user_permission`
- **Status:** Implemented

### ✅ India Payroll Custom Fields
**File:** `hrms/regional/india/setup.py`
- **Issue:** Missing Indian statutory fields
- **Fix:** Added PAN, IFSC, MICR, PF Account to Employee; HRA components to Company; HRA exemption fields to Tax Declaration/Proof
- **Status:** Implemented in `get_custom_fields()`

### ✅ Gratuity Rule for India
**File:** `hrms/regional/india/setup.py`
- **Issue:** No default gratuity configuration
- **Fix:** `create_gratuity_rule_for_india()` creates "Indian Standard Gratuity Rule" with 15/26 factor
- **Status:** Implemented

### ✅ Onboarding/Preboarding Flow
**Files:** `hrms/controllers/employee_boarding_controller.py`, `studio/preboarding/`
- **Issue:** Disconnected onboarding tasks
- **Fix:** Project/Task-based onboarding with template system, preboarding candidate portal
- **Status:** Implemented

### ✅ Roster Month View
**Files:** `roster/src/views/MonthView.vue`, `roster/src/components/MonthViewTable.vue`
- **Issue:** No visual shift scheduler
- **Fix:** Drag-and-drop monthly roster with shift assignment dialog
- **Status:** Implemented

### ✅ Employee Profile Island
**Files:** `islands/src/employee_profile/employee_profile.vue`
- **Issue:** Legacy Employee form only
- **Fix:** Modern tabbed profile with sections: Personal, Employment, Payroll, Documents, Assets, Bank
- **Status:** Implemented

---

## Unresolved Issues (Require Runtime Verification or External Dependencies)

### 🔴 CRITICAL - Blocking Production/Verification

#### 1. Docker Desktop WSL Blocker
**Impact:** Cannot start HRMS locally for any verification
**Details:** 
```
Error: Docker Desktop is unable to start - WSL update required
```
**Root Cause:** Docker Desktop on Windows requires WSL kernel update that Windows Update hasn't applied despite `wsl --update` reporting "already installed"
**Workarounds Attempted:**
- `wsl --shutdown` + restart Docker Desktop
- Manual WSL update check
- Docker Desktop reinstall
**Resolution Required:** 
- Wait for Windows Update to deliver WSL kernel update
- OR set up local bench environment (see OPERATING_GUIDE.md)
- OR use Frappe Cloud for verification

#### 2. No End-to-End Workflow Testing
**Impact:** Zero confidence in integrated workflows
**Details:** All critical paths untested:
- Admin login → Company setup → Employee creation
- Employee portal login → Check-in (GPS+Camera) → Attendance auto-creation
- Leave application → Approval → Balance deduction
- Payroll entry → Processing → Salary slip generation → Tax computation
- Expense claim → Approval → Payment → Accounting entry
**Required:** Functional HRMS instance + manual test execution per CLIENT_DEMONSTRATION_SCRIPT.md

#### 3. India Payroll Statutory Validation
**Impact:** Legal compliance risk for Indian deployments
**Details from DEPLOYMENT.md:** "India Payroll is installed, but its source, v16 compatibility and statutory configuration are not validated"
**Specific Gaps:**
- PF/ESI contribution rates current for FY 2026-27?
- TDS calculation per latest Finance Act?
- Professional Tax slabs per state?
- Gratuity calculation per Payment of Gratuity Act?
- Form 16 generation?
- PF/ESI return formats?
**Required:** Qualified statutory specialist review

#### 4. Production Infrastructure Missing
**Impact:** Not deployable to production
**Missing:**
- [ ] Immutable container image (not `frappe/bench:latest`)
- [ ] HTTPS/TLS termination
- [ ] Secrets management (HashiCorp Vault, AWS Secrets Manager, etc.)
- [ ] Managed database (RDS, CloudSQL) with automated backups
- [ ] S3-compatible file storage for private files
- [ ] Log aggregation (ELK, Loki)
- [ ] Monitoring/alerting (Prometheus/Grafana)
- [ ] CI/CD pipeline
- [ ] Disaster recovery tested

---

### 🟠 HIGH - Significant Gaps

#### 5. Smart Attendance Limitations
| Limitation | Risk | Mitigation |
|------------|------|------------|
| GPS spoofable (client-reported) | Buddy punching possible | Geofence radius + photo capture |
| No device attestation | Rooted/jailbroken devices can fake | Document as limitation |
| No offline sync | Field workers without connectivity | Queue locally, sync when online |
| No facial verification | Cannot verify identity | Explicitly disabled - honest |
| Photo not biometric | Can photograph another person | Document as limitation |

#### 6. Role/Company Isolation Not Tested
**Impact:** Multi-tenant or multi-company deployments unsafe
**Details:** User Permissions, Role Permissions, Company-level data isolation not verified
**Test Cases Needed:**
- HR Manager in Company A cannot see Company B employees
- Employee Self Service only sees own data
- Department Manager only sees department
- Cross-company payroll isolation

#### 7. Browser/Device Authorization Not Tested
**Impact:** Security compliance gap
**Missing Tests:**
- Session timeout and renewal
- Concurrent session limits
- Device fingerprinting
- OTP/MFA flows
- Password policy enforcement
- Account lockout on failed attempts

#### 8. Payroll/Statutory Workflow Acceptance
**Impact:** Financial accuracy risk
**Missing Tests:**
- Salary structure component calculations
- Tax regime switching (old vs new)
- HRA exemption edge cases (metro vs non-metro)
- Arrears processing
- Full and final settlement
- Loan repayment from salary
- Bonus/ex-gratia processing

---

### 🟡 MEDIUM - Important but Non-Blocking

#### 9. India Payroll Source/Provenance
**Details from DEPLOYMENT.md:** "India Payroll source/provenance and qualified statutory validation" required
**Questions:**
- Is `hrms/regional/india/` forked from ERPNext v16 or v17?
- Are there uncommitted local modifications?
- Upstream sync strategy?

#### 10. Smart Attendance Demo Data Helper
**File:** `smart_attendance/smart_attendance/demo_data.py`
**Issue:** Requires manual site_config.json configuration before use
**Improvement:** Add UI for demo location setup

#### 11. Mobile App Build Process
**Details:** PWA works in browser, but native mobile app build (Capacitor/Ionic) not documented
**Needed:** Build scripts for iOS/Android app store deployment

#### 12. Webhooks/Integrations
**Missing:** 
- Outgoing webhooks for HR events
- Third-party integrations (Slack, Teams, WhatsApp)
- Biometric device integration (ZKTeco, etc.)
- Payroll bank file formats (NACH, etc.)

#### 13. Data Migration Tools
**Missing:**
- Employee import from CSV/Excel (beyond ZAUTOMATION_EMPLOYEES.csv)
- Leave balance migration
- Historical attendance import
- Payroll YTD migration

---

### 🟢 LOW - Nice to Have

#### 14. Facial Recognition (Future)
**Current Status:** Explicitly disabled
**Requirements for Implementation:**
- Commercial face recognition license (AWS Rekognition, Azure Face API, or on-prem)
- Privacy impact assessment
- Consent management flow
- Accuracy benchmarks (FAR/FRR)
- Liveness detection (active/passive)
- Data retention policy
- GDPR/PDPB compliance

#### 15. Advanced Analytics
**Missing:**
- Predictive attrition modeling
- Workforce planning
- Skills gap analysis
- Compensation benchmarking
- Diversity/inclusion dashboards

#### 16. Employee Engagement
**Missing:**
- Pulse surveys
- eNPS tracking
- Recognition/rewards
- Learning management (beyond training events)

---

## Issue Tracking Recommendations

### Immediate (This Week)
1. [ ] Resolve Docker WSL blocker OR set up local bench
2. [ ] Run full demo script manually
3. [ ] Document all failures in this file

### Short Term (2 Weeks)
1. [ ] India Payroll statutory review with specialist
2. [ ] Role isolation test matrix execution
3. [ ] Security penetration test (auth, sessions, file access)
4. [ ] Payroll calculation accuracy test with known datasets

### Medium Term (1 Month)
1. [ ] Production infrastructure design
2. [ ] CI/CD pipeline setup
3. [ ] Automated backup/restore testing
4. [ ] Load testing (concurrent users, payroll batch size)

### Long Term (Quarter)
1. [ ] Facial recognition evaluation (if required)
2. [ ] Offline sync implementation
3. [ ] Native mobile app builds
4. [ ] Advanced analytics module

---

## Verification Evidence Required

Before any production deployment, the following MUST be documented with evidence:

| Verification | Evidence Required | Status |
|--------------|-------------------|--------|
| Admin login works | Screenshot + timestamp | ❌ |
| Company creation works | Screenshot + DB record | ❌ |
| Employee CRUD works | Screenshot + API response | ❌ |
| GPS check-in captures location | Screenshot + DB record with coords | ❌ |
| Camera check-in captures photo | Screenshot + private file URL | ❌ |
| Leave apply → approve → balance | Screenshots (3 steps) | ❌ |
| Payroll process → slip generate | Screenshots + PDF slip | ❌ |
| Tax computation correct | Slip vs manual calc | ❌ |
| Expense claim → approve → pay | Screenshots + GL entry | ❌ |
| Mobile responsive | Device toolbar screenshots | ❌ |
| Role isolation | Multi-user test matrix | ❌ |
| Backup/restore works | Restore test log | ❌ |

---

**Status Legend:**
- ✅ Fixed in code (verified by review)
- 🔴 Critical - blocks production
- 🟠 High - significant risk
- 🟡 Medium - important gap
- 🟢 Low - enhancement
- ❌ Not verified (requires runtime)

---

*This document should be updated after runtime verification. All 🔴 and 🟠 items must be resolved before production deployment.*