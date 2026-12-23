# Customer Connect operations

## Deployment topology

The initial release fits one Linux VPS with Docker Engine, Compose v2 and Python 3.11 or later. Caddy accepts HTTP and HTTPS. Only its ports are published. The Next.js server renders pages, FastAPI handles API and media traffic, and PostgreSQL 16 stores relational data. Run one API worker while throttling is process-local. The Compose network is a trusted boundary. Uvicorn accepts forwarded client addresses from its peers. Keep unrelated containers off this network and keep the API port private.

```mermaid
flowchart LR
    Browser -->|HTTPS| Caddy
    Caddy -->|pages| Web[Next.js]
    Caddy -->|API and product media| API[FastAPI]
    Web -->|server reads| API
    API --> PG[(PostgreSQL)]
    API --> Media[(Upload volume)]
    Backup[Backup job] --> PG
    Backup --> Media
    Backup --> Vault[Private snapshot directory]
```

## Configure the host

1. Obtain the owner's approval for public launch, the domain, and any paid host. Point the domain's A record at the host. Add an AAAA record only if IPv6 routing works.
2. Install a maintained Linux distribution, Docker Engine with the Compose plugin, Git and Python. Configure key-based SSH and available OS security updates. Permit administrative SSH from the operator's network and inbound TCP 80/443 for the approved launch. Enforce perimeter firewall rules for Docker-published ports. Reserve disk space for PostgreSQL, images, media, and a temporary full backup. Monitor actual usage.
3. Check out the reviewed release into `/opt/customer-connect`. Preserve the checkout, image tags and environment file used by each release. Root or Docker access provides access to customer records and secrets. Limit both to trusted operators.
4. In the project root, prepare the private configuration.

```sh
sudo install -d -m 700 /etc/customer-connect /var/backups/customer-connect
sudo install -m 600 .env.production.example /etc/customer-connect/runtime.env
sudoedit /etc/customer-connect/runtime.env
```

Set `DOMAIN` to the bare public hostname and `RELEASE` to a unique tag such as the new commit SHA. Generate **three distinct** high-entropy hexadecimal values in your password manager for `POSTGRES_PASSWORD`, `PG_ADMIN_PASSWORD`, and `JWT_SECRET`. The application password is interpolated into the database URL. Use hexadecimal to avoid URL escaping. Keep the runtime file and a recovery copy in restricted storage. Changing the PostgreSQL password on an existing volume requires changing the role password in PostgreSQL as well as the private configuration. A signing-key rotation invalidates existing logins.

The example binds Caddy to loopback. For a private rehearsal, use the synthetic stack command below. For approved public service, set `EDGE_BIND=0.0.0.0` and leave `SITE_ADDRESS` unset. Caddy manages certificates for `DOMAIN` and saves its state in named volumes. Configure IPv6 publishing independently if advertising AAAA.

## Deploy and monitor

```sh
cd /opt/customer-connect
CFG=/etc/customer-connect/runtime.env
python3 -m scripts.release --env-file "$CFG" deploy
docker compose --env-file "$CFG" -p customer-connect -f compose.production.yml ps
```

Use the same Linux account and Compose project name for every operation. On an established deployment, use a **new release tag** and a **new backup directory**. The script builds before the maintenance window, then stops writes, snapshots the database and media, migrates, and starts containers in readiness order.

```sh
python3 -m scripts.release --env-file "$CFG" deploy --backup "/var/backups/customer-connect/pre-$(date -u +%Y%m%dT%H%M%SZ)"
```

Check `https://<domain>/api/v1/health` for liveness and `/api/v1/ready` for database/schema readiness. Open the marketplace and a known storefront. Exercise register, upload and ordering on a private staging instance using synthetic identities. A generated WhatsApp URL can be inspected without sending a message. Do not use `docker compose config` in recorded output because it resolves credentials. Use `config --quiet` to validate safely.

