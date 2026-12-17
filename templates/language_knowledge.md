# Language knowledge authoring guide

BKSS 0.1.0 · Artifact code `L` · Suggested destination `language/bilingual/ (or en/ or tr/)`

Copy `language_knowledge.template.json` into its appropriate destination and follow the common `README.md` workflow. All records start as unauthorized drafts.

## Terminology
- `terms` requires rows containing `term`, `language`, `role`, version-pinned `concept`, localized `usage_note`. Roles: `preferred`, `alias`, `abbreviation`, `ambiguous`. Supply at least one term for each declared language.
- Preserve Turkish characters and financial meaning. Mark ambiguous terms as ambiguous rather than treating every lexical match as exact equivalence.
## Distinctions and limitations
- Use localized `distinctions` to explain false friends, context-specific aliases, sector conventions and near-synonyms. Record `limitations` where translation depends on context.
## Review
- Verify equivalence with authoritative terminology and bilingual domain review. An abbreviation is not proof of an instrument's identity; operational ticker resolution belongs to reference data.
