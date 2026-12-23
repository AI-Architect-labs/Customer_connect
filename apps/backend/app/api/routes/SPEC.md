# HTTP routes

auth handles registration, sign-in and revocation. vendors provides public discovery and owner-only contact editing. products supports bounded discovery, details, owner mutations and validated media uploads. orders creates guest receipts, supports retry keys and restricts the inbox to its vendor. health distinguishes process liveness from database readiness. Refer to docs/API_SPEC.md and the generated OpenAPI schema.
orders also serves tracking, cancellation and order feedback by private token, and vendor status changes with row locks. feedback accepts private platform feedback and lists what customers shared with a vendor.
