# QA Test Report

**Report date:** 2026-12-12  
**Environment:** Frappe/HRMS v17 development site `hrms.localhost`

## Task 1 baseline evidence (captured 2026-12-12)

The following table is the Task 1 baseline capture, not a claim that every
item was rerun during Task 4. Task 4 current rechecks are listed separately
below.

| Check | Result | Evidence |
|---|---|---|
| 127.0.0.1 login route | PASS | HTTP 200 |
| hrms.localhost login route | PASS | HTTP 200 |
| Host port 8000 owner | PASS at Task 1 capture | Only `docker-frappe-1` was running and publishing host port 8000 |
| Database counts | PASS | 2 users, 0 companies, 0 employees |
| Git/runtime provenance | PASS at Task 1 capture | Commit `c1504e8...` on `develop`; active image/mount/port evidence captured |
| Installed app versions | PASS | Frappe, ERPNext, HRMS, India Payroll and Smart Attendance as recorded |
| Backup gzip integrity | PASS | Database gzip stream decompressed successfully |
| Public/private tar integrity | PASS | Tar listings succeeded |
| Site config JSON integrity | PASS | JSON parsed successfully |
| Repository bundle/worktree archives | PASS | Bundle verification and archive listing succeeded |
| Isolated restore | PASS | Protected 2026-12-12 backup restored in an isolated temporary site; cleanup passed |
| Browser sign-in/device attendance | NOT TESTED | No browser sign-in or physical device test performed |
| Authorization matrix/company isolation | NOT TESTED | No cross-role or cross-company test executed |
| 31 requirement acceptance suite | NOT TESTED/BLOCKED | Matrix status is 31-row; no full suite has been run |

## Priority 0 final evidence gate — 2026-12-12

The Task 1–3 source reports are dated 2026-12-12. Their report-file metadata
timestamps were 02:15:47 (Task 1), 02:34:08 (Task 2), and 02:42:34 (Task 3),
local time. These are report-file timestamps, not individual command
execution times; the source reports do not retain per-command timestamps.
Task 1 also explicitly notes that its full raw runtime/integrity command
transcripts were not retained. The Task 4 checks below have command-start
timestamps in local time.

### Task 1 — baseline and archive integrity (historical capture)

The Task 1 report records the baseline on 2026-12-12: both login routes HTTP
200, database counts 2/0/0 (users/companies/employees), `docker-frappe-1` as
the only running port-8000 publisher, and integrity checks passing for the
named archive artifacts and repository bundle. It did not independently
verify archive contents against the live site and did not perform an isolated
restore. Its exact recorded documentation-check commands and results were:

```powershell
Select-String -Path DEPLOYMENT.md -Pattern 'captured while|independently verify'
```

Matched lines 26–27 with capture-time counts and an explicit archive-content
caveat.

```powershell
Select-String -Path BUILD_PROGRESS.md -Pattern '722 status entries in the initial Task 1 capture and 741 in the current|audit update. The shared checkout was already substantially dirty'
```

Matched lines 21–22, distinguishing initial 722 from latest audit 741.

```powershell
Select-String -Path docs\02-architecture\AS_IS_SYSTEM_AUDIT.md -Pattern '741 status entries are dirty or untracked'
```

Matched the latest audit count.

```powershell
git status --short -- BUILD_PROGRESS.md DEPLOYMENT.md docs/02-architecture/AS_IS_SYSTEM_AUDIT.md .superpowers/sdd/2026-12-12-hrms-p0-baseline-and-safety/task-1-report.md
```

Showed the three listed implementation documents as untracked. The Task 1
report summarizes additional read-only HTTP, Docker, MariaDB, Git, Docker
inspect, and `bench list-apps` checks, but does not retain their complete
command transcripts or execution timestamps.

### Task 2 — isolated restore (historical, 2026-12-12)

Only the named protected 2026-12-12 database/public/private archives were
restore-tested. The exact absence, volume identity, copy/integrity, restore,
verification, and cleanup commands are preserved in
`.superpowers/sdd/2026-12-12-hrms-p0-baseline-and-safety/task-2-report.md`.
The report records gzip/tar integrity PASS; restore PASS; restored apps
Frappe/ERPNext/HRMS/India Payroll/Smart Attendance; temporary-site HTTP 200;
counts 2/0/0; original-site HTTP 200 and counts 2/0/0; MariaDB volume
`docker_mariadb-data|/var/lib/docker/volumes/docker_mariadb-data/_data`
unchanged; and exact temporary resources removed. No demo data was imported.
The report is dated 2026-12-12; per-command execution timestamps were not
retained. This does not validate any other backup or future recovery process.

### Task 3 — startup TDD and post-change routes (historical, 2026-12-12)

Initial RED command, before the startup change:

```powershell
docker exec docker-frappe-1 bash -lc "python -m unittest discover -s /workspace/tests -v"
```

Result: exit 1; both tests failed against the old script (it bootstrapped
after `bench start`, and missing bench incorrectly returned success).

Initial GREEN and Bash syntax command, after the change:

```powershell
docker exec docker-frappe-1 bash -lc "bash -n /workspace/init.sh && python -m unittest discover -s /workspace/tests -v"
```

Result: exit 0; syntax check and both startup tests passed.

The working-directory assertion then produced a second RED result: the
existing-bench test failed only because startup ran from
`/tmp/tmp4xqug06y/bench/apps/frappe` instead of `/tmp/tmp4xqug06y/bench`;
the missing-bench test passed. The final GREEN and syntax command was:

