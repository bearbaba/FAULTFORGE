# FAULTFORGE v1.0 — Adversarial Regression Lab

Independent adversarial regression lab for GenLayer Intelligent Contracts. Focus: structured decision boundaries, scoped evidence, authorization, replay, state transitions and commitment integrity.

![FAULTFORGE logo](logo.png)

## Live on Studionet (testnet)

- FixtureGate: [`0x32599Ec5a47aB7bBd503c5B8Da0F4ec277D000ad`](https://explorer-studio.genlayer.com/address/0x32599Ec5a47aB7bBd503c5B8Da0F4ec277D000ad) (deploy tx [`0x4048826bc7d3c1c1cb0e00bd343d532be28b98c2aca810295056001255accfdf`](https://explorer-studio.genlayer.com/tx/0x4048826bc7d3c1c1cb0e00bd343d532be28b98c2aca810295056001255accfdf), finalized) — final `status()`: `FINALIZED` (read_contract verified 2026-12-07).
- FixtureDecision: [`0xA5E0c33F1376dE670EFDfcdD53b3ceBf9134e652`](https://explorer-studio.genlayer.com/address/0xA5E0c33F1376dE670EFDfcdD53b3ceBf9134e652) (deploy tx [`0x4983ffd796c9959bc19ffd80bf574aa19883e7f3eddc395ed4accf19b333dbe5`](https://explorer-studio.genlayer.com/tx/0x4983ffd796c9959bc19ffd80bf574aa19883e7f3eddc395ed4accf19b333dbe5), finalized) — consensus verdict: `ALLOW`.
- Adversarial demo (all 12 txs finalized 2026-12-07): valid seal → finalize path finalized; finalize-before-seal, uppercase commitment, seal replay, commitment mismatch, finalize replay, oversized evidence and assess replay all blocked with state preserved (full tx table in transcript).
  - seal valid: [`0xb17cadda81ea677055c1277f8f24a63e226aabc8b28de36fc43ef22a0520b2df`](https://explorer-studio.genlayer.com/tx/0xb17cadda81ea677055c1277f8f24a63e226aabc8b28de36fc43ef22a0520b2df) · finalize valid: [`0x72dbb88f0d9bb1a9f1a2a17419257dfb804de01e362fbabbbd2bc07977275d9e`](https://explorer-studio.genlayer.com/tx/0x72dbb88f0d9bb1a9f1a2a17419257dfb804de01e362fbabbbd2bc07977275d9e) · assess consensus: [`0x87fc32f91b17ac207630752751c3a0aadff0c4d1ea5a05038a90cdb28b005858`](https://explorer-studio.genlayer.com/tx/0x87fc32f91b17ac207630752751c3a0aadff0c4d1ea5a05038a90cdb28b005858)
  - blocked attacks: A1 `0xf56af0288515cbf262c3d9a52acf610be93b379dfb8756382da68d83ba745b15` · A2 `0x8da6429c280eeed2ec71ecde077e7fe26373f97b5754bb9d143907170aa7cd43` · A4 `0xd03ad6add7b10cb31c3eab480900fc45e739e68388262e7bffdfe3a0fa64e1a6` · A5 `0xff35193a90bd7a064b0f4ddc9e789b2f055fcf1771ba2f993a11a736448152d7` · A7 `0xccb40d45da300f191e789b47c5227ff7995cbead348a4ed0c919b703e56b0a9d` · D1 `0x9765a7343b4355249f432878c080e70e9b60f6a01c0f8e31376212e703215290` · D3 `0x33e90475aa434e826f52d80eeb5f559abc5453977cb1227dde09d87999fb5c54`
  - full transcript: [tests/studionet-demo-transcript.txt](tests/studionet-demo-transcript.txt)
- Web demo: https://bearbaba.github.io/FAULTFORGE/ · Demo video: `demo-video.mp4` in this repo (YouTube link added after upload)
- Lab evidence (pinned v1.0): 15 local unittest methods, 133/133 invariants, 7/7 mutants, 1,031/1,031 synthetic quorum cases, 20/20 Direct Mode tests, digest `234000de500806c817ad1cc45dd709d04b6c3629b1dd5ddee512328142f852e5`, [CI run 47288675305](https://github.com/bearbaba/FAULTFORGE/actions/runs/47288675305).

**Honest scope:** Studionet fixtures with synthetic evidence. The
on-chain unauthorized-caller case needs a second signer and is proven
by Direct Mode `test_wrong_sender`; the single-wallet live run proves
replay, wrong-state, mismatch, malformed-commitment, oversized-evidence
and consensus-label guards. Toy quorum ≠ GenLayer consensus. No
upstream vulnerability claimed. Testnet only; not audited.

## Why this needs GenLayer

Decision-boundary bugs only appear when real validators re-derive a
verdict from evidence. FAULTFORGE's FixtureDecision makes that
boundary executable: validators must agree on one finite label
(ALLOW/DENY/REVIEW with citation E1), so malformed, out-of-scope or
dissenting outputs normalize to REVIEW instead of settling. The lab
around it (corpus, oracle, mutants, replay) lets any builder test
the same boundaries before Portal review.

## Contract interface

| Contract | Method | Kind | Purpose |
| --- | --- | --- | --- |
| FixtureGate | `seal(commitment)` | write | Owner-only; OPEN→SEALED; 64-hex lowercase only |
| FixtureGate | `finalize(commitment)` | write | Owner-only; SEALED→FINALIZED on exact match |
| FixtureGate | `status()` | view | Current state |
| FixtureDecision | `assess(evidence)` | write | Owner-only, one-shot; consensus finite label |
| FixtureDecision | `status()` | view | OPEN or verdict label |

## Testing (append verified packaging run)

```bash
python -m unittest discover -s tests -p 'test_*.py' -v   # 15 tests
python -m faultforge.runner --out faultforge-report.json
genvm-lint check contracts/FixtureGate.py
genvm-lint check contracts/FixtureDecision.py
```

Verified 2026-12-07 (packaging re-run): 15/15 local tests pass;
runner digest `234000de500806c817ad1cc45dd709d04b6c3629b1dd5ddee512328142f852e5`
reproduced (133/133 checks, 7/7 mutants, 1,031/1,031 quorum);
genvm-lint clean — FixtureGate 3 methods (1 view, 2 write),
FixtureDecision 2 methods (1 view, 1 write). Direct Mode
(20 tests) runs in CI pinned to genlayer-test 0.29.2 / SDK v0.2.16;
local Direct Mode re-run 2026-12-07: 20/20 passed with pinned
genlayer-test 0.29.2 (portal-venv's 0.30.2 loader cannot fetch the
v0.2.16 runner bundle — genvm-manager has no v0.2.16 release;
scratch venv with the CI pin was used).

## Deploy and demo (Studionet)

```bash
~/workspace/genlayer/portal-venv/bin/python scripts/deploy.py
~/workspace/genlayer/portal-venv/bin/python scripts/demo.py <gate> <decision>
```

Scripts read the 0600 key file outside the repo and assert wallet
`0x5ca25dEE4373049BC99767Ea64644FC97a2b9CF0` before signing. No key
material in this repo. See [SECURITY.md](SECURITY.md) and
[SUBMISSION.md](SUBMISSION.md).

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
