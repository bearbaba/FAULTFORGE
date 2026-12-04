# Methodology

Fixed corpus + seeded mutations -> independent expectation oracle -> isolated reference target -> state/authorization invariants -> seven intentional faulty variants -> deterministic report. Positive controls prove that a valid decision can finalize. Denied and malformed cases must not finalize. Unauthorized/replayed calls preserve state. Commitment mismatch is rejected.

The synthetic target is a test fixture, not a production contract. Mutants are intentional local defects, never alleged upstream vulnerabilities. The official Direct Mode fixture checks a small contract's actual Python execution in the official testing harness. Direct Mode is not GenVM consensus or testnet. No claims of real AI robustness from mock outputs.

Official upstream: https://docs.genlayer.com/api-references/genlayer-test/direct ; https://docs.genlayer.com/developers/intelligent-contracts/testing .

The synthetic quorum model enumerates all 1,024 complete vote vectors and seven invalid/missing-membership cases, evaluating three orderings for each full vector. This is a toy policy, not the network's consensus implementation. The HTML report is generated only after the deterministic replay verifies the JSON. Direct Mode includes separate mocked-output/callback tests; see docs/DIRECT.md.
