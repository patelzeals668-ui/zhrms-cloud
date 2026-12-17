# Product Features

**Baseline date:** 2026-12-12

## Current release status

The current `hrms.localhost` site is an empty development baseline. It has
2 users, 0 companies, and 0 employees. The built-in `Administrator` and Guest
users are retained. Synthetic records will not be prepared or seeded.

This is not a production release or a customer-ready demonstration.

## Native and custom capabilities

- Frappe, ERPNext and native HRMS are installed.
- Employee Checkin and native shift/location structures remain available.
- The Smart Attendance customization captures approved employee-linked
  GPS/photo attendance fields, server timestamps and private photo files.
- Face enrollment, facial matching and liveness are disabled and unimplemented.
- Offline punch synchronization is not implemented.
- India Payroll is installed, but its source, v16 compatibility and statutory
  configuration are not validated.

These capabilities are implementation facts or native availability, not
acceptance-approved features.

## Historical implementation evidence

Historical 2026-12-11 checks showed:

- A PWA build and five focused Smart Attendance input/photo unit tests passed.
- A historical synthetic demo company, employees, shifts and location existed.
- Historical HTTP checks passed for the then-current root, PWA, API and asset
  routes.

Those records and claims describe a deleted demo state. They are not evidence
that the current blank site contains demo data or that workflows are complete.

## Not established

No browser sign-in, real-device punch, geofence boundary, authorization matrix,
company isolation, leave/approval, payroll, payslip, expense, notification,
loan, or end-to-end requirement acceptance is established by this baseline.
Production HTTPS, durable storage, backup automation and restore testing remain
outstanding.
