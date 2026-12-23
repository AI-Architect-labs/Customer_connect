"""Immutable schema for migration 1. Future schema changes get their own revision."""
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    MetaData,
    Numeric,
    String,
    Table,
    Text,
    func,
)

schema = MetaData()


def pk():
    return Column("id", Integer, primary_key=True)


def created():
    return Column("created_at", DateTime(timezone=True), nullable=False, server_default=func.now())


def string(name, length, *, nullable=False, index=False, unique=False):
    return Column(name, String(length), nullable=nullable, index=index, unique=unique)


def fk(name, target):
    return Column(name, Integer, ForeignKey(target), nullable=False, index=True)


users = Table(
    "users", schema, pk(), string("email", 255, unique=True, index=True),
    string("password_hash", 255), string("role", 32, index=True),
    Column("is_active", Boolean, nullable=False), created(),
)
vendors = Table(
    "vendors", schema, pk(), fk("owner_user_id", "users.id"),
    string("business_name", 160, index=True), string("business_type", 100, index=True),
    string("slug", 160, unique=True, index=True), string("whatsapp_number", 32),
    string("contact_phone", 32, nullable=True), Column("description", Text),
    string("city", 100, nullable=True, index=True), string("locality", 160, nullable=True, index=True),
    string("hero_video_url", 500, nullable=True), string("logo_url", 500, nullable=True),
    Column("is_active", Boolean, nullable=False, index=True), created(),
)
products = Table(
    "products", schema, pk(), fk("vendor_id", "vendors.id"), string("name", 180, index=True),
    string("category", 100, nullable=True, index=True), Column("description", Text),
    Column("original_price", Numeric(12, 2)), Column("market_price", Numeric(12, 2)),
    Column("selling_price", Numeric(12, 2), nullable=False), Column("offer_price", Numeric(12, 2)),
    string("image_url", 500, nullable=True), string("stock_status", 32, index=True),
    Column("is_active", Boolean, nullable=False, index=True), created(),
)
orders = Table(
    "orders", schema, pk(), fk("vendor_id", "vendors.id"), fk("product_id", "products.id"),
    string("customer_name", 120), string("customer_phone", 32, index=True),
    Column("quantity", Integer, nullable=False), Column("unit_price", Numeric(12, 2), nullable=False),
    Column("total_price", Numeric(12, 2), nullable=False), string("status", 32, index=True),
    Column("delivery_address", Text), Column("customer_note", Text), created(),
    string("request_key", 64, nullable=True, unique=True, index=True),
)
sessions = Table(
    "auth_sessions", schema, Column("token_id", String(64), primary_key=True),
    fk("user_id", "users.id"), Column("expires_at", Integer, nullable=False, index=True),
)
Index("ix_products_vendor_active_id", products.c.vendor_id, products.c.is_active, products.c.id)
Index("ix_orders_vendor_id_id", orders.c.vendor_id, orders.c.id)
Index("ix_vendors_active_id", vendors.c.is_active, vendors.c.id)
business_tables = (users, vendors, products, orders)
