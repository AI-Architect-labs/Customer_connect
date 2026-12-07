"""Import an offline SQLite snapshot into a migrated, empty PostgreSQL database."""
import argparse
import os
import sqlite3
from pathlib import Path

from sqlalchemy import MetaData, Table, create_engine, func, inspect, select, text
from sqlalchemy.exc import SQLAlchemyError

from scripts.schema_v1 import business_tables, sessions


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
            if list(new.scalars(text("SELECT revision FROM cc_schema_version"))) != [1]:
                raise ValueError("Migrate the empty destination to revision 1 first")
            new.exec_driver_sql("LOCK TABLE users, vendors, products, orders, auth_sessions IN ACCESS EXCLUSIVE MODE")
            if any(new.scalar(select(func.count()).select_from(t)) for t in (*business_tables, sessions)):
                raise ValueError("Import destination must be empty")
            if not {t.name for t in business_tables} <= set(inspect(old).get_table_names()):
                raise ValueError("Source snapshot is missing business tables")
            counts = {}
            for dest in business_tables:
                legacy = Table(dest.name, MetaData(), autoload_with=old)
                required = {c.name for c in dest.columns} - {"request_key", "image_url"}
                if not required <= set(legacy.c.keys()) <= set(dest.c.keys()):
                    raise ValueError(f"Unrecognized columns in source {dest.name}")
                count = old.scalar(select(func.count()).select_from(legacy))
                for batch in old.execute(select(legacy)).mappings().partitions(250):
                    new.execute(dest.insert(), [dict(row) for row in batch])
                if count != new.scalar(select(func.count()).select_from(dest)):
                    raise ValueError(f"Row count mismatch for {dest.name}")
                # PostgreSQL sequence ownership and table names are fixed by migration 1.
                new.execute(text(f"SELECT setval(pg_get_serial_sequence('{dest.name}', 'id'), "
                                 f"COALESCE(MAX(id), 1), COUNT(*) > 0) FROM {dest.name}"))
                counts[dest.name] = count
            if new.scalar(text("SELECT count(*) FROM orders o JOIN products p ON p.id=o.product_id "
                               "WHERE p.vendor_id <> o.vendor_id")):
                raise ValueError("Order ownership check failed")
            return counts
    finally:
        source.dispose()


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
