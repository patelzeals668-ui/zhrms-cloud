# Priority 0 Baseline and Runtime Safety Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Publish an evidence-based current-state audit, verify the current-site backup by isolated restore, and prevent container startup from accidentally reinitializing or overwriting a site.

**Architecture:** Keep the existing v17 bench, active site and MariaDB volume unchanged. Capture current state before edits, restore only into a uniquely named temporary site, and make the development entrypoint start an existing bench or fail closed. Do not start or stop unrelated containers.

**Tech Stack:** Frappe Bench v17 development, Docker Compose, MariaDB 11.8, Bash, Python standard-library `unittest`, PowerShell and `curl.exe`.

**Spec:** `docs/superpowers/specs/2026-12-12-hrms-product-design.md`

## Global Constraints

- Never downgrade, reinitialize or overwrite `hrms.localhost` in place.
- Never delete or replace the Docker MariaDB volume.
- Never start or stop `zautomation-api-1`, `voice-ai-api-1` or other unrelated projects.
- Do not import demo data or expose employee contact details in reports.
- Keep the unique random Administrator password; never use `admin` as a default.
- Preserve all pre-existing Git changes and line endings; do not reset, normalize or commit unrelated files.
- Do not create commits unless separately requested; the worktree is already dirty.
- Do not claim backup recoverability until the isolated restore task passes.
- Do not use the development startup path as a production deployment.

## Review Focus

1. **Existing bench startup must not fall through into bootstrap.** `test_existing_bench_executes_start_only` asserts that the fake `bench` receives only `start`.
2. **Missing bench must fail closed instead of creating a site with defaults.** `test_missing_bench_fails_without_bootstrap` asserts non-zero exit and no `bench init`, `new-site` or `--force` invocation.
3. **Restore must not target or replace the active site.** The restore task uses a unique test site/database, verifies both sites independently, and drops only the test site.
4. **Historical port mappings must not trigger service changes.** Audit records active/stopped container status and HTTP results; no unrelated container is started or stopped.
5. **Stale demo claims and personal data must not leak into current documentation.** The traceability/report review checks current empty-site evidence and marks unverified requirements `NOT TESTED` or `BLOCKED`.

---

## Scope boundary

This plan delivers Priority 0 only. After its evidence and safety checks are
reviewed, create separate plans for:

1. HR-only authorization, account lifecycle and PWA password routes.
2. Attendance capture, breaks, offline synchronization, shifts and approvals.
3. Leave, payroll, loans/expenses, cashbook and the India Payroll compatibility
   decision.
4. Stable v16 staging, production hosting, data exports and disaster recovery.
5. Full QA, mobile/UAT, onboarding, trial and the remaining required documents.

The official India Payroll source remains a production blocker until a
maintained compatible source is validated. This P0 plan does not resolve that
blocker or authorize production deployment.

### Task 1: Record the current baseline and correct stale status documents

**Files:**
- Create: `docs/02-architecture/AS_IS_SYSTEM_AUDIT.md`
- Create: `docs/01-business/REQUIREMENT_TRACEABILITY_MATRIX.md`
- Create: `docs/05-testing/QA_TEST_REPORT.md`
- Modify: `BUILD_PROGRESS.md`
- Modify: `PRODUCT_FEATURES.md`
- Modify: `TEST_REPORT.md`
- Modify: `CLIENT_DEMO.md`
- Modify: `DEPLOYMENT.md`

**Interfaces:**
- Consumes: the approved design and current runtime evidence.
- Produces: a dated, evidence-backed baseline and a 31-row requirement matrix
  for later security, feature and release plans.

- [ ] **Step 1: Recheck HTTP routing, active/stopped port owners and database counts.**

Run in PowerShell:

