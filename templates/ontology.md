# Financial ontology authoring guide

BKSS 0.1.0 · Artifact code `O` · Suggested destination `ontology/<approved-subdomain>/`

Copy `ontology.template.json` into its appropriate destination and follow the common `README.md` workflow. All records start as unauthorized drafts.

## Concept identity and definition
- Select `concept_type`: `financial_concept`, `financial_instrument`, `financial_metric`, `financial_ratio`, `financial_statement`, `temporal_concept`, `analytical_domain`, `sector`, or `other`.
- Write a precise definition in each declared language. List genuine aliases; avoid grouping related but distinct metrics as synonyms.
## Relationships and measurement
- Use `relationships` rows with a controlled `predicate` and actual version-pinned `target`. Allowed predicates: `is_a`, `part_of`, `contains`, `derived_from`, `depends_on`, `applies_to`, `related_to`, `alias_of`, `translation_of`, `requires`, `contrasts_with`, `supersedes`. Remove the placeholder row if no relationship is justified.
- For a measurable concept, describe `measurement.dimension` and `measurement.display_unit`, and `methodology` (localized). Omit these optional fields if not applicable. Record denominator, frequency, basis and unit conventions where relevant; do not imply a formula is universally applicable.
## Applicability and limitations
- Explain relevant sectors, instruments, accounting conventions, edge cases and distinctions. Use localized entries in `applicability` and `limitations` or empty arrays when justified.
- Review against the underlying source and check referenced concepts. Do not put live data or tool identifiers in durable ontology definitions.
