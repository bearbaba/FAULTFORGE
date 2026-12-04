# Evidence

Use the full source SHA and exact GitHub Actions run. Local reports contain explicit mode, seed, invariant outcomes, detected intentional mutants and SHA-256. The separate Direct Mode job must be assessed independently. No live network results or real vulnerabilities claimed. No contribution submission or points claimed.

## Initial verification (2026-12-04)

- [Run 47287259844](https://github.com/bearbaba/FAULTFORGE/actions/runs/47287259844): local reference 133/133 checks and 7/7 intentional mutants on both OS; Direct Mode import was incorrect.
- [Run 47287357003](https://github.com/bearbaba/FAULTFORGE/actions/runs/47287357003): local reference again PASS; Direct Mode fixture loading failed because genlayer-test 0.29.2 attempted to download `v0.3.0-rc7/genvm-universal.tar.xz`, which is absent from that release. No contract execution established by that job. GenVM release asset list includes the expected legacy archive for v0.2.16. Direct fixture is now explicitly pinned to v0.2.16; inspect the new CI run for results. This is a compatibility test, not proof of support for current Clarke GenVM.

- [Run 47287562864](https://github.com/bearbaba/FAULTFORGE/actions/runs/47287562864), source `09bdd3821fc1d33fa42daae589ac574d3d6a8639`: 133/133 reference checks, 7/7 intentional mutants on Windows/Linux; 9 Direct Mode tests passed (46.88s). Pinned SDK v0.2.16, not current Clarke consensus. Next revision adds a synthetic exhaustive disagreement policy model and deterministic report replay.

- [Run 47287905044](https://github.com/bearbaba/FAULTFORGE/actions/runs/47287905044), source `a7c96a77d68a0962532b2db924c24218086c9241`: 13 unittest methods, 133/133 reference checks, 7/7 intentional mutants, 1,031/1,031 synthetic disagreement cases, all on Windows/Linux. Identical digest `234000de500806c817ad1cc45dd709d04b6c3629b1dd5ddee512328142f852e5`. Direct Mode 9 passed. Subsequent commits add a separate mocked decision fixture and HTML evidence viewer; check their CI results.

- [Run 47288048050](https://github.com/bearbaba/FAULTFORGE/actions/runs/47288048050): local campaign passed; expanded Direct Mode initially had 14 pass/6 fail due to native mock JSON being treated as string and missing cloudpickle. Fixed native object validation and pinned cloudpickle; rerun required.

- [Run 47288418742](https://github.com/bearbaba/FAULTFORGE/actions/runs/47288418742): local reference/HTML PASS; Direct Mode 16 pass/4 fail. Native output validation passed, strict_eq callback replay failed at the SDK spawn_sandbox envelope (unknown type 14). Replaced the fixture's equivalence helper with explicit custom validation to exercise the supported callback path. New run must establish result.

## V1.0 final tested release

[Source 683369c621049935c3bb466a2fc41567501fb7ba](https://github.com/bearbaba/FAULTFORGE/tree/683369c621049935c3bb466a2fc41567501fb7ba). [CI run 47288675305](https://github.com/bearbaba/FAULTFORGE/actions/runs/47288675305), 2026-12-04. All three jobs passed. Windows/Linux each ran 15 unittest methods, 133/133 reference invariants, 7/7 intentional mutant detection, 1,031/1,031 synthetic disagreement cases, identical digest `234000de500806c817ad1cc45dd709d04b6c3629b1dd5ddee512328142f852e5`. Direct Mode: 20 passed in 31.75s. Artifact IDs: Ubuntu 15818900753; Windows 15818431965; Direct JUnit 15819835809. These results attest to the isolated test campaign, not a live validator or real AI/consensus security finding. SDK and mock transport compatibility limitations are documented above.
