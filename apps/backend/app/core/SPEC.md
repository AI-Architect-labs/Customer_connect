# Core runtime

Settings validate environment, explicit HTTPS origins and production signing keys. Security helpers hash passwords using PBKDF2, issue signed tokens and track revocable sessions by a digest. Traffic limits bound accepted bodies and anonymous writes for a single API worker. Keep the API behind the trusted edge proxy.
