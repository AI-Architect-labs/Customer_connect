# Docker Infrastructure

The root `docker-compose.yml` runs a loopback-only local PostgreSQL service. The full release uses `compose.production.yml` and `python -m scripts.release`. See [operations](../../docs/OPERATIONS.md) for configuration, startup, backups and recovery.
