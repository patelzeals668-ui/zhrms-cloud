# zAutomation HRMS Product Design

**Status:** Approved by product owner on 2026-12-12  
**Date:** 2026-12-12

## Intent

Turn the existing Frappe HRMS work into a secure, reusable HRMS product for
zAutomation, with a separately isolated customer site and a 30-day trial.
Preserve the current v17 development environment and its custom attendance
work while preparing a reproducible, stable release path. The current site is
an empty baseline, not the previously deleted demo dataset.

## Goals

- Expose HRMS workflows to employees, managers, HR and payroll roles without
  granting customer users unrestricted ERP access.
- Preserve and validate the existing GPS and selfie attendance capture; do not
  claim facial identification, liveness detection, offline sync or other
  unverified behavior.
- Keep each customer on a separate Frappe site, database and file store.
- Trace all 31 customer requirements to native capability, customization,
  configuration, authorization, acceptance criteria and actual test evidence.
- Establish repeatable DEV, STAGING and PROD releases, deployment, backup,
  restore, rollback and customer exit procedures.
- Separate agreed HRMS scope from optional work, hosting and ongoing support.

## Non-goals and anti-goals

- Do not rebuild Frappe HRMS or replace Frappe authentication.
- Do not downgrade or repurpose the current v17 site in place.
- Do not enable unrestricted Sales, Purchase, Stock, Manufacturing, CRM or
  accounting access for customer users.
- Do not add continuous location tracking, face matching, liveness checks,
  external AI processing, native APK delivery or app-store distribution without
  separate approval.
- Do not import the deleted demo records or execute the existing demo seed.
  The current baseline remains empty apart from required Frappe system users.
- Do not set a known weak `Administrator` password. The current Docker port is
  published on all interfaces; retain a protected, unique credential.
- Do not claim legal compliance, backup recoverability, or a requirement as
  complete without qualified review or recorded verification evidence.

## Approaches considered

1. **Keep v17 development intact; build isolated stable staging and migrate
   only reviewed customizations. (Recommended and consistent with the
   requested constraints.)** This avoids an unsupported in-place downgrade,
   gives a controlled place to test a stable release, and keeps customer data
   separate from development.
2. **Convert the current v17 bench into staging or production. (Rejected.)**
   It uses a mutable `frappe/bench:latest` image, development startup,
   non-persistent app source and an unsafe bootstrap path; it is not a
   reproducible production release.
3. **Downgrade the current site to v16. (Rejected.)** The requested policy
   explicitly forbids an unsupported in-place downgrade, and the current
   database is not a recovery source for the deleted demo data.

Managed Frappe Cloud in Mumbai and a customer-owned Indian-region VM remain
deployment alternatives to compare; this design does not select or purchase
hosting.

## Current-state evidence and constraints

- The running site is `hrms.localhost` on Frappe/HRMS v17 development. The
  repository root is not mounted into the bench; Compose mounts the `docker`
  subdirectory at `/workspace`. Bench apps and site state live elsewhere in
  the container. The database volume is separate.
- The current stack uses MariaDB 11.8, a mutable bench image, and development
  startup. The container publishes ports 8000 and 9000 on `0.0.0.0`.
- The prior screenshot showed Frappe's “site does not exist” 404. Current
  browser and HTTP checks reach Frappe at both `127.0.0.1:8000` and
  `hrms.localhost:8000`. Two older containers also declare host port 8000 but
  are stopped; they were not started or stopped during this audit.
- The original database and local backup archives were deleted before this
  product-design work. No old database backup was found. New backups contain
  only the current blank site. Archive integrity was checked, but an isolated
  restore test has not yet been performed.
- The worktree contains extensive pre-existing edits, mostly line-ending
  churn, plus a small set of substantive changes and untracked files. Preserve
  them; do not reset, normalize or overwrite them.
- Existing custom attendance code captures GPS and a selfie and delegates
  geofence checks to native shift-location configuration. Face matching and
  liveness are disabled. The inspected code does not implement offline
  synchronization or break tracking.
- Existing PWA password routes include forgot/change-password flows, but the
  unauthenticated reset-token route is outside the PWA route guard.
- The available employee CSV contains personal contact data and non-HR ERP
  roles. The seed code writes over that CSV, creates broad records and enabled
  system users, persists database changes, and emits credential handoffs. It
  must not be used as-is.

## Release and dependency design

Keep the running v17 environment available and unchanged while a separate
staging environment is created. The official v16 release candidates verified
for this design are:

