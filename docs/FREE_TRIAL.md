# One-month trial

A small invited trial runs on Render (app) and Neon (PostgreSQL). It uses one container, `infra/docker/trial.Dockerfile`, which runs the web pages and API together. The self-hosted stack in [operations](OPERATIONS.md) remains the production design.

## Why these two services

Checked against provider documentation on 23 December 2026. Recheck before relying on them.

| Service | Free limits that matter | Effect |
|---|---|---|
| [Render web service](https://render.com/docs/free) | 512 MB, 0.1 CPU, sleeps after 15 idle minutes, erases local files on restart, 750 hours a month | First visit after a quiet period waits over a minute. Photos are stored in the database instead of on disk. |
| [Neon PostgreSQL](https://neon.com/docs/introduction/plans) | 1 GB storage, 100 compute hours and 5 GB transfer a month, sleeps after 5 idle minutes, 6 hours of history | Enough for a small trial. No time limit on the plan. |

Render's own free PostgreSQL expires 30 days after creation, so it does not leave room for a one-month trial. Render's paid instance costs $7 a month, does not sleep, and keeps the same address and data. To use it, change `plan: free` to `plan: 0.5c-512mb` in `render.yaml`, after the owner approves the cost.

## Set up

1. Create a Neon project in the Singapore region. Copy its connection string.
2. Sign in to [Render](https://dashboard.render.com/), choose **New > Blueprint**, connect GitHub and pick this repository from the list. Do not paste the repository's public address or use a deploy link: Render never deploys updates automatically for those.
3. Paste the connection string into `DATABASE_URL` and apply. Render generates the signing key.

`main` deploys automatically after GitHub checks pass, provided the Render service is connected through a GitHub account. Otherwise use **Manual Deploy > Deploy latest commit**. Never commit or share the connection string: it gives full access to customer data.

## Look after it

Run operator tools on a trusted computer from the repository root. Paste the connection string when asked, so it stays out of command history.

```powershell
$secret = Read-Host "Neon connection string" -AsSecureString
$env:DATABASE_URL = [Net.NetworkCredential]::new("", $secret).Password -replace "^postgresql://", "postgresql+psycopg://"
.\.venv\Scripts\python -m scripts.feedback list --status new
.\.venv\Scripts\python -m scripts.vendor_password --id 42 --slug example-store
Remove-Item Env:DATABASE_URL
```

Take a backup at least weekly, because the free plan keeps only 6 hours of history. In the same window, before removing the variable:

```powershell
$env:PGURL = $env:DATABASE_URL -replace "\+psycopg", ""
docker run --rm -e PGURL -v "${PWD}\backups:/backup" postgres:18-alpine sh -c 'pg_dump -Fc "$PGURL" -f /backup/trial.dump'
```

`backups/` is ignored by Git. The dump contains customer details, so keep it private and rename it to keep earlier copies.

## Limits of the trial

- Anyone with the address can open the site and register a store. Search engines are asked not to list it.
- Tell testers that names, phone numbers and addresses they enter are real data, and agree when it will be deleted.
- Each store can keep 200 photos. Rate limits reset when the app restarts.
- When the trial ends, take a final backup, then delete the Render service and Neon project.