```sh
docker compose --env-file "$CFG" -p customer-connect -f compose.production.yml logs --tail 100 api web caddy
docker system df
df -h
```

API logs contain route, status and duration. Docker caps each service's logs at three 10 MB files. Alert on repeated readiness failures, rising error rates, disk pressure and backup age. Compose restarts crashed long-running services. Health-check failure alone does not restart a running container. Inspect database connectivity, free disk space and release compatibility before restarting. `docker compose down` stops the stack while keeping named volumes. Never use volume removal on an installation that holds business data.

## Migrations and imports

`python -m scripts.migrate` reads the root `.env` or process `DATABASE_URL`. Revision 1 can create a new schema or adopt the original four-table schema. Revision 2 adds tracking, service and feedback columns and tables without changing existing values. Revision 3 adds an empty table for optional photo storage in the database. The additive upgrade adds session storage, an optional order retry key and indexes. A SQLite write lock or PostgreSQL advisory lock serializes migrations. Schema changes and the version marker commit in one transaction. Unexpected columns/tables, incomplete references, and cross-store order links abort adoption. Future schema changes must add a new revision while retaining the frozen earlier schemas. For a local SQLite file the command first saves a copy named `<database>.before-r3-<time>.db` beside it. The API refuses to start on an older schema. Run migrations before every application startup against existing data.

For a legacy SQLite installation, stop all writers. Use Python's SQLite backup API to create a **new offline file** at a protected path and make a separate private copy of its `data/uploads` directory. Keep both together and test on a copy first. Open SQLite source files in read-only mode. Example with fresh paths:

```python
from pathlib import Path
import sqlite3

source = Path("/private/legacy/customer_connect.db").resolve(strict=True)
target = Path("/private/staging/offline.db")
with target.open("xb"):
    pass
reader = sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)
writer = sqlite3.connect(target)
try:
    reader.backup(writer)
finally:
    writer.close()
    reader.close()
```

Use a **fresh isolated Compose project** and keep the destination API offline. The import process needs read access to the snapshot inside its container. Grant only its UID 10001 access on a protected staging filesystem. For the media copy supply the directory containing `products/`; import media only from the trusted installation.

```sh
dc() { docker compose --env-file "$CFG" -p cc-import -f compose.production.yml "$@"; }
dc build api
dc up -d --wait postgres
dc run --rm --no-deps migrate
dc run --rm --no-deps -v /private/staging/offline.db:/staging/offline.db:ro api python -m scripts.import_sqlite /staging/offline.db
dc run --rm --no-deps -v /private/staging/uploads:/staging/uploads:ro api sh -ec 'test -z "$(ls -A /app/data/uploads)" && cp -R /staging/uploads/. /app/data/uploads/'
```

The import accepts snapshots from the original version, revision 1 or revision 2. It copies users, vendors, products, orders, history and feedback in dependency order, preserves numeric IDs, prices and timestamps, checks row counts and ownership, and resets generated ID sequences. Vendor sessions require a fresh login. A non-empty destination is rejected. Compare counts and sampled storefront, image and order records with the offline snapshot before any approved cutover. Record the project name so subsequent backup and deployment operations use its volumes.

## Backup and recovery

```sh
python3 -m scripts.release --env-file "$CFG" backup "/var/backups/customer-connect/$(date -u +%Y%m%dT%H%M%SZ)"
```

The backup temporarily stops the API, takes a custom-format PostgreSQL dump, archives the entire media volume, hashes both and atomically publishes the completed directory. This assumes the API is the only business-data writer. Prevent administrator writes during backups. The API resumes after the attempt. Snapshots contain customer information. Encrypt the backup filesystem and replicate complete snapshots and private configuration to separate operator-controlled storage. Restrict read access. Set retention and deletion periods with the owner. The supplied job creates snapshots and leaves deletion to the selected policy. Protect Caddy's certificate volume separately if key continuity is required. Caddy can obtain certificates again on a replacement host with correct DNS.

To enable nightly snapshots on the VPS after verifying storage capacity and permissions:

