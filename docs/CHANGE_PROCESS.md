# Future Requirement Change Process

When a new requirement arrives, use this sequence so the repository stays understandable as the team grows.

1. **Preserve the source** — add the stakeholder document/message as a new version under `docs/source/` when appropriate.
2. **Update product behavior** — modify `docs/PRODUCT_SPEC.md` and `docs/ASSUMPTIONS_AND_GAPS.md`.
3. **Map architecture impact** — update `docs/ARCHITECTURE.md` if boundaries, storage, integrations, security or deployment change.
4. **Update contracts** — modify `docs/API_SPEC.md` and Pydantic/TypeScript contracts.
5. **Update dependencies** — Python in root `requirements.txt`; Node in `apps/frontend/package.json`; always update `DEPENDENCIES.md`.
6. **Update folder knowledge** — change affected `SPEC.md` files; add `SPEC.md` for every new meaningful folder.
7. **Implement + test** — add regression tests for the new behavior.
8. **Run repository checks** — `pytest -q`, `python scripts/check_specs.py`, backend compile/lint, frontend build/lint.
9. **Record deferred work** — do not hide incomplete portions; keep them in the gaps/roadmap documentation.
