"""Immutable schema for migration 2: tracking, service enquiries and private feedback."""
from sqlalchemy import (
    Boolean,
    Column,
    Date,
    Index,
    Integer,
    MetaData,
    String,
    Table,
    Text,
    false,
)

from scripts import schema_v1
from scripts.schema_v1 import created, fk, pk, string

schema = MetaData()
for _table in schema_v1.schema.sorted_tables:
    _table.to_metadata(schema)

users, vendors, products, orders, sessions = (
    schema.tables[name] for name in ("users", "vendors", "products", "orders", "auth_sessions")
)

# Additive columns keep every existing row valid without rewriting statuses or prices.
products.append_column(Column("kind", String(16), nullable=False, server_default="product"))
orders.append_column(Column("kind", String(16), nullable=False, server_default="product"))
orders.append_column(Column("product_name", String(180)))
orders.append_column(Column("preferred_date", Date))
orders.append_column(Column("tracking_digest", String(64)))
Index("ix_orders_tracking_digest", orders.c.tracking_digest, unique=True)
added_columns = {"products": ("kind",),
                 "orders": ("kind", "product_name", "preferred_date", "tracking_digest")}

order_events = Table(
    "order_events", schema, pk(), fk("order_id", "orders.id"), string("status", 32),
    string("actor", 16), string("note", 300, nullable=True), created(),
)
feedback = Table(
    "feedback", schema, pk(), string("audience", 16),
    Column("vendor_id", Integer, schema_v1.ForeignKey("vendors.id"), index=True),
    Column("order_id", Integer, schema_v1.ForeignKey("orders.id"), index=True),
    Column("rating", Integer, nullable=False), Column("ease", Integer),
    string("topic", 32, nullable=True), Column("problem", Text), Column("suggestion", Text),
    Column("comment", Text),
    Column("shared_with_vendor", Boolean, nullable=False, server_default=false()),
    string("status", 16, index=True), string("request_key", 64, nullable=True), created(),
)
Index("ix_feedback_request_key", feedback.c.request_key, unique=True)

business_tables = (users, vendors, products, orders, order_events, feedback)
