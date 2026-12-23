# Developer scripts — Folder Spec

## Purpose
Run scripts from the repository root as Python modules. `check_specs.py` checks folder documentation while skipping generated data. `migrate.py` and frozen `schema_v1.py` establish the database version. `import_sqlite.py` copies an offline legacy snapshot into an empty PostgreSQL database in a single transaction. `release.py` manages local Docker Compose release, backup, restore and rollback. `vendor_visibility.py` lets an operator reversibly set one vendor's visibility using its slug and expected numeric ID. Keep runtime credentials and backup data outside the repository.

## Knowledge-transfer rule
Update this file whenever this folder gains or loses a responsibility, a key dependency, or an important operational assumption.

`schema_v2.py` freezes revision 2. `feedback.py` lists, marks and deletes private feedback. `vendor_password.py` issues a temporary password to a verified vendor.
`schema_v3.py` freezes revision 3. `trial_server.py` migrates, then runs the API and web server together in the trial container.
