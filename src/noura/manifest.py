import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

# Fixed lists: a value outside these is rejected.
Language = Literal["en"]
SourceOrg = Literal["NIMH", "CDC", "NICHD", "OWH"]
Topic = Literal[
    "mental_health", "recovery", "breastfeeding", "safe_sleep", "urgent_signs"
]
LicenseNote = Literal[
    "us_gov_public_domain",
    "us_gov_public_domain_with_exceptions",
    "open_license_with_conditions",
    "permission_required",
    "unreviewed",
]


class ManifestEntry(BaseModel):
    """One document's metadata, as described in ADR 001."""

    # A field name that is not listed below is an error, not silently ignored.
    model_config = ConfigDict(extra="forbid")

    doc_id: str
    source_org: SourceOrg
    url: HttpUrl
    retrieval_date: datetime.date
    # A real date, or the text "unknown" when the source gives no date.
    source_date: datetime.date | Literal["unknown"]
    license_note: LicenseNote
    content_hash: str = Field(
        pattern=r"^[a-f0-9]{64}$", description="SHA-256 hash of the content"
    )
    doc_version: int = Field(ge=1, description="Version number of the document")
    topic: Topic
    language: Language
    # Optional fields: they may be left out of the manifest.
    superseded_by: str | None = None
    notes: str | None = None
