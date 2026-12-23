from apps.backend.app.services.slug import slugify, unique_slug


def test_slugify_business_name():
    assert slugify("  Madhu's Fresh Pickles  ") == "madhu-s-fresh-pickles"


def test_unique_slug_adds_suffix():
    existing = {"my-store", "my-store-2"}
    assert unique_slug("My Store", existing.__contains__) == "my-store-3"
