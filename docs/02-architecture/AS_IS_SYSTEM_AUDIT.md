# As-Is System Audit

**Audit date:** 2026-12-12  
**Current status:** Baseline recorded; not production-ready; blank site

## Executive baseline

The running development site is `hrms.localhost` on Frappe/HRMS v17. It is
kept empty apart from Frappe system users. The current database counts are
2 users, 0 companies, and 0 employees. Demo seeding is not authorized, and
no synthetic records will be prepared or imported.

The previous demo database and old backup archives are unavailable or deleted.
The protected archives were captured while the live site reported the counts
above. Those counts do not independently establish the contents of the
archives. The named 2026-12-12 backup later passed an isolated restore test;
this validates only that backup, not future backup or recovery procedures.

## Priority 0 final evidence gate — 2026-12-12

Task 4 rechecked the live baseline at 2026-12-12 02:46 IST. The exact commands
and timestamps, including the final read-only safety checks, are recorded in
`docs/05-testing/QA_TEST_REPORT.md` and the Task 4 session report.

| Gate | Current evidence | Status |
|---|---|---|
| Routes | `127.0.0.1:8000/login` and `hrms.localhost:8000/login` both HTTP 200 at 02:46 IST | PASS |
| Port 8000 | `docker ps --all --filter publish=8000 --format "{{.Names}} status={{.Status}}"` listed only `docker-frappe-1 status=Up 3 hours` | PASS |
| Database counts | `hrms.localhost`: 2 users, 0 companies, 0 employees at 02:46 IST | PASS |
| Archive integrity | Earlier Task 1 integrity checks passed; raw full command transcript was not retained | PASS for integrity only |
| Restore | The named 2026-12-12 backup passed Task 2 isolated restore and cleanup | PASS for that backup only |
| Startup script | Task 3 focused startup tests were run TDD red then green; current container was not restarted | PASS for tested behavior |
| Post-change routes | Both login routes remained HTTP 200 after Task 3 without restarting/recreating the current container | PASS |
| Full acceptance, browser/device, authorization | Not executed | NOT TESTED |

This is a development-only baseline, not a production-readiness approval.
Only the named 2026-12-12 backup was restore-tested. Future backup recovery,
RPO/RTO, statutory payroll validation, browser/device workflows, authorization
testing, and production controls remain open. No Priority 1 security or
authentication work, staging environment, or demo-data import is authorized
by this evidence gate.

The shared checkout remains substantially dirty: the historical Task 1
captures recorded 722 entries initially and 741 at the latest audit update.
Task 4 preserved that state and all unrelated edits; the detailed current
status and whitespace-check results are recorded in the QA report.

## Runtime provenance

| Item | Captured result |
|---|---|
| `127.0.0.1:8000/login` | HTTP 200 |
| `hrms.localhost:8000/login` | HTTP 200 |
| Active publisher on host port 8000 | `docker-frappe-1`, Up 2 hours; `0.0.0.0:8000` and `[::]:8000` map to container port 8000 |
| Other containers declaring host port 8000 | `zautomation-api-1` exited 255; `voice-ai-api-1` exited 255; neither was started or stopped |
| Active container image | `frappe/bench:latest`, image ID `sha256:fe1cd1516e1707c6449aab23fa1128a6d17a67eaed038d71dc375df85575511f` |
| Mount relationship | Host `D:\PROJECTS\HRMS\hrms\docker` is bind-mounted read/write at `/workspace`; the repository root is not mounted into the bench |
| Port mappings | 8000/TCP and 9000/TCP published on IPv4/IPv6 wildcard addresses |
| Repository commit | `c1504e8ca366dadc5340ce3dc4224d6118e69e38` on `develop` |
| Repository state | 741 status entries are dirty or untracked in the shared checkout at this audit update; the checkout was already substantially dirty and all unrelated edits were preserved |
| Installed apps | Frappe `17.x.x-develop (b10c326)`, ERPNext `17.x.x-develop (c40c6db)`, HRMS `17.0.0-dev`, India Payroll `16.0.1`, Smart Attendance `0.1.0` |

## Read-only evidence record

The following checks were independently run on 2026-12-12 without modifying
the site or containers:

| Check | Command/result |
|---|---|
| Login routes | `curl.exe` requests to `http://127.0.0.1:8000/login` and `http://hrms.localhost:8000/login`; both returned HTTP 200 |
| Port 8000 publisher | `docker ps --filter publish=8000`; only `docker-frappe-1` was running and published host port 8000 |
| Other declared port users | `docker ps -a` for `zautomation-api-1` and `voice-ai-api-1`; both were already exited |
| App versions | `docker exec -w /home/frappe/frappe-bench docker-frappe-1 bench --site hrms.localhost list-apps`; output matches the versions above |
| Site counts | Read-only `SELECT` counts from `tabUser`, `tabCompany`, and `tabEmployee`; results were 2, 0, and 0 |
| Image and mount | `docker inspect` reported `frappe/bench:latest`, the image ID above, and host `D:\PROJECTS\HRMS\hrms\docker` mounted at `/workspace` |
| Git provenance | `git rev-parse HEAD` returned the commit above; `git branch --show-current` returned `develop` |

