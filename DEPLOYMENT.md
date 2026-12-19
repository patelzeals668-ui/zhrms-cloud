# Deployment Guide

## Historical baseline and data policy

The 2026-12-12 baseline recorded a development-only `hrms.localhost` site and
an unverified archive. Its recovery checks are historical evidence, not proof
that a production restore works. Retain the current unique Administrator
password; do not copy it into documentation or source control. Keep the built-in
Guest user. Do not import deleted demo databases, synthetic records, or employee
PII. Keep customer sites, databases, and file stores isolated.

The active development Docker stack was originally mounted from the legacy
`D:\PROJECTS\HRMS\hrms\docker` folder. The updated development Compose file in
this repository now binds the `zhrms-cloud` checkout into the bench app paths
and binds development ports to loopback only. The legacy HRMS folder remains a
comparison source and must not be used for new development.

## Production topology and pinned image

`production/compose.yml` follows the official `frappe/frappe_docker` service
layout: MariaDB, cache and queue Redis, configurator, backend, frontend,
WebSockets, short/long workers, scheduler, and a Caddy reverse proxy. Only
Caddy publishes ports 80/443 (TCP and UDP); all Frappe, MariaDB, and Redis
services remain private. Caddy obtains certificates on demand for exact
hostnames in the tenant registry, redirects authorized HTTP hosts to HTTPS,
and rejects hosts that are not registered. Frappe's frontend forwards the
original `$$host` value so each hostname selects its matching isolated site.
The registry is read dynamically; customer domains are not embedded in Caddy
configuration.

The custom image contains Frappe, ERPNext, India Payroll, the pinned
`frappe-ui` submodule, this repository's customized HRMS, and Smart Attendance.
Dependency revisions are in `production/apps.json`; the official Frappe Docker
runtime scripts are checked out at the pinned revision in
`production/compose.yml` and `production/Containerfile`. CI builds the image
from the repository root and tags it with the full source commit SHA. The
frontend/PWA assets are built into that image; no source checkout is mounted in
production.

The existing HRMS attendance-reminder, geolocation, employee PWA, payroll, and
Smart Attendance sources were compared with the legacy checkout. Source
content matches after normalizing Windows line endings; only generated Python
bytecode differs. The current repository files were not replaced with the
legacy copies. Customer-facing HRMS launcher branding uses the existing
`THE AFTER HRMS` identity while upstream publisher, license, and source
attribution are retained. Face/liveness options remain disabled; statutory
payroll setup still requires qualified review.

## One-time VPS setup

Prerequisites:

- Docker Engine and Docker Compose v2.
- DNS for each registered tenant hostname must point to the VPS; inbound TCP
  80/443 and UDP 443 must be allowed.
- An S3-compatible bucket in a separate account/provider for encrypted Restic
  backups.
- The `ghcr.io/patelzeals668-ui/zhrms-cloud` package must be pullable by the
  VPS. Either make the package public or log the VPS into GHCR with a
  read-only package token.
- Protect `main` with pull requests, at least one approval, and the
  **Production Build and Integration** required status check. GitHub branch
  protection enforces review; the workflow deploys only a successful main
  commit.

On the VPS:

```bash
cd /opt/zhrms/zhrms-cloud
git fetch origin main
git checkout main
git pull --ff-only origin main
```

Create the environment file only if it does not exist. **Do not overwrite an
existing production `.env`**:

```bash
test -f production/.env || cp production/.env.example production/.env
chmod 600 production/.env
nano production/.env
```

Set strong, unique values for `DB_ROOT_PASSWORD`, `ADMIN_PASSWORD`, and
`RESTIC_PASSWORD`; use a real S3 bucket URL in `RESTIC_REPOSITORY` and
least-privilege S3 credentials in `AWS_ACCESS_KEY_ID` and
`AWS_SECRET_ACCESS_KEY`. Set `SITE_NAME` to the initial Frappe site hostname
and `ACME_EMAIL` to a monitored email address. Deployment initializes a missing
or empty host-side registry only when no Frappe sites exist or when exactly one
existing site matches `SITE_NAME`. An empty registry with multiple sites, or a
single site that does not match `SITE_NAME`, fails closed. A non-empty registry
is never modified automatically. For a multi-site migration, manually review
the current site list and populate one exact hostname per line:

