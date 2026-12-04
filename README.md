# FAULTFORGE

Independent adversarial regression lab for GenLayer Intelligent Contracts. Focus: structured decision boundaries, scoped evidence, authorization, replay, state transitions and commitment integrity.

## Reproduce
Python 3.12+, no dependencies for the local reference campaign.

```sh
python -m unittest discover -s tests -p 'test_*.py' -v
python -m faultforge.runner --out faultforge-report.json
```

The deterministic corpus includes positive controls, malformed outputs, missing or duplicate evidence, stale revisions, and seeded input variations. A separate oracle predicts expected outcomes; seven deliberately defective local reference variants measure whether the suite detects known invariant violations. A mutation detection is not a discovered vulnerability in GenLayer.

An official genlayer-test Direct Mode fixture is a separate CI job. See job results before claiming it passed. The reference campaign does not run GenVM or real consensus. No public network attack, paid inference, wallet or real contract is involved.

## Scope
Read [methodology](docs/METHODOLOGY.md) and [evidence](docs/EVIDENCE.md). Proposed mission: Adversarial Testing; eligibility and accepted environments remain subject to GenLayer review. Independent of CLARKEGUARD and previously rewarded Builder applications.

## Disagreement stress model

Exhaustively enumerates 4^5=1,024 vote vectors for a **synthetic** fixed 4-of-5 policy, checks reversed/rotated ordering, and adds seven malformed/duplicate/missing identity cases. This is not the GenLayer consensus algorithm, and votes are not produced by real validators. Report verification checks the digest and replays the full deterministic campaign, detecting altered results even if rehashed. Direct Mode is independently pinned to genlayer-test 0.29.2 and GenVM SDK v0.2.16.

## Evidence viewer

`python -m faultforge.html_report faultforge-report.json` exports a standalone HTML report only after digest verification and deterministic replay. CI artifacts contain JSON and HTML separately from the Direct Mode JUnit report. No JavaScript or external dependencies in the report.
