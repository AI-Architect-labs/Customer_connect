"""Run the web app and API together in one container on a free host. See docs/FREE_TRIAL.md."""
import os
import signal
import subprocess
import sys
import time
from urllib.parse import urlsplit, urlunsplit


def database_url(value: str) -> str:
    """Accept the connection string a provider displays and return the driver form."""
    parts = urlsplit(value.strip().strip("'\""))
    if parts.scheme not in {"postgres", "postgresql", "postgresql+psycopg"} or not parts.hostname:
        raise ValueError("DATABASE_URL must be a postgresql:// connection string")
    # Neon shows its pooled address first. One small service needs the direct one.
    host = parts.netloc.replace("-pooler.", ".") if parts.hostname.endswith(".neon.tech") else parts.netloc
    return urlunsplit(("postgresql+psycopg", host, parts.path, parts.query, ""))


def site_origins(environ) -> list[str]:
    """Addresses where vendors can sign in, main one first. The host's own address always keeps working."""
    domain = environ.get("SHOP_DOMAIN", "").strip().lower()
    found = [environ.get("PUBLIC_ORIGIN"), domain and f"https://{domain}", environ.get("RENDER_EXTERNAL_URL")]
    return list(dict.fromkeys(value.rstrip("/") for value in found if value)) or [""]


def main() -> int:
    try:
        url = database_url(os.environ.get("DATABASE_URL", ""))
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    origins = site_origins(os.environ)
    env = {**os.environ, "ENVIRONMENT": "production", "DATABASE_URL": url, "PUBLIC_API_ORIGIN": origins[0],
           "CORS_ORIGINS": ",".join(origins), "MEDIA_STORAGE": "database", "ACCESS_TOKEN_EXPIRE_MINUTES": "1440"}
    subprocess.run([sys.executable, "-m", "scripts.migrate"], env=env, check=True)
    # The page server never needs database or signing credentials.
    web_env = {name: value for name, value in os.environ.items() if name not in {"DATABASE_URL", "JWT_SECRET"}}
    children = [
        subprocess.Popen([sys.executable, "-m", "uvicorn", "apps.backend.app.main:app", "--host", "127.0.0.1",
                          "--port", "8000", "--workers", "1", "--no-access-log"], env=env),
        subprocess.Popen(["node", "--max-old-space-size=192", "server.js"], cwd="/web",
                         env={**web_env, "HOSTNAME": "0.0.0.0", "PORT": os.environ.get("PORT", "10000"),
                              "API_INTERNAL_ORIGIN": "http://127.0.0.1:8000"}),
    ]

    def stop(*_):
        for child in children:
            child.terminate()

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    # If either process ends, stop both so the host restarts the service.
    while all(child.poll() is None for child in children):
        time.sleep(1)
    stop()
    return max(abs(child.wait()) for child in children)


if __name__ == "__main__":
    raise SystemExit(main())
