# BKSS v0.1.0 — Repository validator

Status: development validation infrastructure; not a release authority.

## Run

From the Babylon Lab directory, with its existing environment and isolated date-time dependencies:

```bash
PYTHONPATH="$HOME/babylon-lab/vendor-bkss" .venv/bin/python -B -u babylon-knowledge-center/validation/validate_knowledge_center.py
PYTHONPATH="$HOME/babylon-lab/vendor-bkss" .venv/bin/python -B -u babylon-knowledge-center/validation/test_knowledge_center.py
```

The validator accepts `--root` and `--json`; output is stdout only. Exit 0 means no automated findings, 1 means automated findings, 2 means validation could not complete. An empty repository can pass. Neither a pass nor self-reported approval evidence authorizes release. `release_authorized` is always false. Tests write synthetic records only in temporary directories, remove them on completion and check fixture files remain unchanged during validation.

## Discovery and identity

Only the six knowledge roots are scanned: ontology, domains, intelligence, skills, application, language. A JSON object containing `id` or `artifact_type`, or a filename ending in `.knowledge.json`, is a candidate. Prefer `<id>-<version>.knowledge.json`. A skill can also use its existing `metadata.json` convention if it contains the canonical artifact. Other JSON must be a fingerprinted referenced support file, or is reported. Markdown is documentation, not canonical knowledge. Templates, manifests, tests and benchmark directories are not ingested. Symlinks within knowledge roots are rejected. Identity is unique by `(id, version)`; multiple versions can coexist, but this validator does not select the active release version.

## Automated checks

- Exact frozen schema fingerprints, local-only registry, required format checking, duplicate JSON keys and non-finite numeric rejection, specialized schema and expected directory/type checks.
- Exact version resolution for dependencies, ontology targets, domain concepts and terminology concept links. Ontology references must resolve to ontology artifacts. Self-reference to the same version is rejected.
- Separate directed graphs for dependencies (including `requires` and `depends_on`), taxonomy, composition, derivation and supersession. `contains` is reversed into the `part_of` direction. Reciprocal associative links are allowed. The residual cycle diagnostic can include downstream cycle-affected nodes; it is not an exact strongly connected component report. Cross-graph mixed cycles are not detected by this version.
- Nested language map coverage, duplicate rule/step identifiers, duplicate operational namespace/identifier bindings, policy IDs mapped to multiple artifact identities.
- Chronological artifact and evidence timestamps. Reviewed/validated/approved records with nonaccepted reviews and validated/approved records with failed checks are flagged conservatively; a future adjudication mechanism may support resolved historical conflicts.
- Approved records must reference approved knowledge (except `supersedes`), and contain evidence for V01–V10; V06 and V07 may be recorded as not applicable. This is an evidence-presence rule, not evidence authenticity or substantive approval. Historical versions and lifecycle are not rewritten.
- Skill input/output schemas, examples and application contract files must resolve to regular local files under schemas, skills or application, with matching SHA-256 and no symlink components. Input/output documents receive meta-schema checks only, not a full executable contract compatibility test.

## Manual and deferred validation

Unresolved symbolic policy references (e.g. references to external approved policy IDs) are reported for manual authoritative verification, not guessed or treated as resolved. Provenance verification dates that are missing also produce manual review items. V04 financial/semantic truth, V05 source authority, V06 translation quality, V07 actual live application compatibility and V08 dataset leakage require substantive review. Source locators are opaque and are not fetched or fingerprint-verified. Semantic duplicate detection and policy contradictions, reviewer authenticity, release selection, historical evidence adjudication, transitive support-schema resolution and dataset overlap checks remain deferred. No knowledge injection, release approval, model training, network retrieval or financial database access occurs.
