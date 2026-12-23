# Runtime data

Development uploads are stored under data/uploads. Production uses a persistent Docker volume backed up with the matching PostgreSQL snapshot. Real media, databases, backups and customer information are excluded from Git.
