# Client Demo Guide

**Baseline date:** 2026-12-12

## Current local state

The current site is `http://hrms.localhost:8000` and remains empty apart from
Frappe system users. Database counts are 2 users, 0 companies, and 0 employees.
No synthetic company, employee or location records are to be prepared or
imported.

The Administrator credential remains the current protected random credential.
It is not repeated in this guide. Frappe's built-in Guest user remains.

Do not use historical demo accounts or credential handoff files as current
client data. Browser sign-in and employee workflows have not been acceptance
tested.

## Historical-only walkthrough

The 2026-12-11 demo evidence is historical: it previously showed synthetic
company/employee/shift data and a PWA punch flow. Those records no longer exist
and must not be described as current demo assets.

Historical evidence does not establish:

- real browser or mobile sign-in;
- real GPS/camera capture;
- geofence boundary enforcement;
- private-photo access;
- facial identity or liveness;
- offline synchronization;
- role or company isolation;
- payroll or statutory workflows.

## Demonstration boundaries

Until later approved tasks add isolated test data, use this site only for:

- Frappe route reachability;
- source and implementation inspection;
- authorized security and role design;
- planning isolated restore and staging tests.

Do not seed records, use deleted demo credentials, or represent this development
site as production-ready or production data.
