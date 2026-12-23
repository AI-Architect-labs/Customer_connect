from pathlib import Path

import pytest
from sqlalchemy import create_engine, inspect, text

from scripts import schema_v1
from scripts.migrate import migrate, prepare_local, snapshot_sqlite
from scripts.release import validate_snapshot
from scripts.schema_v3 import schema


def make_legacy(path: Path):
    engine = create_engine(f"sqlite:///{path.as_posix()}")
    schema_v1.schema.create_all(engine)
    with engine.begin() as db:
        db.exec_driver_sql("DROP TABLE auth_sessions")
        db.exec_driver_sql("DROP INDEX ix_orders_request_key")
        db.exec_driver_sql("ALTER TABLE orders DROP COLUMN request_key")
        db.exec_driver_sql("DROP INDEX ix_products_vendor_active_id")
        db.exec_driver_sql("INSERT INTO users(id,email,password_hash,role,is_active) VALUES "
                           "(7,'fixture@example.test','fixture-disabled','vendor',1)")
        db.exec_driver_sql("INSERT INTO vendors(id,owner_user_id,business_name,business_type,slug,whatsapp_number,is_active) "
                           "VALUES (11,7,'QA Shop','Books','qa-shop','0000000000',1)")
        db.exec_driver_sql("INSERT INTO products(id,vendor_id,name,selling_price,stock_status,is_active) "
                           "VALUES (13,11,'Fixture book',24.25,'in_stock',1)")
        db.exec_driver_sql("INSERT INTO orders(id,vendor_id,product_id,customer_name,customer_phone,quantity,unit_price,total_price,status) "
                           "VALUES (17,11,13,'Fixture','0000000000',2,24.25,48.50,'initiated')")
    return engine


def test_migrate_legacy_and_retry(tmp_path):
    engine = make_legacy(tmp_path / "legacy.db")
    migrate(engine)
    migrate(engine)
    with engine.connect() as db:
        assert set(db.scalars(text("SELECT revision FROM cc_schema_version"))) == {1, 2, 3}
        assert db.execute(text("SELECT id, total_price, request_key FROM orders")).one() == (17, 48.5, None)
        assert "auth_sessions" in inspect(db).get_table_names()
        assert any(i["name"] == "ix_products_vendor_active_id" for i in inspect(db).get_indexes("products"))
    engine.dispose()


def test_reject_unknown_revision(tmp_path):
    engine = create_engine("sqlite://")
    migrate(engine)
    with engine.begin() as db:
        db.exec_driver_sql("INSERT INTO cc_schema_version VALUES (99)")
    with pytest.raises(RuntimeError, match="Unknown schema revision"):
        migrate(engine)


def test_reject_mixed_legacy_ownership_without_partial_ddl(tmp_path):
    engine = make_legacy(tmp_path / "inconsistent.db")
    with engine.begin() as db:
        db.exec_driver_sql("UPDATE orders SET vendor_id=99")
    with pytest.raises(RuntimeError, match="integrity"):
        migrate(engine)
    with engine.connect() as db:
        assert set(inspect(db).get_table_names()) == {"users", "vendors", "products", "orders"}
        assert "request_key" not in [col["name"] for col in inspect(db).get_columns("orders")]
    engine.dispose()


def test_refuse_corrupted_backup(tmp_path):
    for file in ["database.dump", "media.tar.gz", "SHA256SUMS"]:
        (tmp_path / file).write_bytes(b"invalid")
    with pytest.raises(ValueError, match="checksum"):
        validate_snapshot(tmp_path)


def test_migrated_database_matches_application_models():
    from apps.backend.app import models  # noqa: F401
    from apps.backend.app.db.base import Base

    assert set(Base.metadata.tables) == set(schema.tables)
    for name, model in Base.metadata.tables.items():
        def columns(table):
            return {(c.name, str(c.type), c.nullable, c.primary_key) for c in table.columns}

        def indexes(table):
            return {(i.name, tuple(i.columns.keys()), i.unique) for i in table.indexes}

        assert columns(model) == columns(schema.tables[name]), name
        assert indexes(model) == indexes(schema.tables[name]), name


def test_revision_2_keeps_orders_and_adds_tracking_history(tmp_path):
    engine = make_legacy(tmp_path / "history.db")
    with engine.begin() as db:
        db.exec_driver_sql("UPDATE orders SET status='packed'")
        before = db.execute(text("SELECT status, unit_price, total_price, created_at FROM orders")).one()
    migrate(engine)
    with engine.connect() as db:
        after = db.execute(text("SELECT status, unit_price, total_price, created_at FROM orders")).one()
        assert after == before
        assert db.execute(text("SELECT kind, product_name, tracking_digest FROM orders")).one() == (
            "product", "Fixture book", None)
        event = db.execute(text("SELECT order_id, status, created_at FROM order_events")).one()
        assert event == (17, "initiated", before.created_at)
    # The upgraded tables must match the models as well as the frozen description.
    actual = inspect(engine)
    for name, table in schema.tables.items():
        assert {c["name"] for c in actual.get_columns(name)} == set(table.columns.keys()), name
        assert {i["name"] for i in actual.get_indexes(name)} == {i.name for i in table.indexes}, name
    engine.dispose()


def test_startup_never_upgrades_existing_data_implicitly(tmp_path):
    engine = make_legacy(tmp_path / "local.db")
    with pytest.raises(RuntimeError, match="scripts.migrate"):
        prepare_local(engine)
    assert "order_events" not in inspect(engine).get_table_names()
    saved = snapshot_sqlite(engine)
    assert saved and saved.parent == tmp_path and saved.suffix == ".db"
    copy = create_engine(f"sqlite:///{saved.as_posix()}")
    with copy.connect() as db:
        assert db.scalar(text("SELECT count(*) FROM orders")) == 1
    copy.dispose()
    migrate(engine)
    prepare_local(engine)
    assert snapshot_sqlite(engine) is None
    engine.dispose()
