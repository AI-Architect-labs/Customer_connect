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
        suffix = f"-{number}"
        candidate = f"{base[:160-len(suffix)]}{suffix}"
        number += 1
    return candidate
