# Security and operator access

## Boundaries

Storefront identity, business location and catalogue data are public. Vendor email, credentials, order contact details, notes and addresses belong on authenticated paths. Treat backups as customer data. Restrict host access, encrypt off-host copies, and decide retention and deletion periods with the product owner before public onboarding. Anyone holding a public product image URL may retain a copy.

Vendor ownership is derived from the authenticated session. SQLAlchemy parameterizes database queries. React renders text, and the application validates URL schemes used for media or external navigation. FastAPI validates write payloads. CORS, browser request headers and origin validation protect cookie-authenticated writes. The signing key and database credentials belong in the deployment environment. Use a randomly generated production key and HTTPS. Changing the signing key or upgrading from the old token format requires a fresh sign-in.

## Moderation and account support

The trusted host operator can suspend a vendor by matching both the numeric vendor ID and the storefront slug. The command targets the database configured for that shell. Verify the environment and identifiers, record the business reason in a private operator log, then apply the authorized action. Example for a disposable vendor with ID 42:

```sh
python -m scripts.vendor_visibility suspend --id 42 --slug example-store
python -m scripts.vendor_visibility restore --id 42 --slug example-store
```

Suspension removes public discovery, revokes the owner's existing sessions and blocks authenticated vendor operations. Existing orders, uploads and product records are retained. Public image URLs can continue to resolve. Handle media takedowns separately under the owner's retention policy. Administrative operators require host/database access. An authenticated admin website, verified-business badge and self-service password recovery would require identity and policy decisions beyond the original product spec.

## Release review

- Review the API, cookie, tenant isolation, upload and order regression results in `PROJECT_STATUS.md`. Run them on each release.
- Keep the database and application ports private. Permit traffic through the intended proxy and provide a restricted route for operator SSH.
- Keep proxy and application logs free of request bodies, order URLs, login tokens, customer names and phone numbers.
- Limit accepted uploads and request rates. Monitor disk space, repeated failed sign-ins and failed readiness checks. Configure resource limits to suit the host.
- Recheck Python, Node and container dependencies before each deployment. Apply supported updates and rerun the workflow, migration and restore tests.
- Decide who handles abuse reports, privacy requests and backup recovery before admitting real businesses. Record and periodically rehearse that ownership.
