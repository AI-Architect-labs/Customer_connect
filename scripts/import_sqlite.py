"""Import an offline SQLite snapshot into a migrated, empty PostgreSQL database."""
import argparse
import os
import sqlite3
from pathlib import Path

from sqlalchemy import MetaData, Table, create_engine, func, inspect, select, text
from sqlalchemy.exc import SQLAlchemyError

from scripts import schema_v1
from scripts.migrate import LATEST, applied, backfill_v2
from scripts.schema_v2 import business_tables, sessions

# Columns and tables that older snapshots may legitimately lack.
ORIGINAL = {t.name: {c.name for c in t.columns} - {"request_key", "image_url"} for t in schema_v1.business_tables}


def transfer(source_path, target):
    if target.dialect.name != "postgresql":
        raise ValueError("The import destination must be PostgreSQL")
    source_path = Path(source_path).resolve(strict=True)
    source = create_engine("sqlite://", creator=lambda: sqlite3.connect(source_path.as_uri() + "?mode=ro", uri=True))
    try:
        with source.connect() as old, target.begin() as new:
            old.exec_driver_sql("BEGIN")
            if old.exec_driver_sql("PRAGMA integrity_check").scalars().all() != ["ok"]:
                raise ValueError("SQLite integrity check failed")
            if old.exec_driver_sql("PRAGMA foreign_key_check").first():
                raise ValueError("SQLite references are incomplete")
            if LATEST not in applied(new):
                raise ValueError(f"Migrate the empty destination to revision {LATEST} first")
            names = ", ".join(t.name for t in (*business_tables, sessions))
            new.exec_driver_sql(f"LOCK TABLE {names} IN ACCESS EXCLUSIVE MODE")
            if any(new.scalar(select(func.count()).select_from(t)) for t in (*business_tables, sessions)):
                raise ValueError("Import destination must be empty")
            available = set(inspect(old).get_table_names())
            if not set(ORIGINAL) <= available:
                raise ValueError("Source snapshot is missing business tables")
            counts = {}
            for dest in business_tables:
                if dest.name not in available:
                    continue
                legacy = Table(dest.name, MetaData(), autoload_with=old)
                required = ORIGINAL.get(dest.name, set(dest.c.keys()))
                if not required <= set(legacy.c.keys()) <= set(dest.c.keys()):
                    raise ValueError(f"Unrecognized columns in source {dest.name}")
                count = old.scalar(select(func.count()).select_from(legacy))
                for batch in old.execute(select(legacy)).mappings().partitions(250):
                    new.execute(dest.insert(), [dict(row) for row in batch])
                if count != new.scalar(select(func.count()).select_from(dest)):
                    raise ValueError(f"Row count mismatch for {dest.name}")
                reset_sequence(new, dest.name)
                counts[dest.name] = count
            backfill_v2(new)
            reset_sequence(new, "order_events")
            if new.scalar(text("SELECT count(*) FROM orders o JOIN products p ON p.id=o.product_id "
                               "WHERE p.vendor_id <> o.vendor_id")):
                raise ValueError("Order ownership check failed")
            return counts
    finally:
        source.dispose()


def reset_sequence(db, name):
    # Table names come from the frozen schema, never from the snapshot.
    db.execute(text(f"SELECT setval(pg_get_serial_sequence('{name}', 'id'), "
                    f"COALESCE(MAX(id), 1), COUNT(*) > 0) FROM {name}"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    args = parser.parse_args()
    # Connection and statement values can contain credentials or customer data.
    try:
        counts = transfer(args.snapshot, create_engine(os.environ["DATABASE_URL"], hide_parameters=True))
    except (SQLAlchemyError, ValueError, OSError, KeyError) as error:
        parser.exit(1, f"Import aborted ({type(error).__name__}). Check the snapshot, schema and destination.\n")
    for table_name, row_count in counts.items():
        print(f"{table_name}: {row_count} rows")
