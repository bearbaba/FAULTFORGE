# FAULTFORGE

Independent adversarial regression lab for GenLayer Intelligent Contracts. Focus: structured decision boundaries, scoped evidence, authorization, replay, state transitions and commitment integrity.

## Reproduce
Python 3.12+, no dependencies for the local reference campaign.

```sh
python -m unittest discover -s tests -p test_local.py -v
python -m faultforge.runner --out faultforge-report.json
```

The deterministic corpus includes positive controls, malformed outputs, missing or duplicate evidence, stale revisions, and seeded input variations. A separate oracle predicts expected outcomes; seven deliberately defective local reference variants measure whether the suite detects known invariant violations. A mutation detection is not a discovered vulnerability in GenLayer.

An official genlayer-test Direct Mode fixture is a separate CI job. See job results before claiming it passed. The reference campaign does not run GenVM or real consensus. No public network attack, paid inference, wallet or real contract is involved.

## Scope
Read [methodology](docs/METHODOLOGY.md) and [evidence](docs/EVIDENCE.md). Proposed mission: Adversarial Testing; eligibility and accepted environments remain subject to GenLayer review. Independent of CLARKEGUARD and previously rewarded Builder applications.
