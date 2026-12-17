# Automatic Attendance Reminder System

## Summary

This change adds an automatic attendance reminder scheduler that uses HRMS shift
resolution, Employee Checkin records, leave/holiday data, and the existing PWA
Notification and push relay path. It does not create another attendance engine
or require per-employee reminder configuration. Reminders are enabled unless
`disable_attendance_reminders` is set in Frappe configuration.

The scheduler is registered in the `all` interval, which Frappe runs once per
minute. Active employees are processed in batches and must have an enabled,
linked User. Shift assignment/default-shift resolution, including prior,
current/upcoming, overnight, and adjacent shift instances, is handled by the
existing shift engine.

## Reminder rules

| Event | Relative time | Eligibility |
| --- | --- | --- |
| Punch-in reminder | 5 minutes before shift start | Within the shift's configured check-in window |
| Missed punch-in | 15 minutes after shift start | No existing punch-in |
| Punch-out reminder | At shift end | Employee has punched in but not out |
| Missed punch-out | 15 minutes after shift end | Within the configured check-out window; punch-out still pending |

Each event is discarded when more than five minutes stale. Attendance is
rechecked before notification creation and again immediately before the PWA
notification submission path. Punch queries use the shift engine's resolved,
overlap-adjusted actual window. Explicit IN/OUT and alternating check-in modes
are supported. Approved full-day leave, half-day leave, and holidays without
the shift's holiday-attendance option suppress reminders. Half-day leave
suppresses the entire shift because HRMS does not identify which shift segment
should be considered leave in this service.

## Persistence, retries, and push status

The new **Attendance Reminder Log** DocType stores a unique SHA-256 reminder
identity derived from employee, shift type, shift start, and reminder type.
The unique key and a database row lock provide persistent idempotency across
repeated scheduler runs and restarts. Failed or unavailable relay submissions
can be attempted at most three times, at least one minute apart, before expiry.
Stale unsubmitted log rows are marked expired by a bounded cleanup pass
(200 rows per scheduler run). Failures are isolated and logged; the scheduler
does not intentionally raise delivery failures into core attendance processing.

PWA Notification records distinguish:

* **Not Attempted / Unavailable / Submitted / Failed**: submission state known
  to the application. Submitted means the existing relay accepted the request,
  not that a device received it.
* **Unconfirmed** device delivery: this deployment has no device-delivery
  receipt mechanism, so receipt must not be inferred from a database record.

No additional notification service, artificial audio, or separate mobile app
was introduced. Existing user-initiated permission settings are retained; a
denied browser permission is not repeatedly requested. Notification clicks
route attendance notifications to `/hrms/dashboard/attendance`. Sound and
vibration remain subject to browser, operating-system, and device settings.

## Changed files

Backend:

* `hrms/controllers/attendance_reminder_rules.py`
* `hrms/controllers/attendance_reminders.py`
* `hrms/controllers/tests/test_attendance_reminders.py`
* `hrms/hooks.py`
* `hrms/hr/doctype/attendance_reminder_log/__init__.py`
* `hrms/hr/doctype/attendance_reminder_log/attendance_reminder_log.json`
* `hrms/hr/doctype/attendance_reminder_log/attendance_reminder_log.py`
* `hrms/hr/doctype/pwa_notification/pwa_notification.json`
* `hrms/hr/doctype/pwa_notification/pwa_notification.py`
* `hrms/hr/doctype/pwa_notification/test_pwa_notification.py`
* `hrms/tests/test_attendance_reminder_rules.py`

Frontend:

* `frontend/public/frappe-push-notification.js`
* `frontend/public/sw.js`
* `frontend/src/data/notifications.js`
* `frontend/src/utils/notificationRoute.js`
* `frontend/src/views/Notifications.vue`
* `frontend/test/notification-route.test.js`
* `frontend/test/push-permission.test.js`

## Database changes

`bench migrate` must create the **Attendance Reminder Log** table and update
the **PWA Notification** DocType with push-submission and device-delivery status
fields. No migration was run in this environment. No existing attendance rows
are modified by the feature.

## Verification completed

Commands were run from the repository root unless noted:

| Command | Result |
| --- | --- |
| `python -m unittest hrms.tests.test_attendance_reminder_rules` | Passed: 12 tests |
| `node --test frontend\test\notification-route.test.js frontend\test\push-permission.test.js` | Passed: 3 tests |
| `python -m py_compile hrms\controllers\attendance_reminder_rules.py hrms\controllers\attendance_reminders.py hrms\controllers\tests\test_attendance_reminders.py hrms\hr\doctype\attendance_reminder_log\attendance_reminder_log.py hrms\hr\doctype\pwa_notification\pwa_notification.py` | Passed |
| JSON parsing of `attendance_reminder_log.json` and `pwa_notification.json` | Passed |
| `git -c core.whitespace=cr-at-eol diff --check -- <feature paths>` | Passed; `cr-at-eol` is needed for existing Windows CRLF files |
| `Push-Location frontend; & .\node_modules\.bin\vite.cmd build --outDir C:\Users\Zeel\AppData\Local\Temp\zhrms-attendance-reminders-build --emptyOutDir --base=/assets/hrms/frontend/; $result=$LASTEXITCODE; Pop-Location; exit $result` | Passed; emits existing unresolved-font and bundle-size warnings |

The Frappe integration module now includes coverage for duplicate scheduler
execution, punch-in suppression, and stale-log expiry. The standalone rule
tests and frontend tests do not prove Frappe database, scheduler, relay, or
device delivery integration.

