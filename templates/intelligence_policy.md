# Intelligence policy authoring guide

BKSS 0.1.0 · Artifact code `I` · Suggested destination `intelligence/<approved-capability>/`

Copy `intelligence_policy.template.json` into its appropriate destination and follow the common `README.md` workflow. All records start as unauthorized drafts.

## Policy and objective
- Choose a stable `policy_id` and describe the semantic interpretation objective. This is separate from the permanent artifact `id`.
## Conditional rules
- At least one `rules` row is required: `rule_id`, localized `condition`, localized `action`, and localized `exceptions` array. State boundaries and conflicts explicitly.
- Record `prohibited_assumptions` and relevant approved `policy_refs` (policy identifiers, not necessarily artifact IDs); use `dependencies` for version-pinned artifact references.
## Review
- Check against approved policies and current output contracts. Preserve explicit user constraints. Do not paste frozen benchmark questions, expected answers or paraphrases into a rule.
