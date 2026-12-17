# Domain knowledge authoring guide

BKSS 0.1.0 · Artifact code `D` · Suggested destination `domains/<approved-domain>/`

Copy `domain_knowledge.template.json` into its appropriate destination and follow the common `README.md` workflow. All records start as unauthorized drafts.

## Methodology
- Describe the financial method or theory and its purpose in `methodology`; identify the accounting basis, assumptions and conditions of validity.
- Record localized `assumptions` and `limitations`; do not suppress caveats because they complicate the narrative.
## Procedure and concept references
- `procedure` requires at least one ordered step, with a unique `step_id` and localized `instruction`. Explain inputs, units, period alignment and error conditions where applicable.
- `concepts` requires one or more actual version-pinned knowledge references. Do not invent a reference to make a document pass.
- Optional `formula_notes` is an array of localized prose; distinguish theoretical definitions from implementation-specific methodology.
## Review
- Verify against authoritative literature or standards and identify any jurisdiction/sector dependence. Keep numerical execution with deterministic software.