```powershell
curl.exe --max-time 10 -sS -o NUL -w "127.0.0.1:8000/login HTTP %{http_code}`n" http://127.0.0.1:8000/login
curl.exe --max-time 10 -sS -o NUL -w "hrms.localhost:8000/login HTTP %{http_code}`n" http://hrms.localhost:8000/login
docker ps --all --filter publish=8000 --format "{{.Names}} status={{.Status}} ports={{.Ports}}"
$query = "SELECT COUNT(*) FROM tabUser; SELECT COUNT(*) FROM tabCompany; SELECT COUNT(*) FROM tabEmployee;"
$query | docker exec -i docker-frappe-1 bash -lc "cd /home/frappe/frappe-bench && bench --site hrms.localhost mariadb --batch --skip-column-names"
```

Expected baseline: both login routes return `200`; current counts are `2`, `0`,
`0` (users, companies, employees); only the Frappe container is running on
host port 8000. Record any changed result rather than assuming it.

- [ ] **Step 2: Record repository and runtime provenance without changing user files.**

Run `git status --short`, `git diff --ignore-space-at-eol --stat`,
`docker inspect` for the active Frappe container/image/mounts, and
`bench --site hrms.localhost list-apps`. Record the current commits, mount
relationship, port mappings, versions, backup location and limitations. Do not
copy secrets or employee contact data into documentation. Record the verified
integrity results for the database gzip, public/private tar archives, site
configuration JSON, repository bundle, worktree patch, untracked-files ZIP and
container custom-source archive.

- [ ] **Step 3: Write the as-is audit and all 31 traceability rows.**

For each REQ-001 through REQ-031, include native capability, inspected existing
implementation, gap, configuration/customization, dependency, role,
acceptance criteria, evidence and status. Mark only evidence-backed results
`PASS`; use `NOT TESTED`, `FAIL` or `BLOCKED` otherwise. Clearly state that
the previous demo database and old archives are unavailable and the current
site is empty.

- [ ] **Step 4: Reconcile the existing root documentation.**

Preserve historical test results as historical evidence, but remove any
present-tense claim that the deleted company, employees or demo site currently
exist. State that the current site is blank, demo seeding is not authorized,
and production readiness is not established.

- [ ] **Step 5: Review for data leakage and contradictory status.**

Check that no names, emails, phone numbers, passwords, database credentials or
private file contents appear in the new/updated documents. Cross-check all
counts, route results, app versions and requirement statuses against the
captured evidence.

### Task 2: Restore-test the current blank-site backup in isolation

**Files:**
- Modify: `docs/02-architecture/AS_IS_SYSTEM_AUDIT.md`
- Modify: `docs/05-testing/QA_TEST_REPORT.md`
- Modify: `BUILD_PROGRESS.md`

**Interfaces:**
- Consumes: protected database, public-files and private-files backups in the
  session backup directory.
- Produces: a restore-test result and evidence that the original site/volume
  remained unchanged.

- [ ] **Step 1: Verify the exact restore target does not already exist.**

Use the unique site name `hrms-backup-restore-check-20261212.localhost` and
database name `hrms_backup_restore_check`. Check both the bench site folder
and MariaDB database catalog first. If either exists, stop and choose a new
unique name; never use `--force`.

- [ ] **Step 2: Copy only the protected backup archives to a temporary container path.**

Copy the database, public-files and private-files archives from the restricted
backup directory to `/tmp/hrms-backup-restore-check-20261212/`. Do not copy
site secrets into the repository or print credential values. Recheck gzip/tar
integrity after copying. The verified source files are
`20261212_010840-hrms_localhost-database.sql.gz`,
`20261212_010840-hrms_localhost-files.tgz` and
`20261212_010840-hrms_localhost-private-files.tgz`; the backup root is the
protected session directory `hrms-as-is-20261212_0102`.

- [ ] **Step 3: Restore to the isolated site using the supported `bench restore` options.**

Run `bench --site hrms-backup-restore-check-20261212.localhost restore
<database-backup> --db-name hrms_backup_restore_check --db-root-password
<protected-value> --admin-password <fresh-random-value> --with-public-files
<public-archive> --with-private-files <private-archive>`. Obtain both password
values from protected local input; do not place them in Git, command output or
documentation. Do not pass `--force`.

- [ ] **Step 4: Verify the restored site, then independently recheck the original.**

Run `bench --site hrms-backup-restore-check-20261212.localhost list-apps`,
request its login page, and repeat the count query from Task 1. The restored
site must list `frappe`, `erpnext`, `hrms`, `india_payroll` and
`smart_attendance`, and have counts `2`, `0`, `0`.
Recheck `hrms.localhost` returns HTTP 200 and still has counts `2`, `0`, `0`.
Confirm the MariaDB volume identifier is unchanged.

- [ ] **Step 5: Remove only the test site/database and temporary archives.**

After recording results, run `bench drop-site
hrms-backup-restore-check-20261212.localhost --no-backup
--db-root-password <protected-value>` with the protected database-root
credential. Do not use `--force`; verify that only the exact test site/database
were removed and that the original site still returns HTTP 200. Remove only
the named `/tmp/hrms-backup-restore-check-20261212/` directory and its
contents.

- [ ] **Step 6: Record the outcome without overstating it.**

If every restore and post-cleanup check passes, record the exact commands and
say this specific current-site backup was restore-tested. If any step fails,
record `FAIL` or `BLOCKED`; do not claim the backup is recoverable.

### Task 3: Make the development entrypoint fail closed

**Files:**
- Modify: `docker/init.sh`
- Create: `docker/tests/test_init.py`

**Interfaces:**
- Consumes: `FRAPPE_BENCH_DIR` (defaults to `/home/frappe/frappe-bench`) and
  the existing `bench` executable.
- Produces: an entrypoint that starts an already-provisioned bench or exits
  clearly if the bench is absent; it never creates or overwrites a site.

- [ ] **Step 1: Write tests for the two startup paths.**

Add `test_existing_bench_executes_start_only` and
`test_missing_bench_fails_without_bootstrap`. Use a temporary bench directory
and a fake `bench` executable; assert the existing path invokes only `start`,
and the missing path exits non-zero without invoking `init`, `new-site` or
`--force`.

- [ ] **Step 2: Run the tests and verify they fail against the current script.**

Run inside the Frappe container:

```powershell
docker exec docker-frappe-1 bash -lc "python -m unittest discover -s /workspace/tests -v"
```

Expected: the tests expose the current fall-through into bootstrap after
`bench start` returns and the implicit `new-site --force` path.

- [ ] **Step 3: Implement the smallest safe entrypoint change.**

In `docker/init.sh`, resolve `FRAPPE_BENCH_DIR`; if
`$FRAPPE_BENCH_DIR/apps/frappe` exists, change to that directory and `exec
bench start`. Otherwise print a clear error and exit non-zero. Remove automatic
`bench init`, `bench get-app`, `bench new-site --force`, and the hard-coded
`--admin-password admin` path. Fresh bench provisioning will be documented
and authorized separately. Since installed app source is not mounted or
persistent, a replacement container will now fail closed and require a
separately approved recovery/bootstrap procedure; do not recreate or restart
the current container as part of this task.

- [ ] **Step 4: Run focused startup tests and syntax validation.**

Run:

```powershell
docker exec docker-frappe-1 bash -lc "bash -n /workspace/init.sh && python -m unittest discover -s /workspace/tests -v"
```

Expected: both tests pass and Bash syntax validation exits `0`.

- [ ] **Step 5: Verify the live site without restarting the container.**

Repeat the two Task 1 HTTP checks and confirm both return `200`. Do not restart
the current bench or any unrelated container to test the edited startup
script.

### Task 4: Close the Priority 0 evidence gate

**Files:**
- Modify: `docs/02-architecture/AS_IS_SYSTEM_AUDIT.md`
- Modify: `docs/05-testing/QA_TEST_REPORT.md`
- Modify: `BUILD_PROGRESS.md`

**Interfaces:**
- Consumes: results from Tasks 1–3.
- Produces: an auditable Priority 0 status and explicit blockers for the next
  sub-project plans.

- [ ] **Step 1: Record exact test commands, results and timestamps.**

Report PASS/FAIL/BLOCKED/NOT TESTED for route, port, database-count, archive,
restore, startup-script and post-change checks. Separate historical evidence
from current evidence.

- [ ] **Step 2: Recheck that no unrelated or destructive changes occurred.**

Run `git status --short`, `git diff --check`, and
`docker ps --all --filter publish=8000 --format "{{.Names}} status={{.Status}}"`.
Confirm no database volume was deleted, no old project container was started
or stopped, no demo data was imported and no unrelated files were edited.

- [ ] **Step 3: Stop at the next explicit gate.**

Do not begin Priority 1 security/authentication changes or create staging
until the P0 results are reviewed and a separate plan is approved.