The complete raw command transcript was not retained. The protected archive
integrity results below are summarized capture evidence; they do not prove
source-to-backup equivalence or recoverability.

## Installed capabilities and inspected implementation

- Frappe remains the authentication and database authority. The current
  built-in `Administrator` and `Guest` users remain; the random Administrator
  password is retained and is not recorded here.
- HRMS native DocTypes include Employee, Employee Checkin, Shift Type, Shift
  Assignment, Shift Location, Leave Application, Attendance Request,
  Timesheet, and payroll-related DocTypes.
- The custom `smart_attendance` app adds employee-linked check-in ownership,
  unique request-ID duplicate prevention, server punch time, GPS fields,
  private photo attachment, and explicit disabled face/liveness fields.
- Its inspected implementation does not provide break tracking or offline
  punch synchronization.
- Face matching and liveness are disabled in code and have not been
  implemented or enabled.
- Historical unit tests cover input validation and employee-history scoping;
  they do not prove real-device capture, geofence enforcement, browser
  permissions, authorization bypass resistance, or end-to-end workflows.

## Protected archive and backup evidence

Protected archive location:
`C:\Users\Zeel\.copilot\session-state\ab4e7fb2-2c94-4018-9a6a-8a02e205f607\files\hrms-as-is-20261212_0102`

The archive directory is user-only. At capture time, the live site reported
2 users, 0 companies, and 0 employees. The archive contents have not been
verified against the live site by content comparison, but an isolated restore
passed on 2026-12-12. Integrity results:

| Artifact | Result |
|---|---|
| Database gzip | PASS: gzip stream decompressed successfully |
| Public-files tar archive | PASS: tar listing succeeded |
| Private-files tar archive | PASS: tar listing succeeded |
| Site configuration JSON | PASS: JSON parsed successfully |
| Repository bundle | PASS: `git bundle verify` accepted the bundle |
| Working-tree patch | PASS: archive file readable; 42,710,343 bytes |
| Index patch | PASS: archive file readable; 0 bytes |
| Untracked-files ZIP | PASS: ZIP listing succeeded |
| Container custom-source archive | PASS: tar listing succeeded |

These checks establish artifact integrity and the isolated restore proves that
this specific backup can be restored to a temporary Frappe site. The
decompressed database archive should not be treated as evidence that every
future backup or recovery procedure is validated. The temporary site and
database were removed after verification.

## Task 2 isolated restore evidence

Target absence was verified before state creation: the exact temporary site
folder and `hrms_backup_restore_check` database were absent. Only the three
named archives were copied to `/tmp/hrms-backup-restore-check-20261212/`.
Gzip/tar integrity passed after copying.

The isolated site
`hrms-backup-restore-check-20261212.localhost` was created as a temporary
bench target and restored with a fresh random Administrator password. No
demo data was imported. The restored site listed Frappe, ERPNext, HRMS, India
Payroll and Smart Attendance and returned HTTP 200. Restored counts were
2 users, 0 companies and 0 employees.

The original `hrms.localhost` independently returned HTTP 200 and remained at
2 users, 0 companies and 0 employees. The MariaDB volume
`docker_mariadb-data` remained unchanged by name and mountpoint.

Cleanup removed only the exact temporary site, database, archived site copy
and `/tmp/hrms-backup-restore-check-20261212/` directory. Post-cleanup checks
confirmed the original site/counts and unchanged MariaDB volume.

## Security and production constraints

- Current development startup, mutable `frappe/bench:latest`, and published
  ports are not a reproducible production deployment.
- The current Docker port is published on all interfaces.
- HTTPS, secret management, durable production storage, automated backup,
  future-backup recovery, production recovery objectives, and customer
  authorization testing remain unverified.
- The installed India Payroll app reports version `16.0.1` on `develop`.
  Upstream maintenance, source provenance, and compatibility with the
  candidate stable release were not verified in this audit. Statutory payroll
  remains blocked pending that verification and qualified review.
- Previous demo data and old credential handoff locations must not be
  represented as current site state.

## Limitations

No database, source, startup, container, or backup changes were made for this
baseline. No seed script was run. No browser sign-in or device attendance test
was performed. Status classifications in the traceability matrix distinguish
actual evidence from untested or blocked work.
