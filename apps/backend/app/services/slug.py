import re

from ..core.config import settings

MAX_LABEL = 63  # Longest name DNS allows before a dot.
# Names a shop must not take: API paths, and addresses that look official or serve mail.
RESERVED = frozenset(
    "me brand-board www api app admin administrator dashboard vendor vendors store stores shop shops "
    "login signin account accounts secure security support help contact billing pay payment payments "
    "mail email webmail smtp imap pop ftp ns1 ns2 cdn static media assets status blog docs "
    "customer-connect customerconnect official staging test dev".split()
)


def slugify(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-")[:MAX_LABEL].rstrip("-") or "store"


def unique_slug(base_value: str, exists) -> str:
    base = slugify(base_value)
    candidate = base
    number = 2
    while candidate in RESERVED or exists(candidate):
        suffix = f"-{number}"
        candidate = f"{base[: MAX_LABEL - len(suffix)]}{suffix}"
        number += 1
    return candidate


def shop_url(slug: str) -> str | None:
    """The shop's own web address, or None when it only has its /stores/ link."""
    domain = settings.shop_domain
    if not domain or slug in RESERVED or not re.fullmatch(r"[a-z0-9-]{1,63}", slug):
        return None
    scheme = "http" if re.search(r"(^|\.)localhost(:|$)", domain) else "https"
    return f"{scheme}://{slug}.{domain}"
