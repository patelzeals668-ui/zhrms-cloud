# HRMS/Frappe HR Project Assessment Report

**Assessment Date:** 2026-12-16  
**Assessor:** Nova (Principal ERP, HRMS and Full-Stack Software Engineer)  
**Workspace:** D:\PROJECTS\HRMS\hrms  
**Isolation Mode:** Shared  

---

## 1. Repository Structure Overview

### Root Directory Structure
```
D:\PROJECTS\HRMS\hrms\
├── .github/                    # GitHub workflows and assets
├── .playwright-mcp/            # Playwright MCP testing
├── .superpowers/               # Superpowers automation framework
├── docker/                     # Docker Compose and initialization
├── docs/                       # Project documentation (01-business, 02-architecture, 05-testing)
├── frappe-ui/                  # Frappe UI Vue component library
├── frontend/                   # Frontend PWA application
├── hrms/                       # Main HRMS Frappe app (largest module)
├── islands/                    # Frappe Islands (Vue-based embedded apps)
├── roster/                     # Roster/scheduling Vue app
├── semgrep/                    # Semgrep security rules
├── smart_attendance/           # Custom Smart Attendance app
├── studio/                     # Studio preboarding module
├── backups/                    # Docker backup archives (in docker/)
├── tests/                      # Docker test suite (in docker/)
├── README.md                   # Project overview
├── DEPLOYMENT.md               # Deployment baseline (2026-12-12)
├── CLIENT_DEMO.md              # Client demo guide (2026-12-12)
├── PRODUCT_FEATURES.md         # Product features baseline (2026-12-12)
├── BUILD_PROGRESS.md           # Build progress baseline (2026-12-12)
├── TEST_REPORT.md              # Test report (2026-12-12)
├── ZAUTOMATION_DEMO_SEED.py    # Demo data seeding script
├── ZAUTOMATION_EMPLOYEES.csv   # Demo employee data export (in docker/)
├── docker-compose.yml          # Docker Compose configuration
├── docker-compose.yml.bak      # Backup compose file
├── installation.log            # Docker installation log
├── package.json                # Root package.json
├── pyproject.toml              # Python project configuration
├── yarn.lock                   # Yarn lockfile
└── license.txt                 # License
```