```bash
cp production/tenant-registry/tenant-domains.txt.example \
  production/tenant-registry/tenant-domains.txt
chmod 600 production/tenant-registry/tenant-domains.txt
nano production/tenant-registry/tenant-domains.txt
```

Replace the example hostname with the registered Frappe site hostnames. Add
other tenant hostnames only after provisioning them with
`production/scripts/provision-tenant.sh`. The registry file is ignored by Git
and mounted read-only into the routing authorization service. Keep secrets
out of GitHub variables, workflow files, and commits.

Set the site time zone to `Asia/Kolkata` and verify company country/currency
and India statutory payroll settings before processing payroll. For GPS
attendance, enable **Allow Geolocation Tracking** in HR Settings for employee punches. Shift Location is optional for the Smart Attendance PWA.
The site setting `smart_attendance_max_accuracy_m` controls the maximum accepted
horizontal error in meters (default 100). The phone samples for up to 20 seconds.
The server checks coordinate ranges, accuracy, freshness, camera evidence and
the employee's current punch state before recording the server time.

### Firebase attendance release

Use a separate Firebase project and an HTTPS staging site for handset acceptance.
On the Hostinger VPS, keep the production credential at
`/opt/zhrms/secrets/firebase-service-account.json`. Use a service account with
FCM send permission for `zhrms-production`. Only queue-short and queue-long
mount the credential. Before switching images, set the file's host group to the
numeric primary GID of the Frappe user in the reviewed image. With rootful Docker:

```bash
worker_gid=$(docker run --rm --entrypoint id "$REVIEWED_IMAGE" -g)
sudo chown root:"$worker_gid" /opt/zhrms/secrets/firebase-service-account.json
sudo chmod 0750 /opt/zhrms/secrets
sudo chmod 0440 /opt/zhrms/secrets/firebase-service-account.json
```

For user-namespace remapping, use the corresponding mapped host GID. The
deployment script tests readability as the worker user before migration.
Record the previous immutable tag and verify the database and private-file
backup. Build and migrate the isolated site first. After migration, configure
the public Web App identifiers and public Web Push certificate from the matching
Firebase project on that site. Run inside the backend container:

```bash
bench --site "$SITE_NAME" set-config --parse firebase_web_config \
  '{"projectId":"zhrms-production","messagingSenderId":"569361984834","appId":"1:569361984834:web:eeecb1b76070bec9d6ecdb","apiKey":"REPLACE_WITH_WEB_API_KEY"}'
bench --site "$SITE_NAME" set-config firebase_vapid_public_key 'REPLACE_WITH_PUBLIC_VAPID_KEY'
bench --site "$SITE_NAME" clear-cache
```

Reload the installed PWA, enable push in App Settings, then open **Employee
Push Device** in Desk as a System Manager. Select the device registered to the
test employee and use **Send test notification**. Repeat with the PWA focused,
backgrounded, closed, and the handset locked. Record OS, browser, time received
and tap destination for each attempt. Inspect **Push Submission** for the FCM
message ID. An accepted submission still needs a handset observation. Repeat
after disabling notifications and after signing out on a shared phone.

Before promoting the image, verify parallel punches and a 300-employee shift
on an isolated site. Confirm unique Employee Checkins, private camera files,
the actual client-site coordinates and matching submission counts. Hold the
release on loss, duplicates, expired eligible reminders, or a failed device
state. To suspend direct sends, clear the site's public VAPID setting and clear
cache. For application rollback, drain the workers, redeploy the recorded prior
image and matching Compose revision, then verify asset and worker health.
Retain the additive device and submission tables and intervening punches.
Exercise database restoration on a separate site before considering recovery
of live data.

