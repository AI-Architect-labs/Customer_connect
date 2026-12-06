# Endpoint modules — Folder Spec

## Purpose
One module per API capability: auth, vendors, products, orders, health.

## Knowledge-transfer rule
Update this file whenever this folder gains or loses a responsibility, a key dependency, or an important operational assumption.

## Media note
`products.py` owns the authenticated single-image upload endpoint for the MVP; storage implementation remains local-development only.
