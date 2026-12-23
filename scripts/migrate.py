"""Apply Customer Connect migrations to DATABASE_URL. Run from the repository root."""
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import Connection, Engine
from sqlalchemy.schema import CreateColumn

from scripts import schema_v2, schema_v3
from scripts.schema_v1 import business_tables, schema

LATEST = 3


def migrate(engine: Engine) -> None:
    if engine.dialect.name not in {"postgresql", "sqlite"}:
        raise ValueError("Only PostgreSQL and SQLite are supported")
    with engine.begin() as db:
        if db.dialect.name == "postgresql":
            db.execute(text("SELECT pg_advisory_xact_lock(324187002)"))
        else:
            # sqlite3 legacy transaction mode otherwise autocommits DDL.
            db.exec_driver_sql("BEGIN IMMEDIATE")
        db.execute(text("CREATE TABLE IF NOT EXISTS cc_schema_version (revision INTEGER PRIMARY KEY)"))
        versions = applied(db)
        if versions - set(range(1, LATEST + 1)):
            raise RuntimeError("Unknown schema revision; use the matching release")
        for revision, upgrade in ((1, upgrade_v1), (2, upgrade_v2), (3, upgrade_v3)):
            if revision not in versions:
                upgrade(db)
                db.execute(text("INSERT INTO cc_schema_version(revision) VALUES (:r)"), {"r": revision})


def applied(db: Connection) -> set[int]:
    return set(db.scalars(text("SELECT revision FROM cc_schema_version")))


def pending(engine: Engine) -> bool:
    """True when a populated database is older than this release."""
    with engine.connect() as db:
        tables = set(inspect(db).get_table_names())
        return bool(tables) and ("cc_schema_version" not in tables or LATEST not in applied(db))


def prepare_local(engine: Engine) -> None:
    """Create a fresh development database, and never alter an existing one implicitly."""
    if pending(engine):
        raise RuntimeError(
            "This database belongs to an earlier release. Stop the API and run: python -m scripts.migrate"
        )
    migrate(engine)


def snapshot_sqlite(engine: Engine) -> Path | None:
    """Copy an existing local SQLite file before upgrading it."""
    name = engine.url.database
    if engine.dialect.name != "sqlite" or not name or name == ":memory:" or not Path(name).is_file():
        return None
    if not pending(engine):
        return None
    source = Path(name).resolve()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    target = source.with_name(f"{source.stem}.before-r{LATEST}-{stamp}.db")
    if target.exists():
        raise RuntimeError("Backup file already exists; try again")
    reader = sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)
    writer = sqlite3.connect(target)
    try:
        reader.backup(writer)
    finally:
        writer.close()
        reader.close()
    return target


def upgrade_v3(db: Connection) -> None:
    if "media_files" in inspect(db).get_table_names():
        raise RuntimeError("Unexpected revision 3 table; restore an intact backup before migrating")
    schema_v3.media_files.create(db)


def upgrade_v2(db: Connection) -> None:
    inspector = inspect(db)
    if {"order_events", "feedback"} & set(inspector.get_table_names()):
        raise RuntimeError("Unexpected revision 2 tables; restore an intact backup before migrating")
    for table_name, names in schema_v2.added_columns.items():
        table = schema_v2.schema.tables[table_name]
        for name in names:
            column = str(CreateColumn(table.c[name]).compile(dialect=db.dialect))
            db.execute(text(f"ALTER TABLE {table_name} ADD COLUMN {column}"))
        for index in table.indexes:
            index.create(db, checkfirst=True)
    schema_v2.order_events.create(db)
    schema_v2.feedback.create(db)
    backfill_v2(db)


def backfill_v2(db: Connection) -> None:
    """Give earlier orders a name snapshot and the one timestamp that was really recorded."""
    db.execute(text("UPDATE orders SET product_name = "
                    "(SELECT p.name FROM products p WHERE p.id = orders.product_id) "
                    "WHERE product_name IS NULL"))
    db.execute(text("INSERT INTO order_events(order_id, status, actor, created_at) "
                    "SELECT o.id, 'initiated', 'customer', o.created_at FROM orders o "
                    "WHERE NOT EXISTS (SELECT 1 FROM order_events e WHERE e.order_id = o.id) ORDER BY o.id"))


def upgrade_v1(db: Connection) -> None:
    existing = set(inspect(db).get_table_names())
    expected = {t.name for t in business_tables}
    if existing & expected and not expected <= existing:
        raise RuntimeError("Incomplete legacy schema; restore an intact backup before migrating")
    unknown = existing - set(schema.tables) - {"cc_schema_version"}
    if unknown:
        raise RuntimeError("Unexpected tables; use a dedicated Customer Connect database")
    for table in schema.sorted_tables:
        if table.name not in existing:
            table.create(db)
            continue
        columns = {col["name"] for col in inspect(db).get_columns(table.name)}
        if table.name == "orders" and "request_key" not in columns:
            db.execute(text("ALTER TABLE orders ADD COLUMN request_key VARCHAR(64)"))
            columns.add("request_key")
        if table.name == "products" and "image_url" not in columns:
            db.execute(text("ALTER TABLE products ADD COLUMN image_url VARCHAR(500)"))
            columns.add("image_url")
        if set(table.columns.keys()) != columns:
            raise RuntimeError(f"Unrecognized columns in {table.name}; migration rolled back")
        if inspect(db).get_pk_constraint(table.name)["constrained_columns"] != [c.name for c in table.primary_key]:
            raise RuntimeError(f"Unrecognized primary key in {table.name}")
        foreign_keys = {
            (tuple(fk["constrained_columns"]), fk["referred_table"], tuple(fk["referred_columns"]))
            for fk in inspect(db).get_foreign_keys(table.name)
        }
        for fk in table.foreign_keys:
            if ((fk.parent.name,), fk.column.table.name, (fk.column.name,)) not in foreign_keys:
                raise RuntimeError(f"Missing legacy foreign key in {table.name}")
        for index in table.indexes:
            index.create(db, checkfirst=True)
        indexes = {i["name"]: i for i in inspect(db).get_indexes(table.name)}
        for expected_index in table.indexes:
            actual = indexes[expected_index.name]
            if (list(expected_index.columns.keys()) != actual["column_names"]
                    or bool(expected_index.unique) != bool(actual["unique"])):
                raise RuntimeError(f"Unexpected index definition in {table.name}")
    if db.dialect.name == "sqlite" and db.exec_driver_sql("PRAGMA foreign_key_check").first():
        raise RuntimeError("Legacy foreign key integrity check failed")
    invalid_orders = db.scalar(text(
        "SELECT COUNT(*) FROM orders o JOIN products p ON p.id = o.product_id "
        "WHERE o.vendor_id <> p.vendor_id"
    ))
    if invalid_orders:
        raise RuntimeError("Legacy order ownership is inconsistent; review a copy before migrating")


if __name__ == "__main__":
    from dotenv import load_dotenv

    load_dotenv()
    target = create_engine(os.getenv("DATABASE_URL", "sqlite:///./customer_connect.db"), hide_parameters=True)
    saved = snapshot_sqlite(target)
    if saved:
        print(f"Saved a copy of the existing database as {saved.name}")
    migrate(target)
    print(f"Customer Connect schema revision {LATEST} is ready.")
