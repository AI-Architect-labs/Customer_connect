import re


def slugify(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-") or "store"


def unique_slug(base_value: str, exists) -> str:
    base = slugify(base_value)
    candidate = base
    number = 2
    while exists(candidate):
        candidate = f"{base}-{number}"
        number += 1
    return candidate
