# Docker infrastructure — Folder Spec

## Purpose
The API and standalone web Dockerfiles build non-root Linux images. `runtime.lock` pins the Python runtime independently of test tools. `Caddyfile` routes the public origin. PostgreSQL executes `init-role.sh` only at volume creation to separate its administrator and application roles.

## Knowledge-transfer rule
Update this file whenever this folder gains or loses a responsibility, a key dependency, or an important operational assumption.

Caddy sends HSTS and basic headers. Next.js sends the Content Security Policy for pages.
`trial.Dockerfile` runs web and API in one small container for the invited trial. `render.yaml` at the root configures it.