| App | Release | Commit |
|---|---|---|
| Frappe | `v16.65.0` | `314dec450f578db4f4cd1987b152563648b32010` |
| ERPNext | `v16.63.0` | `316a03a7b660b672b40f23c75c920128a924669e` |
| HRMS | `v16.60.3` | `5853ecbd9564134305cd8ea47323f2c273f4840a` |

Frappe v16 requires Python `>=3.14,<3.15`; ERPNext v16 requires Python
`>=3.14`. Pin application commits, Python, database and Redis versions, and
container image digests. Use the supported production deployment architecture,
not `bench start`.

**Release blocker:** the official `frappe/india_payroll` repository is archived,
has no tags/releases, and does not provide an official v16 support branch. The
installed local app's provenance and compatibility are unresolved. Do not
claim a supported payroll release or deploy payroll to production until a
maintained compatible source is identified, its license/provenance checked,
and staging tests pass. Do not silently replace it.

## Product and data design

### Confirmed baseline decisions

- Keep the site empty; do not prepare or insert synthetic demo records. The
  Frappe `Administrator` and required built-in `Guest` accounts remain.
- Keep the current unique random Administrator credential. Do not use the
  weak `admin` password; never carry a default credential into staging or
  production.

- Frappe remains the authentication and password-hashing authority. Provide
  employee activation, recovery and password changes within the HRMS
  experience where supported; audit and company-scope HR account operations.
- Define least-privilege Employee, Reporting Manager, HR Executive, HR Manager,
  Payroll Administrator, Company Owner and Technical Administrator access.
  Enforce it in server-side DocType permissions, APIs, search, reports, exports
  and file access, not only in menus.
- Keep Administrator as a protected technical account. Customer-facing HR
  users must not receive Administrator or unrestricted System Manager.
- Use a separate customer site, database and private/public file store for each
  customer. No customer data enters the zAutomation demonstration site.
- Preserve original attendance events and their identifiers; corrections must
  be separately attributable and auditable. Use Asia/Kolkata for display and
  test server-side validation, duplicate handling, shifts and concurrent
  submissions before claiming the attendance pipeline complete.
- Keep selfie files private and permission-checked. Collect location only at
  an attendance punch. Document purposes, access, retention, deletion and
  customer exit; obtain privacy/legal review for Indian obligations.
- Build exports and backups behind customer-admin authorization, audit bulk
  export, exclude credentials/hashes, and test restore before claiming
  recoverability.
- Customer policies, brand and templates must be configuration, not
  hard-coded customer identity.

## Delivery sequence and gates

1. **Baseline and audit:** finish source/config provenance, backup integrity,
   isolated restore test, runtime and port evidence; publish the as-is audit.
2. **Security foundation:** verify PWA authentication lifecycle, role matrix,
   server-side permissions, company isolation and protected account actions.
3. **Requirement gap closure:** test the 31 requirements and address only
   approved critical gaps, preserving native HRMS processing where available.
4. **Stable staging:** create isolated v16 staging with pinned dependencies;
   resolve the India Payroll blocker; port customizations and run migrations
   and regression tests there only.
5. **Customer readiness:** data exports, backup/restore, production security,
   India hosting comparison, onboarding and trial materials.
6. **Release gate:** staging acceptance, security tests, real restore test,
   customer UAT and explicit production approval. No production deployment,
   paid purchase, irreversible migration or data import is authorized by this
   design alone.

Every requirement and test result must be marked PASS, FAIL, BLOCKED or NOT
TESTED with evidence. Data retention, expected employee count, hosting choice,
legal/payroll validation, and final customer permissions remain explicit
decisions for the customer and product owner.

## Commercial boundary

The complete 31-requirement product, stable staging, security validation,
customer exports, disaster recovery and all requested documentation exceed the
indicative INR 25,000 budget as a single undifferentiated commitment. The
delivery plan must separate a first agreed HRMS scope from advanced
customizations, hosting, native distribution, third-party costs, legal/payroll
validation and ongoing maintenance. No unlimited support or lifetime hosting
is implied.

## Rollback and change safety

Keep the current development site and database volume untouched. Stage
application/configuration changes in an isolated environment, take a verified
pre-change backup, and use reversible deployment or documented database
restore procedures. Never delete or replace a database volume as a rollback
shortcut. Do not begin implementation until this design is approved and a
separate implementation plan is reviewed.
