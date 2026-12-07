"""Apply Customer Connect migrations to DATABASE_URL. Run from the repository root."""
import os

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import Connection, Engine

from scripts.schema_v1 import business_tables, schema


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
        versions = set(db.scalars(text("SELECT revision FROM cc_schema_version")))
        if versions - {1}:
            raise RuntimeError("Unknown schema revision; use the matching release")
        if 1 not in versions:
            upgrade_v1(db)
            db.execute(text("INSERT INTO cc_schema_version(revision) VALUES (1)"))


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
    migrate(create_engine(os.getenv("DATABASE_URL", "sqlite:///./customer_connect.db"), hide_parameters=True))
    print("Customer Connect schema revision 1 is ready.")