```sh
sudo install -m 644 infra/systemd/customer-connect-backup.* /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now customer-connect-backup.timer
systemctl list-timers customer-connect-backup.timer
journalctl -u customer-connect-backup.service
```

Schedule regular restore drills and configure failure notifications for the timer in the operator's monitoring system. A daily backup can lose up to a day of changes, or more following a failed job. Recovery time depends on the size of the database and media.

For recovery, keep the live project intact. Choose a new project name, use a matching release checkout and local API image, and supply the private configuration for the recovery project. Set separate loopback ports before bringing up recovered services.

```sh
python3 -m scripts.release --env-file /etc/customer-connect/recovery.env --project cc-recovery restore /var/backups/customer-connect/SNAPSHOT
```

Restore verifies both digests, validates archive paths and types, checks the destination database/media are empty, restores PostgreSQL in one transaction, extracts as the app user and runs migrations. A failed restore can leave the new target partly populated. Retain it for diagnosis and retry in a fresh project. Check key row counts, media files, readiness and sample workflows before switching traffic. Bring the recovered project online with its matching images using the rollback command below and a fresh backup path.

## Rollback

Retain previous code, exact images, Compose and Caddy configuration, private environment settings and the pre-deploy snapshot. Keep `DOMAIN`, Compose project name and data-volume names consistent. Restore the **previous release's configuration and image tag** in a protected environment file and run from its checkout:

```sh
python3 -m scripts.release --env-file /etc/customer-connect/previous.env rollback --backup "/var/backups/customer-connect/before-rollback-$(date -u +%Y%m%dT%H%M%SZ)"
```

This reuses retained images, runs the selected release's migration compatibility check and restarts the application in readiness order. A destructive schema downgrade requires a separate restoration and an explicit cutover decision. If a release rejects a newer schema, recover into fresh volumes using its pre-deploy snapshot. Inventory writes received since that snapshot and agree how to reconcile them before replacing the active installation. A failed migration or failed service start can leave the API offline. The operator can inspect sanitized logs and use the retained images or recovery process.

**Revision 1 to 2:** a revision 1 release rejects a revision 2 database, so image rollback alone is not enough. Restore the pre-deploy snapshot into fresh volumes with the earlier release. No production installation exists yet, so the first public deployment starts at revision 3. The same rule applies to any later revision.

## Daily operator tasks

Run operator tools inside the released API image:

```sh
ops() { docker compose --env-file "$CFG" -p customer-connect -f compose.production.yml run --rm --no-deps api python -m "$@"; }
ops scripts.feedback list --status new
ops scripts.feedback mark --id 12 --status reviewed
ops scripts.feedback delete --id 12 --confirm
ops scripts.vendor_password --id 42 --slug example-store
ops scripts.vendor_visibility suspend --id 42 --slug example-store
```

Feedback output and temporary passwords are private. Do not record them in shared logs. Verify a vendor through a known contact before resetting a password.

## Private rehearsal

From a source checkout with Docker Engine running and project Python test dependencies installed. The Windows rehearsal stages source files in the local temporary directory so Docker can archive checkouts held in OneDrive.

```sh
python -m pytest -q tests/test_migrations.py
python -m scripts.rehearse
```

The rehearsal creates uniquely named disposable projects and loopback-only ports, builds both images, imports synthetic legacy data, confirms ID continuity, requests public routes, upgrades a revision 1 PostgreSQL database, sends eight simultaneous copies of one order, races a cancellation against a confirmation, follows an order to delivery, resets a vendor password, confirms that tokens and phone numbers stay out of logs, backs up and restores database and media, and rejects a second restore into populated storage. It deploys a second release, rolls back, compares the restored image IDs and checks the order records. It removes its disposable stacks, release images and volumes afterward. A Linux runner runs the same command in CI. Public DNS, certificate issuance, hardware capacity, monitoring delivery and off-host backup replication require verification on the chosen host.
