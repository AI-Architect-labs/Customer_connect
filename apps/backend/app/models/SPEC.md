# Persistence models — Folder Spec

## Purpose
SQLAlchemy table mappings. Multi-vendor ownership is expressed with vendor_id foreign keys.

## Knowledge-transfer rule
Update this file whenever this folder gains or loses a responsibility, a key dependency, or an important operational assumption.

## Revision 2
`order_events` is an append-only history. `feedback` is private and may reference a vendor or order. Models must match the frozen schema in `scripts/schema_v2.py`.
`media_files` holds product photos only when `MEDIA_STORAGE=database`.
