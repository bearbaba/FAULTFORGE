# FAULTFORGE v1.0 — Adversarial Regression Lab

Independent adversarial regression lab for GenLayer Intelligent Contracts. Focus: structured decision boundaries, scoped evidence, authorization, replay, state transitions and commitment integrity.

## Reproduce
Python 3.12+, no dependencies for the local reference campaign.

```sh
python -m unittest discover -s tests -p 'test_*.py' -v
python -m faultforge.runner --out faultforge-report.json
```

The deterministic corpus includes positive controls, malformed outputs, missing or duplicate evidence, stale revisions, and seeded input variations. A separate oracle predicts expected outcomes; seven deliberately defective local reference variants measure whether the suite detects known invariant violations. A mutation detection is not a discovered vulnerability in GenLayer.

Official genlayer-test Direct Mode is a separate CI job. The pinned release passed 20 tests, including mocked native JSON boundaries and explicit validator callback agreement/disagreement. See the exact release evidence. The reference campaign does not run GenVM or real consensus. No public network attack, paid inference, wallet or real contract is involved.

## Scope
Read [methodology](docs/METHODOLOGY.md) and [evidence](docs/EVIDENCE.md). Proposed mission: Adversarial Testing; eligibility and accepted environments remain subject to GenLayer review. Independent of CLARKEGUARD and previously rewarded Builder applications.

## Disagreement stress model

Exhaustively enumerates 4^5=1,024 vote vectors for a **synthetic** fixed 4-of-5 policy, checks reversed/rotated ordering, and adds seven malformed/duplicate/missing identity cases. This is not the GenLayer consensus algorithm, and votes are not produced by real validators. Report verification checks the digest and replays the full deterministic campaign, detecting altered results even if rehashed. Direct Mode is independently pinned to genlayer-test 0.29.2 and GenVM SDK v0.2.16.

## Evidence viewer

`python -m faultforge.html_report faultforge-report.json` exports a standalone HTML report only after digest verification and deterministic replay. CI artifacts contain JSON and HTML separately from the Direct Mode JUnit report. No JavaScript or external dependencies in the report.

## V1.0 verified release

[Immutable tested source](https://github.com/bearbaba/FAULTFORGE/tree/683369c621049935c3bb466a2fc41567501fb7ba) · [All CI jobs](https://github.com/bearbaba/FAULTFORGE/actions/runs/47288675305) · [Release evidence](docs/RELEASE.md)

- Windows/Linux: 15 unittest methods each; 133/133 reference invariant checks, 7/7 intentional mutants detected, 1,031/1,031 synthetic quorum cases, identical report digest.
- Official Direct Mode: 20/20 tests on pinned GenVM SDK v0.2.16 and genlayer-test 0.29.2. Includes 9 state/authorization/commitment tests, 7 native JSON decision tests, 4 captured validator callback cases.
- JSON and HTML reports (offline replay verified) and Direct Mode JUnit evidence are downloadable from the exact CI run. No live network, real LLM or actual GenVM sandbox consensus tested. No claims of upstream vulnerabilities or validator reward eligibility.
