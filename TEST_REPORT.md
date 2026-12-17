# Test Report

**Current report date:** 2026-12-12

## Current test status

| Check | Result |
|---|---|
| Both login routes | PASS: HTTP 200 for loopback and `hrms.localhost` |
| Database counts | PASS: 2 users, 0 companies, 0 employees |
| Active port owner | PASS: `docker-frappe-1` running on host port 8000 |
| Container/image/mount provenance | PASS: evidence captured without source or container changes |
| App versions | PASS: Frappe/ERPNext/HRMS/India Payroll/Smart Attendance captured |
| Protected archive integrity | PASS: gzip, tar, JSON, bundle, patch, ZIP and container archive checks passed |
| Isolated archive restore | BLOCKED: not performed |
| Browser/device/authorization acceptance | NOT TESTED |
| Full 31-requirement suite | NOT TESTED/BLOCKED |

The current site is blank. No seed script or database change was run.

## Historical test evidence — 2026-12-11

The following evidence is historical and is not current-state proof:

| Historical check | Historical result |
|---|---|
| Database/public/private archive integrity | Passed |
| Temporary recovery site | API HTTP 200 and native apps listed; temporary site removed |
| Smart Attendance unit tests | 5 focused input/photo tests passed |
| PWA build | Passed with recorded warnings |
| Historical restart and HTTP checks | Root/PWA/API/assets/Socket.IO passed |
| Historical demo data | Synthetic company, employees, shifts and location existed |

The historical temporary recovery test is distinct from the protected archive
and does not establish restore recoverability of the current backup.

## Current gaps

No real-device, browser sign-in, geofence boundary, authorization, company
isolation, payroll, leave, expense or export acceptance suite was run.
Production HTTPS, durable storage, secret management, automated backup,
isolated restore and real recovery tests remain unverified.

**Overall result:** development baseline only; production-ready status is not
established.
