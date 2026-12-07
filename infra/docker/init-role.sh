#!/bin/sh
# Runs only when PostgreSQL initializes a fresh volume.
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<'SQL'
\getenv role_password APP_DB_PASSWORD
CREATE ROLE customer_connect LOGIN PASSWORD :'role_password' NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION;
ALTER DATABASE customer_connect OWNER TO customer_connect;
ALTER SCHEMA public OWNER TO customer_connect;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
SQL