Pushes to `feat/**` run configuration and isolated multi-tenant integration
tests without publishing an image or invoking the production deployment
workflow. Only a successful reviewed `main` build publishes its SHA-tagged
image; only that workflow result can trigger production deployment.

After the reviewed `main` commit has passed **Production Build and
Integration** and its SHA-tagged package is available to the VPS, launch with:

```bash
cd /opt/zhrms/zhrms-cloud
production/scripts/deploy.sh --image-tag "$(git rev-parse HEAD)"
```

This pulls the immutable image, waits for MariaDB and Redis, runs the
configurator, creates the site only when it does not exist, installs ERPNext,
India Payroll, HRMS, and Smart Attendance, starts the production services,
checks `/desk`, `/hrms`, the Frappe API and Socket.IO polling handshake over
HTTPS, and installs the daily encrypted-backup cron job. It never runs
`docker compose down` or removes named database/file volumes.

To build the committed source locally on the VPS instead of pulling GHCR:

```bash
cd /opt/zhrms/zhrms-cloud
production/scripts/deploy.sh --build
```

Local builds refuse an uncommitted repository so each image tag identifies its
source. Subsequent reviewed updates deploy automatically after CI succeeds.
To manually deploy a previously tested image, pass its exact SHA:
`production/scripts/deploy.sh --image-tag <40-character-commit-sha>`.

Configure these GitHub repository secrets for `production-deploy.yml`:

| Secret | Value |
| --- | --- |
| `VPS_HOST` | `191.215.55.62` |
| `VPS_USER` | SSH account that owns `/opt/zhrms/zhrms-cloud` and can use Docker |
| `VPS_SSH_PRIVATE_KEY` | Private key for that account |
| `VPS_KNOWN_HOSTS` | Verified SSH host-key line for the VPS |

Set the repository variable `DEPLOY_PATH` to `/opt/zhrms/zhrms-cloud`. If
required by release policy, configure the GitHub `production` environment to
require an additional approval.

## Tenant provisioning

Point the tenant hostname's DNS at the VPS, then provision it with its exact
hostname. The script serializes against deployment and backup operations,
creates the tenant's own Frappe site/database, installs the existing ERPNext,
India Payroll, HRMS, and Smart Attendance apps, and registers the hostname only
after provisioning succeeds:

```bash
production/scripts/provision-tenant.sh tenant.example.com
```

The routing authorization service reads the registry file on each request.
Only exact registered hostnames are authorized for HTTP routing and on-demand
TLS; unknown hosts remain denied even if a certificate was previously issued.

## SaaS portal and control plane

The public portal is served only for `LANDING_DOMAIN`; tenant hostnames continue
through the exact-host registry and Frappe's dynamic `$$host` routing. Configure
`SAAS_CONTROL_SITE` as the existing Frappe site that stores SaaS customer,
tenant, provisioning-job, and audit records. Set `SAAS_TENANT_DOMAIN` to the
domain suffix used for workspace hostnames, `SAAS_PUBLIC_URL` to the HTTPS
landing URL, `SAAS_CONTACT_EMAIL` to a monitored support address, and
`SAAS_SUPER_ADMIN_EMAILS` to a comma-separated allowlist of control-plane admin
accounts. The default trial is 15 days; `SAAS_DEFAULT_TRIAL_DAYS` accepts
durations from 1 to 90 days.

Each workspace must have a matching entry in `SAAS_FIREBASE_WEB_CONFIGS_JSON`
before provisioning. Entries contain only that workspace's public Firebase Web
App configuration and public VAPID key; never put service-account credentials
or other private keys in this setting. Firebase server credentials remain
limited to the existing notification workers. Customer verification and
provisioning mail require outgoing email to be configured on the control site.

The portal and provisioning worker use immutable commit tags. The dedicated
worker has no published port or Docker socket and shares the maintenance lock
with deployment, backup, and migration scripts. It receives database
provisioning credentials and can write the tenant registry; protect the VPS
and its Docker access accordingly. The admin interface supports manual trial
and subscription status changes; payment processing is not configured.

