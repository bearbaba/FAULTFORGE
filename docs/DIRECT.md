# Direct Mode decision boundary

The official testing framework can inject controlled LLM responses and replay a captured validator callback using `run_validator()`. The new fixture compares finite normalized labels, not raw LLM wording. Tests cover equivalent valid outputs, opposing labels and invalid citation or JSON responses. Mock responses are preselected; no claim about real model resistance or live consensus follows. Equality on normalized labels is an intentional toy policy, not a general recommendation for nondeterministic LLM outputs.

Official references: https://docs.genlayer.com/developers/intelligent-contracts/testing ; https://docs.genlayer.com/api-references/genlayer-test/direct ; https://docs.genlayer.com/developers/intelligent-contracts/features/calling-llms . Direct job uses genlayer-test 0.29.2 and explicitly pinned SDK v0.2.16.
The pinned Direct Mode mock handler auto-decodes JSON strings. The fixture now requests native JSON and validates its object shape. Duplicate raw JSON keys and malformed text are covered by the independent raw-text corpus, not asserted against the already-decoded native JSON object. cloudpickle is pinned for captured callback replay.

The v0.2.16 strict_eq helper invokes spawn_sandbox on replay, which returned an unsupported result envelope in the pinned Direct Mode harness (unknown type 14). The fixture uses an explicit custom validator callback instead. This is an intentional contract test policy, not a patch to the upstream SDK. Real sandbox execution remains outside the claim.

Final verified run: https://github.com/bearbaba/FAULTFORGE/actions/runs/47288675305 (20 passed, including all four custom validator callback tests). The same tests are pinned to source 683369c621049935c3bb466a2fc41567501fb7ba. This demonstrates agreement/disagreement for controlled mocked labels only; it does not establish consensus rollback behavior or testnet security.