```powershell
docker exec docker-frappe-1 bash -lc "export TMPDIR=/workspace && bash -n /workspace/init.sh && python -m unittest discover -s /workspace/tests -v"
```

Result: exit 0; Bash syntax passed and both startup tests passed. The Task 3
report is dated 2026-12-12 and its report-file timestamp is 02:42:34 local;
individual command timestamps were not retained.

Post-change route commands, without restarting/recreating the current
container:

```powershell
curl.exe -sS -o NUL -w "127.0.0.1:8000/login HTTP %{http_code}\n" http://127.0.0.1:8000/login
curl.exe -sS -o NUL -w "hrms.localhost:8000/login HTTP %{http_code}\n" http://hrms.localhost:8000/login
```

Both returned HTTP 200. No current-container restart occurred.

### Task 4 — current read-only checks

Command-start times below are local time on 2026-12-12:

| Command | Time | Result |
|---|---:|---|
| `git status --short` | 02:46:34.683 | Existing dirty state present. The default listing was 723 lines; expanded untracked-file counting was 742 paths. Historical Task 1 counts remain 722 initially and 741 at its latest audit update; these are not a clean-baseline comparison. |
| `git diff --check` | 02:46:35.466 | Whitespace diagnostics present: 553,767 diagnostic lines across 708 paths in the dirty tree. No normalization/fixes were made; individual diagnostics cannot be fully attributed against the inherited dirty baseline. |
| `docker ps --all --filter publish=8000 --format "{{.Names}} status={{.Status}}"` | 02:46:41.465 | `docker-frappe-1 status=Up 3 hours`; no other matching container listed. |
| `curl.exe -sS -o NUL -w "127.0.0.1:8000/login HTTP %{http_code}\n" http://127.0.0.1:8000/login` | 02:46:41.656 | HTTP 200 |
| `curl.exe -sS -o NUL -w "hrms.localhost:8000/login HTTP %{http_code}\n" http://hrms.localhost:8000/login` | 02:46:42.029 | HTTP 200 |
| `docker exec -w /home/frappe/frappe-bench docker-frappe-1 bench --site hrms.localhost mariadb --execute 'SELECT (SELECT COUNT(*) FROM tabUser) AS users, (SELECT COUNT(*) FROM tabCompany) AS companies, (SELECT COUNT(*) FROM tabEmployee) AS employees;'` | 02:46:42.315 | 2 users, 0 companies, 0 employees |
| `docker inspect docker_mariadb-data --format '{{.Name}}|{{.Mountpoint}}'` | 02:46:44.720 | `docker_mariadb-data|/var/lib/docker/volumes/docker_mariadb-data/_data` |

Task 4 made no database, container, volume, backup, or unrelated-file changes.
The Task 2 temporary site/database/archive directory had already been
cleaned up as recorded in its report; no database volume was deleted, no old
project container was started or stopped, and no demo data was imported.
Only the planned Task 1–4 files and session reports were changed by this
work; pre-existing unrelated edits remain untouched. No commit was created.

### Gate disposition

Route, port-owner, current database-count, archive-integrity, named-backup
restore, startup-script, and post-change route checks are PASS within their
stated evidence scope. Historical evidence is not substituted for current
evidence. Browser/device, full workflow, authorization, production recovery
automation/RPO/RTO, and payroll/legal acceptance remain NOT TESTED or BLOCKED.
Stop here: do not begin Priority 1 security/authentication work or create
staging until the P0 results are reviewed and a separate plan is approved.

## Historical evidence — 2026-12-11

These results are retained as historical evidence only. They do not describe
the current blank-site baseline.

- Database gzip and public/private archive integrity checks passed.
- A temporary-site recovery check returned HTTP 200 and listed
  Frappe/ERPNext/HRMS. This was not an isolated restore test of the protected
  2026-12-12 archive.
- A Smart Attendance test run passed 5 focused input/photo tests.
- PWA/frontend build passed after historical asset configuration.
- Historical HTTP checks returned 200 for root/PWA/API/brand routes.
- The historical demo had synthetic company, employees and shift location
  records. Those records are deleted and must not be represented as present.

## Not tested or blocked

- Real device GPS/camera, geofence boundaries and photo access
- Offline synchronization and duplicate replay end-to-end behavior
- Browser sign-in and responsive employee workflows
- Leave, attendance regularization, payroll, loans, expenses and approvals
- Role matrix, company isolation and direct-API authorization bypass
- India payroll/legal/statutory validation
- TLS, immutable image pins, durable production storage, automated backup
- Future backup automation, production recovery objectives, and RPO/RTO
  validation

## Result

Current status: **blank baseline, development-only, NOT production-ready**.
No requirement is promoted to PASS solely by historical demo activity or
source inspection. Demo seeding and synthetic records remain unauthorized.

## 2026-12-12 Task 2 isolated restore

The exact temporary site
`hrms-backup-restore-check-20261212.localhost` and database
`hrms_backup_restore_check` were absent before creation. The three named
protected archives were copied to
`/tmp/hrms-backup-restore-check-20261212/` and passed gzip/tar integrity
checks.

Restoration succeeded. The temporary site listed Frappe, ERPNext, HRMS, India
Payroll and Smart Attendance, returned HTTP 200, and had 2 users, 0 companies
and 0 employees. The original `hrms.localhost` also returned HTTP 200 and kept
counts of 2, 0 and 0. MariaDB volume `docker_mariadb-data` was unchanged.

The exact temporary site/database, archived site copy and temporary archive
directory were removed. Post-cleanup checks passed. This result restore-tests
the named 2026-12-12 backup only; it does not prove other backups or future
recovery procedures.
