# ADR 001: Document metadata schema

**Status:** Accepted | **Date:** 2026-11-25 (fields set 2026-11-24)

## Context
Every answer must be traceable to a source, and sources change over time. Project rules require source org, URL, retrieval date, and last-reviewed date on every ingested document. Overlapping sources (e.g. NIMH perinatal depression as HTML and PDF; four NICHD safe-sleep pages) need to be marked without deleting originals.

## Decision
Every ingested document carries these fields:
- `source_org`, `url`, `retrieval_date`, `last_reviewed_date` (project rules)
- `license_note`: the license or terms of use, recorded per document so source licensing is auditable
- `content_hash` and `doc_version`: power idempotent ingestion and prove which version an answer cited
- `topic`: tag used for canonical-document selection and retrieval filters
- `superseded_by`: points to the canonical document; superseded documents stay in the repo but are excluded from retrieval
- `language`: avoids a migration when Spanish documents arrive

## Consequences
- Ingestion can skip unchanged documents and flag stale ones.
- Citations can show org, URL, retrieval date, and last-reviewed date.
- More required fields means more work per new source, which is intended.

## Details decided (2026-11-25)

**Storage.** One `docs/manifest.json` is the single source of truth, validated with Pydantic. Original HTML and PDF files and the converted markdown stay plain content. Front matter in the markdown files is removed, so metadata cannot drift or end up inside chunks.
- *Considered:* front matter in each markdown file (originals cannot hold it); both places (can disagree); YAML (easier to hand-edit, but scripts will update the manifest in Week 4 and JSON is stricter and round-trips exactly).

**Types.**
- Dates are real ISO `YYYY-MM-DD` dates. A source that gives only month and year is stored as the first of that month, with a note that the day was unknown.
- `source_org`, `topic`, `language`, and the license value come from fixed lists, so labels stay consistent and a new value is a deliberate one-line change.

**Required and optional.**
- Required: `source_org`, `url`, `retrieval_date`, `content_hash`, `topic`, `language`, `license_note`.
- May be empty: `superseded_by`.
- `last_reviewed_date` is required but may hold an explicit `unknown`. The validator warns, and staleness checks treat the document as stale. This keeps the project rule honest without rejecting useful sources that print no date.
- `license_note` is a short fixed value plus an optional free-text note. It stays required because the project rule is conservative sourcing; it is cheap for US government sources and is the audit trail for newer ones.

**Identifiers and versions.**
- `doc_id` is the file name stem (e.g. `owh_postpartum_depression`). The validator enforces uniqueness. An ID is never renamed once it has been cited. *Considered:* UUID or URL hash (safe for large automated ingestion, but unreadable in citations and logs).
- `doc_version` is a counter that increases whenever `content_hash` changes. The hash of each version is kept so a citation can be proven.
- `content_hash` fingerprints the converted markdown only. *Considered:* also hashing the original file as `source_hash` (more coordination for now).

**Validation.**
- Errors that fail CI: missing required field, bad date format, duplicate `doc_id`, manifest entry with no file, file in `docs/` with no manifest entry.
- Warning only: `last_reviewed_date: unknown`.
- The check runs as a local command and as a CI step, so a bad manifest cannot be merged.

## Revisit if
- Ingestion becomes large or automated: reconsider UUIDs for `doc_id` and splitting the manifest.
- Converter changes cause false "changed" alarms: add `source_hash` of the original file.
- Hand-editing the manifest becomes painful: reconsider YAML.

## Follow-ups
- Save the URLs from `src/noura/convert_to_markdown.py` into the manifest, and settle the conversion before Week 2 and before any hashes are computed.
- Choose the canonical document for each overlapping topic in Week 2 and set `superseded_by` accordingly.

## Amendment (2026-11-30)

These changes came out of building the first manifest entries. Where this section disagrees with the text above, this section wins.

**1. `last_reviewed_date` is now `source_date`.**
The old name promised more than we can deliver. Most sources print only a "revised" or "published" date, not a review date. `source_date` means the newest date the source states about itself: reviewed if it says so, otherwise updated, otherwise revised or published.
- A month and year becomes the first of that month (Nov 2023 becomes 2023-11-01). A year alone becomes January 1 (2023 becomes 2023-01-01). Rounding down is the safe direction, because the staleness check will flag a document slightly early, not late.
- `unknown` is still allowed. The validator warns and the document counts as stale.
- *Considered:* keeping `last_reviewed_date` and only defining it better. Rejected because the new name is easier to understand and remember, and nothing used the old name yet.
- `retrieval_date` is unchanged. It says how old our copy is. `source_date` says how old the information is. A document downloaded today can still hold information from 2014.

**2. New optional field: `notes`.**
Free text for anything a person should know about an entry: which kind of date `source_date` is, that it was rounded, or details about the license. `superseded_by` and `notes` are now the two optional fields.

**3. Front matter and hashes.**
The decision above stands: front matter is removed from the converted markdown files, and the manifest is the only place metadata lives. The files still have front matter today, so remove it before computing any real hashes. After that, `content_hash` covers the whole converted markdown file. Until then, entries carry a placeholder of 64 zeros.
- The validator recomputes each hash from the file and warns when it does not match the manifest. The placeholder triggers that warning, so it cannot go unnoticed.

**4. Where the fixed lists live.**
The lists are defined in `src/noura/manifest.py`, which is the single source of truth. This ADR records the reasons, not the values, so the two cannot drift apart. Adding a value is a deliberate one-line change in that file.
- `source_org` uses the specific institute, not a parent agency (NIMH and NICHD, not just NIH), so citations show who wrote the document. Starting values: `CDC`, `NICHD`, `NIMH`, `OWH`. A new organization is added only after its license terms have been checked.
- `topic` matches the five areas of the v1 scope and the eval categories: `recovery`, `mental_health`, `breastfeeding`, `safe_sleep`, `urgent_signs`. "Not covered" and "adversarial" describe questions, not documents, so they are not topics. One primary topic per document.
- `license_note` takes one of five values:
  - `us_gov_public_domain`: a US federal government work, free to reuse.
  - `us_gov_public_domain_with_exceptions`: public domain overall, but the page includes third-party material that is not.
  - `open_license_with_conditions`: reusable under a stated license with conditions. Record the exact terms in `notes`.
  - `permission_required`: copyrighted, and written permission is needed first.
  - `unreviewed`: terms not checked yet. This is the default for any new source.
- A document marked `permission_required` or `unreviewed` must not be in the retrieval set. The validator fails if it is.
- Each organization's website terms are checked once, not once per document. The first time we ingest from an organization, someone confirms its policy page for exceptions.

**5. Renamed file.**
`docs/nimh_perinatal_depression.pdf` was renamed to `nimh_perinatal_depression_pdf.pdf`. Both NIMH files had the same name stem, which would have given them the same `doc_id`. Nothing had cited the old name.

## Revisit also if (added 2026-11-30)
- The corpus passes about 50 documents, or a second person starts editing the manifest: consider one file per document, or a database. The model and validator would stay the same; only the loader changes.
