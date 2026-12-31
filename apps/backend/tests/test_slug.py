from apps.backend.app.core.config import settings
from apps.backend.app.services.slug import shop_url, slugify, unique_slug


def test_slugify_business_name():
    assert slugify("  Madhu's Fresh Pickles  ") == "madhu-s-fresh-pickles"


def test_unique_slug_adds_suffix():
    existing = {"my-store", "my-store-2"}
    assert unique_slug("My Store", existing.__contains__) == "my-store-3"


def test_shop_names_fit_a_web_address():
    assert unique_slug("WWW", lambda _: False) == "www-2"
    long_name = unique_slug("very long business name " * 8, lambda _: False)
    assert len(long_name) <= 63 and not long_name.endswith("-")
    assert len(unique_slug("a" * 80, {"a" * 63}.__contains__)) == 63


def test_shop_address_needs_a_domain(monkeypatch):
    assert shop_url("ravi") is None
    monkeypatch.setattr(settings, "shop_domain", "shops.example.org")
    assert shop_url("ravi") == "https://ravi.shops.example.org"
    # Older shops may hold names that cannot become an address. Their /stores/ link still works.
    assert shop_url("www") is None and shop_url("a" * 64) is None