## Required scenario coverage

| Scenario | Status |
| --- | --- |
| Normal punch-in reminder | Rule timing tested; Frappe notification delivery pending |
| Missed punch-in reminder | Frappe test authored; execution pending |
| Suppression after punch-in | Rule tested; Frappe test authored, execution pending |
| Punch-out reminder | Rule eligibility covered; Frappe delivery pending |
| Suppression after punch-out | Rule tested; Frappe delivery pending |
| Approved full-day leave | Rule predicate tested; Frappe leave-record integration pending |
| Half-day leave | Rule predicate tested; Frappe leave-record integration pending |
| Weekly holiday/public holiday | Rule predicate tested; holiday-list integration pending |
| Overnight shift | Rule timing tested; shift-engine integration pending |
| Multiple/overlapping assignments | Pending |
| Default shift | Frappe fixture authored; execution pending |
| No shift | Pending |
| Inactive employee | Pending |
| Newly added employee | Automatic batch selection implemented; integration pending |
| Shift timing changes | Pending |
| Duplicate scheduler execution | Frappe test authored; execution pending |
| Server restart recovery | Persistent identity implemented; restart test pending |
| Push service unavailable/retries | Rule-level retry behavior tested; relay integration pending |
| Notification permission denied | Frontend test passed |
| Notification click route | Frontend route test passed; browser/service-worker test pending |
| Android background notification | Physical-device test pending |
| iPhone installed-PWA notification | Physical-device test pending |
| Default notification sound | Physical-device/OS test pending |
| Payroll and attendance regression suite | Pending |

## Pending verification and limitations

The following checks require a working Frappe bench/site, an available push
relay, browser/device permissions, or physical hardware, and were **not
verified**:

* Frappe integration tests in `hrms/controllers/tests/test_attendance_reminders.py`,
  including notification idempotency and stale-log expiry against a real
  database. Attempting to run them on the host failed during import with
  `ModuleNotFoundError: No module named 'frappe.utils'`.
* A narrow race remains possible if a punch is recorded after the final
  database recheck but before the external relay accepts the push. The service
  minimizes this window; attendance state and an external relay cannot be
  updated atomically.
* `bench migrate`, scheduler enablement, worker/Redis connectivity, and
  attendance/payroll regression tests.
* Real Firebase/FCM relay submission or confirmation of a notification on a
  device. Relay submission status is not device-delivery evidence.
* Browser UI screenshots, notification click-through in a running employee
  app, Android background/lock-screen delivery, and iPhone installed-PWA
  delivery, sound, or vibration.
* The host's Docker Engine was unavailable, and the host `bench` command is
  incompatible with the installed PyPI Frappe package (`ModuleNotFoundError:
  pwd`). Physical-device tests are pending, not passed.

The requested notification screenshot and mobile testing evidence are
therefore not included. Permission must be granted by the employee through the
existing user-initiated browser/PWA flow. HTTPS, a valid push relay
configuration, active scheduler/workers, and supported device/browser
capabilities are deployment prerequisites.

## Local development commands

These are commands for the repository's existing development stack; they have
not been validated here. The current `docker/docker-compose.yml` and Docker
setup contain local modifications and should be reviewed before use. Do not
expose this development stack publicly.

From the repository root in PowerShell:

```powershell
docker compose -f .\docker\docker-compose.yml up -d
docker compose -f .\docker\docker-compose.yml logs -f frappe
docker compose -f .\docker\docker-compose.yml exec frappe bash -lc 'cd /home/frappe/frappe-bench && bench --site hrms.localhost migrate'
docker compose -f .\docker\docker-compose.yml exec frappe bash -lc 'cd /home/frappe/frappe-bench && bench --site hrms.localhost scheduler enable'
docker compose -f .\docker\docker-compose.yml exec frappe bash -lc 'cd /home/frappe/frappe-bench && bench --site hrms.localhost scheduler resume'
```

Run the standalone checks from the repository root:

```powershell
python -m unittest hrms.tests.test_attendance_reminder_rules
node --test frontend\test\notification-route.test.js frontend\test\push-permission.test.js
```

Run the Frappe integration tests inside the bench after migration:

```powershell
docker compose -f .\docker\docker-compose.yml exec frappe bash -lc 'cd /home/frappe/frappe-bench && bench --site hrms.localhost run-tests --module hrms.controllers.tests.test_attendance_reminders'
docker compose -f .\docker\docker-compose.yml exec frappe bash -lc 'cd /home/frappe/frappe-bench && bench --site hrms.localhost run-tests --app hrms'
```

## Production deployment

Do not deploy this feature using the current mutable development compose setup.
Use a pinned, supported Frappe/ERPNext/HRMS environment: configure HTTPS and
protected site settings, verify Redis and background workers, ensure the
scheduler is enabled, configure the supported Frappe push relay, run
`bench migrate`, and validate the app, permissions, backups, rollback, and
device behavior in staging before release. No production deployment or
employee data import is authorized by this report.

## Delivery state

The feature implementation is maintained on the dedicated
`feat/automatic-attendance-push-reminders` branch and has not been merged.
Frappe integration, migration, device tests, and screenshots remain pending.
Implementation commit: `8efa14a4b`. Publishing the branch with
`git push -u origin feat/automatic-attendance-push-reminders` failed because
GitHub rejected the available credentials and interactive authentication is
disabled. The branch is therefore not on the remote and no pull request was
created. The repository PR template is `.github/PULL_REQUEST_TEMPLATE.md`;
use it unchanged when an authenticated publisher opens the PR.
