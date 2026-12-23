# Backend tests — Folder Spec

## Purpose
Backend unit and endpoint tests. Add regression tests alongside backend changes.

## Knowledge-transfer rule
Update this file whenever this folder gains or loses a responsibility, a key dependency, or an important operational assumption.

`test_tracking.py` covers tracking access, transitions, services, feedback, filters and passwords. The root `conftest.py` isolates every run from `.env`.
