"""Immutable schema for migration 3: optional storage of product images in the database."""
from sqlalchemy import Column, LargeBinary, MetaData, Table

from scripts import schema_v2
from scripts.schema_v1 import created, fk, pk, string

schema = MetaData()
for _table in schema_v2.schema.sorted_tables:
    _table.to_metadata(schema)

media_files = Table(
    "media_files", schema, pk(), fk("vendor_id", "vendors.id"),
    string("path", 160, unique=True, index=True), Column("content", LargeBinary, nullable=False), created(),
)
sessions = schema.tables["auth_sessions"]
business_tables = (*(schema.tables[t.name] for t in schema_v2.business_tables), media_files)
