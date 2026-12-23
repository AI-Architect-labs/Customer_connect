# Root Folder Spec

## Purpose
Repository-wide entry point and governance layer.

## Owns
- Dependency manifests.
- Environment template.
- Local development commands.
- Top-level architecture/navigation documentation.

## Does not own
Feature implementation. Business logic belongs under `apps/backend` or `apps/frontend`.

## Change rule
Any new top-level folder must have a clear team boundary and its own `SPEC.md`.
