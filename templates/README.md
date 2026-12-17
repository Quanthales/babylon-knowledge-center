# BKSS v0.1.0 — Knowledge authoring templates

These are deliberately incomplete authoring scaffolds, **not knowledge artifacts**. Keep this directory outside knowledge ingestion and dataset discovery. Never register its contents in the Knowledge Manifest or copy an unedited scaffold into the active corpus. JSON is canonical; Markdown guides are authoring aids, not independently authoritative knowledge. There is no runtime loader in this release.

## Author workflow

1. Select the matching artifact type and read its Markdown guide. Copy its JSON scaffold into the appropriate knowledge directory under `ontology/`, `domains/`, `intelligence/`, `skills/`, `application/` or `language/`. Use a new filename (not `*.template.json`). Do not overwrite another artifact.
2. Replace every `null` authoring slot with real, source-supported data. Remove optional fields or optional list rows that do not apply; keep required empty arrays only where the schema permits them. Do not invent references, provenance, source revisions, hashes or review evidence. Consult the corresponding installed schema for exact constraints and optional fields.
3. Keep `status: draft`, empty review/check arrays and all three usage permissions false. Assign a unique permanent ID and UTC creation/update times. The default initial version is `0.1.0`; later revisions need explicit versioning. The schema version stays `0.1.0` until the specification changes.
4. Provide English and Turkish text wherever localized text is used. If intentionally authoring a single-language draft, update `languages`, remove the undeclared language from localized objects, and adjust aliases and terminology rows. Translation equivalence needs separate human review. Scope, source and identifier fields have the types defined in the schema, not localized objects.
5. Add accurate provenance (source type, title, pinpoint locator; source version, publication date, verification time and SHA-256 where available). Do not use a model's generated statement as authoritative evidence. Pin each dependency to its actual ID and version. If there are no dependencies, use `[]`. Never substitute fabricated hashes or placeholder IDs.
6. Run structural checks and arrange semantic, financial, source, bilingual, dependency and leakage review. Schema validity alone does not grant authorization. Keep approved usage disabled unless the full governance process authorizes it. No training or evaluation examples are supplied by these templates.

## Common metadata worksheet

| Field | Author action |
|---|---|
| `id` | `BKC.<TYPE>.<DOMAIN>.<CONCEPT>` using uppercase segments; correct O/D/I/S/A/L code. |
| `artifact_type`, `knowledge_layer` | Keep scaffold values (application L3, all others L2). |
| `version`, `schema_version` | Initial numeric semantic version; exact BKSS version. |
| `title`, `description`, `languages` | Real bilingual names and descriptions; declare only supported languages. |
| `scope` | At least one domain; document exclusions in `limitations`. |
| `provenance` | At least one source with accurate locator. Optional `source_version`, `publication_date`, `verified_at`, `sha256`, `notes`. |
| `dependencies` | Actual `{id, version}` references, or empty list. |
| `validation` | Empty `reviews` and `checks` at authoring; add only genuine evidence later. |
| `usage_policy` | All false in draft. |
| `created_at`, `updated_at` | RFC 3339 UTC; record actual times, not a financial as-of date. |

Allowed source types: `standard`, `textbook`, `peer_reviewed_research`, `domain_expert`, `application_source`, `application_catalog`, `reference_data`, `approved_data_source`, `approved_policy`, `other`.

## Validation boundaries

The installed authoring-template test checks intentional incompleteness, fixed draft controls, guide presence, exact scaffold shape and synthetic completion against the seven local schemas. Synthetic completion does not prove a real author's content or references. The forthcoming comprehensive validator will enforce reference resolution, file integrity, lifecycle evidence and corpus exclusions; independent substantive review remains required. Do not treat template validation as a V01 result for any real artifact.
