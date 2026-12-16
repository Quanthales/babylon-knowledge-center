# Dataset Separation

## D01
Existing frozen regression benchmark.

## D02
Independent training dataset.

## D03
Development evaluation dataset used for controlled optimization.

## D04
Independently curated blind acceptance evaluation dataset.

## Rules

- Separate datasets at scenario-family level.
- Prevent paraphrase and translation leakage.
- Do not copy evaluation examples into training data.
- Do not embed benchmark answers in runtime knowledge.
- Keep blind evaluation content unavailable to optimizers.
- Record dataset provenance, revisions and overlap checks.
- Retire exposed blind evaluation cases from blind status.

General knowledge principles may be developed from observed
failure families without reproducing benchmark questions.
