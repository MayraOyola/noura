from noura.manifest import ManifestEntry, load_manifest


def make_entry(**overrides):
    entry = {
        "doc_id": "test_doc",
        "source_org": "CDC",
        "url": "https://www.cdc.gov/example",
        "retrieval_date": "2026-11-23",
        "source_date": "2023-01-01",
        "license_note": "us_gov_public_domain",
        "content_hash": "a" * 64,
        "doc_version": 1,
        "topic": "recovery",
        "language": "en",
    }
    entry.update(overrides)
    return entry


def test_valid_entry_loads():
    ManifestEntry.model_validate(make_entry())


def test_real_manifest_loads():
    assert load_manifest()  # a non-empty list; fails if any entry is invalid
