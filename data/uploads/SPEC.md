# Product image storage

JPEG, PNG and WebP inputs are decoded and re-encoded with Pillow. Each upload has a generated vendor-specific path. FastAPI serves only recognized product-image names. The production media volume persists across application releases. Refer to docs/OPERATIONS.md for coordinated backups and restore.
