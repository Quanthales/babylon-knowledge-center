# Intelligence skill authoring guide

BKSS 0.1.0 · Artifact code `S` · Suggested destination `skills/<approved-skill>/`

Copy `intelligence_skill.template.json` into its appropriate destination and follow the common `README.md` workflow. All records start as unauthorized drafts.

## Objective, triggers and procedure
- Write the bounded cognitive task in `objective`. Provide at least one localized `triggers` entry and at least one ordered `procedure` step (`step_id`, localized `instruction`).
- Describe conditional `rules` (`rule_id`, `condition`, `action`, `exceptions`) and `safeguards`; at least one of each is required. Include uncertainty and abstention behavior.
## Structured interfaces
- `input_schema` and `output_schema` each require a BKC-root-relative safe `path` and actual lowercase SHA-256 of the referenced file. No absolute paths, traversal, synthetic checksums or fabricated files.
- Optional `examples_file` uses the same reference structure. Examples must be independently authored, screened for overlap and governed separately; do not copy D01/D03/D04 items.
## Review
- A skill is a cognitive procedure, not execution permission. Keep tool invocation and authoritative validation with the application. Check the actual referenced files and output contract before promotion.
