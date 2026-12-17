# Build Progress

**Baseline date:** 2026-12-12  
**Current status:** Development-only, blank baseline, not production-ready

At the 2026-12-12 check, `hrms.localhost` had 2 users, 0 companies, and
0 employees. The protected archive was captured while the live site reported
those counts; the named 2026-12-12 backup subsequently passed an isolated
restore test. That test does not validate any other backup or future recovery
procedure. Synthetic records and demo seeding are not authorized. The
previous demo database and old archives are unavailable.

## Current baseline

- **Current routes:** Both `127.0.0.1:8000/login` and
  `hrms.localhost:8000/login` return HTTP 200.
- **Current container:** `docker-frappe-1` is running and publishes host port
  8000. Two older containers declare host port 8000 but are stopped.
- **Runtime apps:** Frappe 17 develop, ERPNext 17 develop, HRMS 17.0.0-dev,
  India Payroll 16.0.1, and Smart Attendance 0.1.0.
- **Checkout:** Commit `c1504e8ca366dadc5340ce3dc4224d6118e69e38` on `develop`,
  with 722 status entries in the initial Task 1 capture and 741 in the current
  audit update. The shared checkout was already substantially dirty; these
  counts are not a clean-baseline comparison.
- **Archive integrity:** Database gzip, public/private tar files, site
  configuration JSON, repository bundle, worktree patch, untracked ZIP and
  container custom-source archive passed integrity checks.
- **Restore status:** The 2026-12-12 protected current-site backup passed an
  isolated restore test. The exact temporary site/database were removed after
  verification; the original site and MariaDB volume remained unchanged.
- **Startup safety:** Focused startup tests were TDD red then green. The
  current container was not restarted or recreated; both live login routes
  remained HTTP 200 after the change.
- **Final evidence gate:** Current route/count/port checks and exact Task 1–3
  commands/results are recorded in `docs/05-testing/QA_TEST_REPORT.md`.
  `git status --short` confirms a substantially dirty shared checkout;
  `git diff --check` reports existing whitespace diagnostics across the dirty
  tree. No cleanup or normalization was performed.

## Requirements and delivery

- 31 requirements are covered by
  `docs/01-business/REQUIREMENT_TRACEABILITY_MATRIX.md`.
- Current requirement statuses distinguish PASS, FAIL, BLOCKED and NOT TESTED.
- No requirement is complete solely from historical demo activity.
- India payroll remains blocked pending verified upstream source provenance,
  compatibility, and specialist/statutory validation.
- Production readiness is not established.

## Historical evidence — 2026-12-11

Preserved for auditability only:

- Docker services, MariaDB 11.8, Redis and the Frappe bench were inspected.
- A temporary recovery site was used to verify a historical backup, and
  Frappe/ERPNext/HRMS were listed. The temporary site was removed.
- The historical site was restarted and root/PWA/API/brand/Socket.IO checks
  passed.
- Smart Attendance historical unit/input/photo tests passed.
- A synthetic demo company, synthetic employees, shifts and synthetic location
  existed historically and are no longer present.

## Outstanding work

Production storage, immutable app/image pins, HTTPS, secret management,
automated backups, future-backup recovery and production RPO/RTO, real-device
tests, browser sign-in, role/isolation testing, workflow acceptance and
qualified statutory review remain unverified.

## Priority 0 disposition

Priority 0 evidence is recorded, with explicit limitations. Only the named
2026-12-12 backup was restore-tested. This is not production readiness.
Do not begin Priority 1 security/authentication changes or create staging
until these results are reviewed and a separate plan is approved. No commits
were created; the shared checkout's pre-existing dirty state and unrelated
edits were preserved.
