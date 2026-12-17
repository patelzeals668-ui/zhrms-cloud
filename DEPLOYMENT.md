# Deployment Guide

**Baseline date:** 2026-12-12

## Current development state

The running site is `hrms.localhost` on Frappe/HRMS v17 development.
It has 2 users, 0 companies, and 0 employees. The current site is blank and
will not be seeded.

The active Frappe container is `docker-frappe-1`, uses
`frappe/bench:latest`, and maps host ports 8000 and 9000. The host
`D:\PROJECTS\HRMS\hrms\docker` directory is mounted at `/workspace`.
The current stack is development-only and must not be exposed publicly.

## Current credential and data policy

Retain the current unique random Administrator password. Do not copy it into
documentation or source control. Frappe's built-in Guest user remains.

Do not import the deleted demo database, old synthetic records or employee PII.
Keep customer sites, databases and file stores isolated.

## Backup status

The protected 2026-12-12 archive was captured while the live site reported
2 users, 0 companies, and 0 employees. This does not independently verify the
archive contents against the live site. Integrity checks passed for the
database gzip, public/private tar archives, site configuration JSON,
repository bundle, worktree patch, untracked ZIP and container custom-source
archive.

An isolated restore test has not been performed. Backup automation and
production recoverability are therefore not established.

## Historical recovery evidence

The 2026-12-11 temporary recovery test passed for a historical backup and
then used a temporary site. It is not evidence that the 2026-12-12 protected
archive is restorable. It must be retained only as historical evidence.

## Production approach

Use a separate pinned staging environment before any customer release:

1. Pin Frappe, ERPNext, HRMS, Python, database, Redis and application commits.
2. Resolve India Payroll source/provenance and qualified statutory validation.
3. Use an immutable production image and supported production process, not
   mutable `bench start`.
4. Configure HTTPS, protected secrets, durable database/site/file storage,
   role isolation and private-file access.
5. Take an encrypted pre-change backup and test isolated restore and rollback.
6. Run security, role, workflow, device, browser and requirement acceptance
   tests before any production approval.
7. Do not enable facial matching/liveness or statutory payroll until their
   approved safeguards and validations are complete.

No production deployment or data import is authorized by this baseline alone.
