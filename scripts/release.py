"""Single-host Compose deployment and coordinated database/media recovery."""
import argparse
import contextlib
import hashlib
import os
import re
import subprocess
import tarfile
import tempfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
FILES = ("database.dump", "media.tar.gz")


class Stack:
    def __init__(self, env_file: Path, project: str):
        self.command = ["docker", "compose", "--env-file", str(env_file.resolve()),
                        "-p", project, "-f", str(ROOT / "compose.production.yml")]
        reserved = {"DOMAIN", "JWT_SECRET", "POSTGRES_PASSWORD", "PG_ADMIN_PASSWORD", "RELEASE",
                    "EDGE_BIND", "HTTP_PORT", "HTTPS_PORT", "SITE_ADDRESS"}
        self.env = {k: v for k, v in os.environ.items() if k not in reserved}

    def run(self, *args, **kwargs):
        return subprocess.run([*self.command, *args], check=True, cwd=ROOT, env=self.env, **kwargs)

    def running(self, name):
        return bool(self.run("ps", "--status", "running", "-q", name, capture_output=True).stdout.strip())

    def psql(self, sql):
        result = self.run("exec", "-T", "postgres", "psql", "-XAt", "-U", "customer_connect",
                          "-d", "customer_connect", "-v", "ON_ERROR_STOP=1", "-c", sql, capture_output=True)
        return result.stdout.strip()

    def media(self, *args, **kwargs):
        return self.run("run", "--rm", "-T", "--no-deps", "api", *args, **kwargs)

    def resume_api(self):
        self.run("up", "-d", "--wait", "--no-deps", "--no-build", "--no-recreate", "api")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


@contextlib.contextmanager
def exclusive(project):
    # File lock released by the kernel even after an interrupted deploy.
    owner = os.getuid() if hasattr(os, "getuid") else "user"
    path = Path(tempfile.gettempdir()) / f"customer-connect-{owner}-{project}.lock"
    with path.open("a+") as handle:
        if os.name == "nt":
            import msvcrt

            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def backup(stack, dest):
    if dest.exists():
        raise ValueError("Choose a new backup directory")
    dest.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    was_running = stack.running("api")
    if was_running:
        stack.run("stop", "api")
    try:
        with tempfile.TemporaryDirectory(dir=dest.parent) as scratch:
            temp = Path(scratch)
            with (temp / FILES[0]).open("xb") as stream:
                stack.run("exec", "-T", "postgres", "pg_dump", "-Fc", "-U", "customer_connect",
                          "-d", "customer_connect", stdout=stream)
            with (temp / FILES[1]).open("xb") as stream:
                stack.media("tar", "-czf", "-", "-C", "/app/data/uploads", ".", stdout=stream)
            (temp / "SHA256SUMS").write_text(
                "".join(f"{digest(temp / name)}  {name}\n" for name in FILES), encoding="ascii")
            Path(scratch).rename(dest)
    finally:
        if was_running:
            stack.resume_api()


def validate_snapshot(source):
    expected = (source / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    if expected != [f"{digest(source / name)}  {name}" for name in FILES]:
        raise ValueError("Backup checksum mismatch")
    with tarfile.open(source / FILES[1], "r:gz") as archive:
        for entry in archive:
            path = PurePosixPath(entry.name)
            if path.is_absolute() or ".." in path.parts or not (entry.isfile() or entry.isdir()):
                raise ValueError("Unexpected entry in media archive")


def restore(stack, source):
    validate_snapshot(source)
    if stack.running("api") or stack.running("caddy") or stack.running("web"):
        raise ValueError("Restore requires an isolated, offline project")
    stack.run("up", "-d", "--wait", "postgres")
    if stack.psql("SELECT count(*) FROM pg_tables WHERE schemaname NOT IN ('pg_catalog','information_schema')") != b"0":
        raise ValueError("Restore target database already contains tables")
    listing = stack.media("find", "/app/data/uploads", "-mindepth", "1", "-print", "-quit", capture_output=True)
    if listing.stdout.strip():
        raise ValueError("Restore target media volume already contains files")
    with (source / FILES[0]).open("rb") as stream:
        stack.run("exec", "-T", "postgres", "pg_restore", "--single-transaction", "--exit-on-error",
                  "--no-owner", "--no-privileges", "-U", "customer_connect", "-d", "customer_connect", stdin=stream)
    with (source / FILES[1]).open("rb") as stream:
        stack.media("tar", "-xzf", "-", "--no-same-owner", "--no-same-permissions",
                    "-C", "/app/data/uploads", stdin=stream)
    stack.run("run", "--rm", "-T", "--no-deps", "migrate")


def deploy(stack, backup_path, rollback=False):
    stack.run("config", "--quiet")
    images = [line for line in stack.run("config", "--images", capture_output=True, text=True).stdout.splitlines()
              if line.startswith(("customer-connect-api:", "customer-connect-web:"))]
    if len(set(images)) != 2:
        raise ValueError("Expected one API and one web release image")
    for image in set(images):
        exists = subprocess.run(["docker", "image", "inspect", image], capture_output=True, check=False).returncode == 0
        if rollback and not exists:
            raise ValueError("Required rollback image is missing; retrieve the retained release image first")
        if not rollback and exists:
            raise ValueError("Release tag already exists; choose a new immutable tag or reuse it with rollback")
    if not rollback:
        stack.run("build", "api", "web")
    stack.run("up", "-d", "--wait", "postgres")
    if stack.running("postgres"):
        # Quiesce the only writer through the snapshot and migration.
        has_tables = stack.psql("SELECT to_regclass('public.users') IS NOT NULL") == b"t"
        if has_tables and not backup_path:
            raise ValueError("Supply --backup NEW_PATH for an existing installation")
        if has_tables:
            if backup_path.exists():
                raise ValueError("Backup path already exists")
            was_running = stack.running("api")
            stack.run("stop", "api")
            try:
                backup(stack, backup_path)
            except Exception:
                if was_running:
                    stack.resume_api()
                raise
    stack.run("run", "--no-deps", "-T", "--rm", "migrate")
    # One-off migration completed successfully. Start only serving processes.
    for service in ("api", "web", "caddy"):
        stack.run("up", "-d", "--wait", "--no-build", "--no-deps", service)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--env-file", type=Path, required=True)
    parser.add_argument("--project", default="customer-connect")
    commands = parser.add_subparsers(dest="command", required=True)
    for cmd in ("deploy", "rollback"):
        commands.add_parser(cmd).add_argument("--backup", type=Path)
    for cmd in ("backup", "restore"):
        commands.add_parser(cmd).add_argument("directory", type=Path)
    args = parser.parse_args()
    if not re.fullmatch("[a-z0-9][a-z0-9_-]*", args.project):
        parser.error("Invalid Compose project name")
    os.umask(0o077)
    stack = Stack(args.env_file, args.project)
    with exclusive(args.project):
        if args.command == "backup":
            backup(stack, args.directory)
        elif args.command == "restore":
            restore(stack, args.directory)
        else:
            deploy(stack, args.backup, args.command == "rollback")


if __name__ == "__main__":
    main()
