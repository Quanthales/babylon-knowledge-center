# Application contract authoring guide

BKSS 0.1.0 · Artifact code `A` · Suggested destination `application/<approved-contract-category>/`

Copy `application_contract.template.json` into its appropriate destination and follow the common `README.md` workflow. All records start as unauthorized drafts.

## Snapshot identity
- Fill `system`, `contract_kind`, `source_revision`, `as_of` from verified application evidence. Contract kinds: `architecture`, `agent_capabilities`, `metric_ownership`, `tool_capabilities`, `output_contract`, `routing_policy`. Record actual snapshot time in UTC and limitations of source coverage.
## Operational bindings
- Provide at least one `bindings` row: `namespace`, `identifier`, `source_locator`, localized `description`. Namespaces: `intent`, `classifier_agent`, `tool_catalog`, `tool`, `metric`, `schema`, `other`.
- Do not interchange names across namespaces. A declared tool does not prove available data, live registration or successful execution.
- Optional `contract_files` contains real safe root-relative `path` and lowercase SHA-256 pairs; use current authoritative source and document stale snapshots.
## Review
- This is L3 operational knowledge; live catalogs override stale snapshots. Do not infer capabilities from names alone or authorize production modifications.