The control-plane and portal work is a foundation, not acceptance evidence for
a production SaaS launch. Company onboarding records, employee invitations and login, end-to-end
subscription enforcement, and complete two-tenant customer-journey acceptance
remain incomplete and require isolated runtime testing. Do not enable public
registration or deploy this feature until those checks have passed and a
reviewed release is approved.

## Persistent data, backups, and restore

Named Compose volumes persist MariaDB (`db-data`), Frappe site configuration
and employee files (`sites`), queued jobs (`redis-queue-data`), Restic local
repository data when configured (`restic-data`), and Caddy certificates
(`caddy-data`/`caddy-config`). Only the Redis cache is disposable.

The daily backup runs `bench backup --with-files` for every registered tenant,
encrypts each tenant's database and file archives with Restic, and applies a
7-daily/4-weekly/12-monthly retention policy per tenant path. A private
TSV manifest maps every registered tenant to its exact Restic snapshot ID.
Backup commands emit only snapshot IDs on stdout; diagnostics and manifest
locations go to stderr. After a successful remote upload, two recent local
Frappe backup sets are retained per tenant. Local backup files are sensitive
and are not encrypted; protect the Docker data volume and restrict VPS access.
Restic snapshots are encrypted using `RESTIC_PASSWORD`; store that password
separately from VPS and bucket credentials. The backup log is
`production/backup.log`.

Run a backup manually:

```bash
cd /opt/zhrms/zhrms-cloud
SITE_NAME=tenant.example.com production/scripts/backup.sh manual
```

List remote snapshot IDs (the command output includes per-tenant paths):

```bash
docker compose --env-file production/.env --project-directory production \
  -f production/compose.yml run --rm backup snapshots
```

Restore replaces one tenant's database and public/private files. Set
`SITE_NAME` to the exact registered tenant, verify the full 64-character
snapshot ID belongs to that tenant, and include the explicit `--confirm` flag:

```bash
cd /opt/zhrms/zhrms-cloud
SITE_NAME=tenant.example.com \
  production/scripts/restore.sh --snapshot <64-character-snapshot-id> --confirm
```

The script backs up the selected tenant first, verifies the snapshot contains
that tenant's backup path, restores into a separate named staging volume,
stops web/worker services, restores database and files, migrates, restarts
services, and checks HTTPS health. It leaves services stopped if restoration
fails. Deployment rollback uses the complete multi-tenant manifest instead
and does not run migrations against the restored prior-version databases.

For disaster recovery on a replacement VPS, check out the exact application
commit, restore the protected `.env`, tenant registry, and Restic password,
bring up the stack and create each site's configuration, then run the restore
command above for each tenant. Do
not remove an existing database volume while diagnosing a failed restore.

## Upgrade and rollback

Before migrating existing tenants, `deploy.sh` takes a deployment lock, enables
maintenance mode, stops frontend and application services, and records a
verified per-tenant Restic manifest. It runs migrations in deterministic
hostname order on the new immutable SHA image. If a migration or health check
fails, it stops application services, selects the previous immutable SHA
image, verifies every tenant snapshot against its exact backup path, and
restores every tenant before turning maintenance mode off or restarting any
application service.
Review logs with:

```bash
docker compose --env-file production/.env --project-directory production \
  -f production/compose.yml logs --tail=200
```

If automatic rollback reports an error, application services remain stopped.
Keep them stopped, retain the per-tenant recovery manifest and previous image
SHA, and investigate the reported failing tenant before attempting recovery.
Do not reset volumes as a recovery shortcut.

## Local development synchronization

From the repository root, apply the updated bind mounts without deleting the
existing MariaDB volume:

```bash
docker compose -f docker/docker-compose.yml up -d --force-recreate frappe
```

Changes made in this checkout are immediately visible inside the running
development container. Development ports 8000 and 9000 bind to `127.0.0.1`;
do not expose the development stack publicly. Never run `down -v` on this
development project.
