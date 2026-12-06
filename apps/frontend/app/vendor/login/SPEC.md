# Vendor Login — Folder Spec

## Purpose
Authenticates an existing vendor and stores the short-lived MVP bearer token in the browser before redirecting to the vendor dashboard.

## Security note
Local storage is acceptable only for this development MVP. Before production, move to secure HttpOnly session cookies and add CSRF/session hardening.

## Knowledge-transfer rule
Update this file whenever authentication/session behavior changes.