### HRMS Module Structure (hrms/)
The main HRMS application contains 23 sub-modules:
- **api/** - API endpoints
- **config/** - Configuration
- **controllers/** - Controllers
- **desktop_icon/** - Desktop icons
- **dock/** - Dock configurations
- **expenses/** - Expense management
- **hr/** - Core HR (Employee, Department, Designation, etc.)
- **hr_setup/** - HR Setup and onboarding
- **leaves/** - Leave management
- **locale/** - Localization files (30+ languages)
- **mixins/** - Python mixins
- **overrides/** - ERPNext/Frappe overrides
- **patches/** - Database patches (v14.0, v15.0, post_install)
- **payroll/** - Payroll processing
- **performance/** - Performance management
- **public/** - Public assets (JS, CSS, images)
- **recruitment/** - Recruitment module
- **regional/** - Regional compliance (India, UAE)
- **shift_and_attendance/** - Shift and attendance
- **tax_and_benefits/** - Tax and benefits
- **templates/** - Email/document templates
- **tenure/** - Employee tenure/onboarding/separation
- **tests/** - Test suite
- **utils/** - Utility functions
- **workspace_sidebar/** - Workspace sidebar configurations
- **www/** - Web pages

### Supporting Applications
- **smart_attendance/** - Custom app extending Employee Checkin with GPS/photo capture
- **frontend/** - PWA frontend (Vite + Vue)
- **islands/** - Frappe Islands (employee profile, organizational chart)
- **roster/** - Shift roster/scheduling app
- **studio/** - Studio preboarding
- **frappe-ui/** - Vue component library

---

## 2. Git Status Analysis

### Current Branch
- **Active Branch:** `main`
- **Upstream:** `origin/main` (tracking `origin/develop`)
- **Status:** Up to date with origin/main

### Remote Configuration
- **Origin:** `https://github.com/patelzeals668-ui/ZHRMS.git` (fetch/push)

### Uncommitted Changes (300+ modified files)
Major modified areas:
- **docker/** - docker-compose.yml, init.sh
- **frontend/** - index.html, Vue components, theme, vite config
- **hrms/** - Extensive modifications across all modules (hr, leaves, payroll, recruitment, etc.)
- **islands/** - Employee profile and organizational chart components
- **roster/** - Full roster Vue application
- **smart_attendance/** - Custom attendance app
- **studio/** - Preboarding module
- **Locale files** - All 30+ .po translation files modified
- **Documentation** - Multiple .md files

### Untracked Files (Key)
- BUILD_PROGRESS.md, CLIENT_DEMO.md, DEPLOYMENT.md, PRODUCT_FEATURES.md, TEST_REPORT.md
- ZAUTOMATION_DEMO_SEED.py (demo seeding script)
- docker/ZAUTOMATION_EMPLOYEES.csv (demo employee data)
- docker/tests/ (test suite)
- docs/ (documentation directories)
- frontend/public/*.svg (new icons)
- smart_attendance/ (entire custom app)

### Recent Commits (Last 20)
All merge commits from upstream frappe/hrms repository, latest being `c1504e8ca` (Merge PR #5798 - earned leave rounding fix)

---

## 3. Documentation Baseline Analysis (2026-12-12)

### DEPLOYMENT.md
- **Site:** `hrms.localhost` on Frappe/HRMS v17 development
- **State:** 2 users, 0 companies, 0 employees (blank baseline)
- **Container:** `docker-frappe-1` using `frappe/bench:latest`, ports 8000/9000
- **Policy:** Retain random Administrator password, no demo data import

### CLIENT_DEMO.md
- **Current State:** Empty site, only Frappe system users
- **Credentials:** Protected random Administrator password (not documented)
- **Historical Demo:** 2026-12-11 demo data deleted, must not be represented as current
- **Boundaries:** Site only for route reachability, source inspection, security design, restore planning

### PRODUCT_FEATURES.md
- **Status:** Empty development baseline, NOT production-ready
- **Native Apps:** Frappe, ERPNext, HRMS, India Payroll 16.0.1, Smart Attendance 0.1.0
- **Smart Attendance:** GPS/photo capture, server timestamps, private files
- **Face/Liveness:** Explicitly DISABLED and unimplemented
- **Offline Sync:** NOT implemented
- **India Payroll:** Installed but source/compatibility/statutory validation NOT validated

### BUILD_PROGRESS.md
- **Routes:** Both `127.0.0.1:8000/login` and `hrms.localhost:8000/login` return HTTP 200
- **Container:** `docker-frappe-1` running on port 8000
- **Runtime Apps:** Frappe 17 develop, ERPNext 17 develop, HRMS 17.0.0-dev, India Payroll 16.0.1, Smart Attendance 0.1.0
- **Git:** Commit `c1504e8ca366dadc5340ce3dc4224d6118e69e38` on `develop`, substantially dirty checkout (741 status entries)
- **Archive Integrity:** All backup artifacts passed integrity checks
- **Restore:** Protected 2026-12-12 backup passed isolated restore test
- **Startup Safety:** TDD red-then-green tests passed

### TEST_REPORT.md
- **Current Test Status:**
  - Login routes: PASS (HTTP 200)
  - Database counts: PASS (2 users, 0 companies, 0 employees)
  - Port owner: PASS (docker-frappe-1)
  - Container provenance: PASS
  - App versions: PASS
  - Archive integrity: PASS
  - Isolated restore: BLOCKED (not performed on current archive)
  - Browser/device/authorization: NOT TESTED
  - Full 31-requirement suite: NOT TESTED/BLOCKED

---

## 4. Docker Configuration Analysis

### docker-compose.yml
```yaml
version: "3.8"
services:
  mariadb:
    image: mariadb:11.8
    # Character set: utf8mb4, collation: utf8mb4_unicode_ci
    # Root password: 123
    volumes: mariadb-data:/var/lib/mysql
  
  redis:
    image: redis:alpine
  
  frappe:
    image: frappe/bench:latest
    command: bash /workspace/init.sh
    working_dir: /home/frappe
    volumes: .:/workspace
    ports: 8000:8000, 9000:9000

volumes:
  mariadb-data:
  mariadb-data-v11:
```

### init.sh (Current - Minimal)
```bash
#!/bin/bash
FRAPPE_BENCH_DIR="${FRAPPE_BENCH_DIR:-/home/frappe/frappe-bench}"

if [ -d "$FRAPPE_BENCH_DIR/apps/frappe" ]; then
    cd "$FRAPPE_BENCH_DIR"
    exec bench start
fi

echo "Error: Frappe app not found in bench directory: $FRAPPE_BENCH_DIR" >&2
exit 1
```

**Note:** The init.sh is minimal - it only runs `bench start` if bench exists. The full bootstrap (bench init, get-app erpnext, get-app hrms, new-site, install-app) was run historically during the initial container creation (see installation.log).

### Installation Log Analysis
The installation.log shows a complete historical bootstrap:
1. Bench initialization with frappe/bench:latest
2. Frappe framework cloned and installed
3. ERPNext cloned and installed
4. HRMS cloned and installed
5. India Payroll installed
6. Smart Attendance installed
7. Site `hrms.localhost` created
8. Apps installed on site
9. Build completed with studio, islands
10. `bench start` launched services (web, socketio, schedule, worker)

**Error in Log:** `Table '_48deb31af85bb4eb.tabDefaultValue' doesn't exist` - occurs during cache clearing but site starts successfully afterward.

---

## 5. Docker WSL Blocker - CRITICAL

### Current Status: **BLOCKED**
```
Error response from daemon: Docker Desktop is unable to start
running engine: engine linux/wsl failed to run: checking preconditions: WSL update required
```

### Environment Details
- **WSL Version:** 3.0.5.0
- **Kernel:** 6.18.58.1-1
- **Docker Desktop:** 28.3.2 (client only, daemon not running)
- **Windows:** 10.0.26300.10075

### Attempted Remediation
- `wsl --update` → "Most recent version already installed"
- `wsl --shutdown` → Completed but Docker still fails

### Impact
- **Cannot start Docker containers** (frappe, mariadb, redis)
- **Cannot access hrms.localhost:8000** for testing
- **Cannot run bench commands** inside container
- **Cannot execute demo seeding script** (ZAUTOMATION_DEMO_SEED.py)
- **Cannot perform any workflow testing** (admin, employee portal, attendance, leave, payroll, etc.)

### Required Resolution
1. Restart Windows to complete WSL/Docker Desktop integration
2. Or: Use alternative local development (bare-metal bench on Windows via WSL Ubuntu)
3. Or: Provision cloud-based development environment

---

## 6. Smart Attendance App Analysis

### Capabilities (Per README)
✅ **Implemented:**
- Server timestamp on punch
- Browser GPS coordinates + accuracy + capture time
- Native HRMS Shift Location radius validation
- Optional camera snapshot (JPEG/PNG, size/format validated)
- Image metadata stripped by re-encoding
- Private File attachments
- Authenticated history endpoint (employee-scoped)
- Employee check-in ownership enforcement
- Duplicate request ID rejection
- HR/System Manager manual workflows retained

❌ **Explicitly Disabled/Not Implemented:**
- Face matching: **Disabled**
- Liveness detection: **Disabled**
- Offline punch capture/sync: **Not implemented**
- Continuous GPS tracking: **Not implemented** (and explicitly not authorized)

### Configuration (Site Config)
- `smart_attendance_capture_photo` (1/0)
- `smart_attendance_require_photo` (1/0)
- `smart_attendance_max_accuracy_m` (default 100m)
- `smart_attendance_demo_location_name` (for demo data)

### Limitations (Documented)
- Browser GPS accuracy is client-reported and spoofable
- Geofence validates submitted coordinates, not physical device integrity
- Request IDs prevent exact replay, not full device attestation
- GPS/photo NOT biometric identity verification
- Facial recognition requires licensed model, privacy policy, consent flow, accuracy evaluation, security tests

---

## 7. Demo Data Seeding Script (ZAUTOMATION_DEMO_SEED.py)

### Comprehensive Seed Script Features
- **Company:** "Zautomation"
- **30 Employees** across 7 departments:
  1. Purchase & Inventory (1)
  2. Management (2 - MD, Operations Manager)
  3. HR & Administration (2 - HR Manager, HR Ops)
  4. Accounts & Finance (2 - Accounts Manager, Payroll Officer)
  5. PLC, HMI & SCADA Engineering (6)
  6. Instrumentation & Calibration (4)
  7. Field Service & Commissioning (5)
  8. Electrical & Panel Engineering (5)
  9. Software & Firmware Engineering (5)
  10. Quality & Compliance (2)

- **Role Assignments:** Administrator, HR Manager, Leave Approver, Expense Approver, Accounts Manager/User, Payroll Manager, Purchase Manager, etc.
- **Shifts:** General Office A, General Office B, Engineering & Field Service
- **Demo Data Generated:**
  - Holiday Lists (2)
  - Leave Types (6: Earned, Sick, Casual, Compensatory, Maternity, Paternity)
  - Leave Policies & Allocations
  - Shift Types (3) & Assignments
  - ~40 days Attendance (Employee Checkins with GPS/photos)
  - Leave Applications (15: Approved/Open/Rejected/Cancelled)
  - Expense Claims (20: Draft/Submitted/Approved/Rejected/Paid)
  - Employee Advances (5)
  - Salary Structure & Assignments
  - Payroll Entries (2 months: Oct, Nov 2026)
  - Salary Slips (submitted)
  - Employee Benefit Claims (5)
  - Tax Exemption Declarations (8)
  - Loans (3) & Repayments
  - Projects (8) & Timesheets (15)
  - Job Openings (3) & Applicants (12)
  - Appointments Letters (3)
  - Employee Onboarding (3)
  - Training Events (3)
  - Appraisals (2)
  - Grievances (2)

- **Output Artifacts:**
  - CSV export: `docker/ZAUTOMATION_EMPLOYEES.csv`
  - Private credential handoff: `ZAUTOMATION_DEMO_CREDENTIALS.md` (chmod 600)
  - JSON summary: `zautomation_demo_seed_summary.json`

### Demo Accounts (Per Script)
1. **Administrator** - `admin` (intentionally weak, dev only)
2. **HR Manager** - Kavya Nair (employee04@zautomation.example.com)
3. **Department Managers** - 7 managers with Leave/Expense Approver roles
4. **Accounts/Payroll** - Meera Iyer (Accounts Manager), Arjun Shah (Payroll Officer)
5. **All 30 Employees** - Individual credentials generated

---

## 8. Requirements Traceability Matrix (31 Requirements)

### Status Summary (from REQUIREMENT_TRACEABILITY_MATRIX.md)
| Status | Count |
|--------|-------|
| NOT TESTED | 24 |
| FAIL | 2 (REQ-002: Breaks, REQ-006: Offline sync) |
| BLOCKED | 5 (REQ-016: Overtime, REQ-021: India Payroll, REQ-022: Backup/Recovery, REQ-024: Payslips, REQ-025: Payroll Sync) |
| PASS | 0 |

### Blocked Requirements (Critical Path)
- **REQ-016** Overtime calculation - India Payroll blocker
- **REQ-021** India compliance reporting - Specialist validation required
- **REQ-022** Backup/recovery - Restore not performed on current archive
- **REQ-024** Payslip generation - No salary structure/payslip test
- **REQ-025** Payroll synchronization - 0 employees, unresolved payroll source

### Not Tested (Require Live Environment)
- Attendance workflows (REQ-001, 003, 004, 005, 007, 008, 009, 010, 017, 019)
- Leave workflows (REQ-011, 012, 013, 014)
- Approval workflows (REQ-015)
- Timesheets (REQ-018)
- Audit trail (REQ-020)
- Permissions/isolation (REQ-026)
- Cashbook (REQ-027)
- Documents (REQ-028)
- Events (REQ-029)
- Notifications (REQ-030)
- Expenses (REQ-031)

---

## 9. Current Site State (Per Documentation)

### Live Site: `hrms.localhost`
- **Users:** 2 (Administrator + Guest)
- **Companies:** 0
- **Employees:** 0
- **Status:** Blank development baseline
- **Access:** HTTP 200 on both `127.0.0.1:8000/login` and `hrms.localhost:8000/login`

### Container: `docker-frappe-1`
- **Image:** `frappe/bench:latest`
- **Ports:** 8000 (HTTP), 9000 (Socket.IO)
- **Volume Mount:** `D:\PROJECTS\HRMS\hrms\docker` → `/workspace`
- **Status:** Running (per BUILD_PROGRESS.md Task 4 checks)

### Database: MariaDB 11.8
- **Volume:** `docker_mariadb-data` at `/var/lib/docker/volumes/docker_mariadb-data/_data`
- **Character Set:** utf8mb4

---

## 10. Delivery-Blocking Issues (Prioritized)

### Priority 0 - Infrastructure (Must Fix First)
1. **Docker Desktop WSL Engine Failure** - Cannot start any containers
   - Blocks ALL testing and demonstration
   - Requires Windows restart or alternative environment

2. **No Active Demo Data** - Site is blank (0 companies, 0 employees)
   - Seed script exists but cannot run without Docker
   - No workflows can be tested

### Priority 1 - India Payroll/Statutory (Blockers per Requirements)
3. **India Payroll Source/Provenance Unverified** - Blocks REQ-016, 021, 025
   - Version 16.0.1 installed but v16 compatibility unvalidated
   - No specialist/statutory validation

4. **Backup Restore Not Validated on Current Archive** - Blocks REQ-022
   - Only historical 2026-12-11 restore tested
   - Current 2026-12-12 archive restore not independently verified

### Priority 2 - Workflow Acceptance (All NOT TESTED)
5. **No Browser Sign-in Testing** - Employee portal, admin workflows
6. **No Device GPS/Camera Testing** - Smart Attendance PWA
7. **No Geofence Boundary Testing** - REQ-003
8. **No Authorization Matrix Testing** - REQ-026
9. **No Leave/Payroll/Expense Approval Testing** - REQ-011 through 031
10. **No Role/Company Isolation Testing** - REQ-026

### Priority 3 - Production Hardening
11. **No HTTPS/TLS Configuration**
12. **No Immutable Image Pins** (uses `latest` tags)
13. **No Secret Management** (passwords in plain text)
14. **No Automated Backup/Recovery**
15. **No Production WSGI Server** (uses development server)

---

## 11. Recommended Next Steps

### Immediate (Unblock Docker)
1. **Restart Windows** to complete WSL 2 / Docker Desktop integration
2. **Verify Docker daemon starts:** `docker version` and `docker run hello-world`
3. **Start stack:** `cd docker && docker-compose up -d`
4. **Verify site:** `curl http://hrms.localhost:8000/login` and `curl http://127.0.0.1:8000/login`

### Short-term (Seed & Test)
5. **Run seed script** in bench console:
   ```bash
   docker exec -it docker-frappe-1 bash
   cd /home/frappe/frappe-bench
   bench --site hrms.localhost console
   exec(open("/workspace/ZAUTOMATION_DEMO_SEED.py", encoding="utf-8").read())
   ```
6. **Verify demo data:** Check 30 employees, companies, attendance, leave, payroll
7. **Test admin workflows:** Login, company config, employee management
8. **Test employee portal:** Login as employee, attendance, leave, payslips
9. **Test Smart Attendance:** GPS/photo punch via PWA

### Medium-term (Validate Requirements)
10. **Run requirement acceptance tests** per traceability matrix
11. **Validate India Payroll** with specialist review
12. **Perform isolated restore test** on current backup
13. **Security/authorization testing** across roles
14. **Mobile/responsive testing** on real devices

### Long-term (Production Readiness)
15. **Pin all image versions** (Frappe, ERPNext, HRMS, MariaDB, Redis)
16. **Configure HTTPS** with valid certificates
17. **Implement secret management** (HashiCorp Vault, Docker secrets)
18. **Set up automated encrypted backups** with restore verification
19. **Production WSGI** (Gunicorn + Nginx)
20. **Monitoring/alerting** (Prometheus, Grafana)

---

## 12. Evidence Summary

| Artifact | Location | Status |
|----------|----------|--------|
| Git Status | `git status` | 300+ modified, 20+ untracked |
| Docker Compose | `docker/docker-compose.yml` | Valid, minimal init.sh |
| Installation Log | `docker/installation.log` | Complete historical bootstrap |
| Seed Script | `ZAUTOMATION_DEMO_SEED.py` | Comprehensive 30-employee seed |
| Demo Employees CSV | `docker/ZAUTOMATION_EMPLOYEES.csv` | 30 records exported |
| Requirements Matrix | `docs/01-business/REQUIREMENT_TRACEABILITY_MATRIX.md` | 31 reqs, 0 PASS |
| QA Test Report | `docs/05-testing/QA_TEST_REPORT.md` | Baseline only, most NOT TESTED |
| Smart Attendance | `smart_attendance/README.md` | GPS/Photo ✅, Face/Liveness ❌, Offline ❌ |
| Deployment Baseline | `DEPLOYMENT.md` | Blank site, protected credentials |
| Build Progress | `BUILD_PROGRESS.md` | Restore tested, dirty checkout |

---

## 13. Conclusion

**Current State:** Development-only blank baseline. **NOT production-ready.**

**Primary Blocker:** Docker Desktop WSL engine failure prevents any live testing.

**Path Forward:**
1. Resolve Docker/WSL issue (Windows restart likely sufficient)
2. Start containers and verify site accessibility
3. Execute comprehensive demo seed (ZAUTOMATION_DEMO_SEED.py)
4. Conduct systematic workflow testing across all 31 requirements
5. Address India Payroll validation with qualified specialist
6. Complete isolated restore verification on current archive
7. Document all test evidence in DELIVERY_READINESS.md

**Estimated Effort to Delivery Readiness:**
- Docker fix: ~30 minutes (restart + verification)
- Seeding + basic verification: ~2 hours
- Full requirement acceptance testing: ~2-3 days
- India Payroll specialist validation: External dependency
- Production hardening: ~1-2 weeks

---

**Assessment Complete.** Awaiting Docker resolution to proceed with live validation.