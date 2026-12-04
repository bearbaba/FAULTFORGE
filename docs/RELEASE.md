# FAULTFORGE v1.0 release handoff

## Purpose and scope

Independent GenLayer-oriented adversarial regression lab, proposed category Adversarial Testing. All targets are synthetic fixtures owned by this repository. No third-party system, wallet, actual validator, live network, or real inference is exercised.

## Verified evidence

- Exact source: https://github.com/bearbaba/FAULTFORGE/tree/683369c621049935c3bb466a2fc41567501fb7ba
- All three CI jobs: https://github.com/bearbaba/FAULTFORGE/actions/runs/47288675305
- Reference results: 133/133 checks, 7/7 deliberate mutants, 1,031/1,031 synthetic quorum cases, 15 unittest methods on each OS.
- Direct Mode results: 20/20 tests, 31.75s on Ubuntu. Nine state/authorization/commitment cases, seven native-JSON output cases, four callback replays.
- Identical reference report digest: 234000de500806c817ad1cc45dd709d04b6c3629b1dd5ddee512328142f852e5.
- Artifacts: local-report-ubuntu-latest, local-report-windows-latest (HTML and JSON), direct-results (JUnit XML). See CI run; artifacts may expire, regenerate using documented commands.

## Novelty and boundaries

This is a test harness with an independent raw-output oracle, intentional mutation sensitivity, exhaustive illustrative quorum model, and replay-verified reports. It is not an explorer, operator preflight, or a new Builder product. The fixed 4-of-5 policy is a toy model, not GenLayer consensus. The Direct Mode callback uses controlled mock outputs and compares normalized finite labels. It does not certify factual LLM output, real model robustness, GenVM sandbox behavior, or network-level security.

The pinned framework and SDK combination was chosen after documented archive and sandbox compatibility failures. Those failed runs are preserved in EVIDENCE.md. No claim of upstream vulnerabilities. Current Clarke GenVM compatibility and mission eligibility remain unverified.

## Reproduction

See REPRODUCIBILITY.md and the exact CI workflow. Python 3.12; reference suite has no runtime dependencies. Direct Mode uses genlayer-test 0.29.2, cloudpickle 3.1.1 and SDK v0.2.16. No paid inference or credential required. The static HTML viewer is generated from the replay-verified reference report and is not a hosted app.
