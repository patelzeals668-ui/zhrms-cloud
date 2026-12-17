# Smart Attendance

This app extends the existing HRMS `Employee Checkin` DocType and the existing HRMS employee PWA. It does not create an attendance table, engine, portal, or authentication system.

## Features

- Records a server timestamp, browser GPS coordinates, reported GPS accuracy, and GPS capture time during a user-initiated IN/OUT punch.
- Uses the native HRMS `Employee Checkin` validation, including assigned `Shift Location` radius validation.
- Optionally requires a camera snapshot during the punch. Snapshots are size/format-validated, stripped of image metadata by re-encoding, and attached as private `File` records.
- Reads check-in history through an authenticated endpoint filtered to the single active Employee linked to the signed-in User; it does not grant Employee Checkin list permissions.
- Limits employee-created check-ins to the employee linked to the signed-in Frappe user. Direct Employee Checkin inserts from that user are rejected; duplicate request IDs and repeated IN/OUT directions are rejected.
- HR Manager and System Manager users retain native manual attendance workflows as an HR-controlled alternative.
- Face matching and liveness are explicitly reported as `Disabled`; this app does not claim to verify identity.

## Install in the existing bench

Place this app in the existing bench's `apps` directory, install its Python package, add it to the bench app list, then run:

```bash
bench --site hrms.localhost install-app smart_attendance
bench --site hrms.localhost migrate
bench --site hrms.localhost set-config smart_attendance_capture_photo 1
bench --site hrms.localhost set-config smart_attendance_require_photo 1
bench --site hrms.localhost set-config smart_attendance_max_accuracy_m 100
bench --site hrms.localhost clear-cache
```

`smart_attendance_max_accuracy_m` is the maximum browser-reported accuracy accepted by both the UI and API. Configure it for the site; the default is 100 m. The UI shows the measured accuracy and required limit, and offers a location retry after timeouts or insufficient accuracy.

The demo data helper requires an explicitly authorized test office configured in `site_config.json`:

```bash
bench --site hrms.localhost set-config smart_attendance_demo_location_name "Authorized Test Office"
bench --site hrms.localhost set-config smart_attendance_demo_latitude <latitude>
bench --site hrms.localhost set-config smart_attendance_demo_longitude <longitude>
bench --site hrms.localhost set-config smart_attendance_demo_radius_m <radius_m>
bench --site hrms.localhost execute smart_attendance.demo_data.reconfigure_demo_attendance_from_site_config
```

Enable native geolocation tracking in HR Settings and configure approved `Shift Location` coordinates/radii before allowing employee punches. Use HTTPS on deployed sites; browser camera and geolocation APIs require a secure context except on localhost.

## Limitations

Browser GPS accuracy is client-reported and can be spoofed. A geofence validates submitted coordinates, not physical-device integrity. Request IDs prevent exact request replay; they are not a full device attestation or anti-spoof mechanism. Do not treat GPS or a captured photo as biometric identity verification.

Do not enable facial recognition or liveness until a commercially licensed model, privacy/retention policy, consent flow, accuracy evaluation, and security tests are reviewed and approved.
