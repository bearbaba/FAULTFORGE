# FAULTFORGE — Security Review

Scope: `contracts/FixtureGate.py`, `contracts/FixtureDecision.py` and
the `faultforge/` reference lab (Studionet testnet fixtures; not
audited, never use with real funds). Each row maps risk → mechanism
in code → proving test. Local tests:
`python -m unittest discover -s tests -p 'test_*.py' -v` (15 methods).
Direct Mode: `tests/direct/` (20 tests, genlayer-test 0.29.2, SDK
v0.2.16, CI run 47288675305). Packaging re-run 2026-12-07: 15/15 local tests pass, runner digest
`234000de…f852e5` reproduced, genvm-lint clean on both contracts
(FixtureGate 3 methods, FixtureDecision 2 methods). Direct Mode local re-run 2026-12-07: 20/20 passed with pinned
genlayer-test 0.29.2 in a scratch venv (portal-venv 0.30.2 loader
fails: no v0.2.16 bundle in genvm-manager releases — recorded
verbatim in the gate checklist). Pinned CI run 47288675305 agrees.

## Checklist

| # | Risk | Mechanism in code | Test evidence |
| --- | --- | --- | --- |
| 1 | Replay / double transition | Gate `seal` requires `OPEN`, `finalize` requires `SEALED`; Decision `assess` requires `OPEN`. Second calls raise and preserve state | Direct `test_state_guards` (re-seal, re-finalize revert); Studionet replay attacks [PENDING tx] |
| 2 | Wrong-state finalization | `finalize` before `seal` raises `invalid finalization`; state stays `OPEN` | Direct `test_finalize_before_seal`; Studionet attack A1 [PENDING tx] |
| 3 | Commitment mismatch | `finalize` compares stored commitment exactly; mismatch raises, state stays `SEALED` | Direct `test_state_guards` (`b*64` finalize reverts); Studionet attack A5 [PENDING tx] |
| 4 | Malformed commitment | `seal` requires length 64 and lowercase hex only; empty/short/long/uppercase/`0x`-prefixed values raise | Direct `test_commitment_boundary` (6 parametrized values); Studionet attack A2 [PENDING tx] |
| 5 | Unauthorized caller | Both contracts bind `owner = sender` at deploy; Gate `seal`/`finalize` and Decision `assess` require `sender == owner` | Direct `test_wrong_sender` (pranked Bob reverts on seal + finalize). On-chain unauthorized demo needs a second signer; single-wallet Studionet run covers rows 1–4, 6–8 live and this row by Direct Mode — stated honestly, no second wallet created |
| 6 | Malformed / out-of-scope LLM output | Decision `classify` accepts only dict with exactly `{decision, citation}`, `decision ∈ {ALLOW, DENY}`, `citation == E1`; anything else normalizes to `REVIEW` | Direct `test_mocked_output_boundary` (7 cases: missing key, wrong citation E9, boolean decision, extra key, non-object) |
| 7 | Validator disagreement | Custom validator re-runs `classify()` and agrees only on identical finite label in `{ALLOW, DENY, REVIEW}`; raw wording never compared | Direct `test_equivalent_normalized_decision`, `test_dissent_or_invalid_validator_output` (3 dissent/invalid cases); live Studionet consensus [PENDING tx] |
| 8 | Oversized evidence / prompt cost | `assess` raises above 1024 chars before any nondet call | Code guard + Studionet oversized attack D1 [PENDING tx]; local corpus covers malformed/oversized classes via oracle |
| 9 | Prompt injection via evidence | Evidence is JSON-encoded as data (`json.dumps`) inside a fixed classify prompt; output contract is a finite label + citation, so injected instructions cannot mint new verdict fields or move state beyond one label | Direct boundary cases (extra-key / wrong-citation → REVIEW); lab corpus malformed-output cases. Fixture scope: synthetic evidence only; production contracts should additionally wrap/strip delimiters as in ClaimCheck |
| 10 | Evidence replay / duplicate & stale evidence (lab level) | Reference corpus includes missing/duplicate evidence, stale revisions and seeded variations; oracle predicts outcomes independently of target | `test_reference` (133/133), `test_positive_control`, `test_seed_variation`, `test_reproducibility` |
| 11 | Suite blindness (tests that cannot fail) | Seven deliberately defective mutants must each break at least one invariant; a green run on a mutant fails the suite | `test_mutants` (7/7 detected in pinned CI) |
| 12 | Report forgery | HTML/JSON reports render only after SHA-256 digest check + full deterministic replay; rehashed tampering is detected by replay mismatch | `test_verify`, `test_rehashed_forgery`, `test_wrong_digest`, `test_tampered_report`, `test_verified_report` |
| 13 | Quorum edge cases (toy model) | Synthetic 4-of-5 model enumerates all 1,024 vote vectors + 7 malformed/duplicate/missing-identity cases across orderings; duplicates collapse to REVIEW | `test_exhaustive_vectors` (1031/1031), `test_fixed_threshold`, `test_positive`, `test_dissent`, `test_duplicate` |
| 14 | Secrets handling | Deploy/demo scripts read the 0600 key file outside the repo, assert `0x5ca25dEE4373049BC99767Ea64644FC97a2b9CF0`, estimate fees, never print the key; secret scan before push | Inspection + scan [PENDING on final commit] |

## Design boundaries

- **Deterministic vs nondeterministic:** Gate is fully deterministic.
  Decision isolates nondeterminism in one `classify()` returning a
  finite label; state transition (`OPEN → verdict`, one-shot) is
  deterministic. Validators agree on the label, never on prose.
- **Fixtures, not production adjudicators:** both contracts exist to
  be attacked. Decision does not certify factual LLM correctness;
  Gate stores a commitment hash, not funds. No value is custodied,
  so money-conservation rows from escrow templates do not apply —
  the conserved quantity here is *state integrity* (blocked calls
  preserve state exactly, proven by `read_contract` after each tx).
- **Toy quorum honesty:** the 4-of-5 enumeration is an illustrative
  policy model, explicitly not GenLayer consensus. Live consensus
  evidence comes only from the Studionet `assess` transaction.
- **Direct Mode honesty:** mocked LLM outputs and callback replays
  prove boundary handling under controlled outputs, not real-model
  robustness or sandbox consensus. Failed compatibility runs are
  preserved in `docs/EVIDENCE.md`.

## Harness honesty

Local reference campaign runs no GenVM and no network. Direct Mode
runs the official harness pinned to SDK v0.2.16 (not current Clarke
GenVM). Studionet demo [PENDING] is the live-consensus proof. Any
harness that cannot run in the packaging environment will be
recorded as environment-blocked, not claimed.
