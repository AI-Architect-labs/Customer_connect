# Uploads — Folder Spec

## Purpose
Local MVP product-image storage served by FastAPI under `/media`.

## Constraints
JPEG, PNG and WebP only; maximum 5 MB per upload. Production should replace this filesystem implementation with S3/GCS/Azure Blob or another managed object store.
