# Evidence

Use the full source SHA and exact GitHub Actions run. Local reports contain explicit mode, seed, invariant outcomes, detected intentional mutants and SHA-256. The separate Direct Mode job must be assessed independently. No live network results or real vulnerabilities claimed. No contribution submission or points claimed.

## Initial verification (2026-12-04)

- [Run 47287259844](https://github.com/bearbaba/FAULTFORGE/actions/runs/47287259844): local reference 133/133 checks and 7/7 intentional mutants on both OS; Direct Mode import was incorrect.
- [Run 47287357003](https://github.com/bearbaba/FAULTFORGE/actions/runs/47287357003): local reference again PASS; Direct Mode fixture loading failed because genlayer-test 0.29.2 attempted to download `v0.3.0-rc7/genvm-universal.tar.xz`, which is absent from that release. No contract execution established by that job. GenVM release asset list includes the expected legacy archive for v0.2.16. Direct fixture is now explicitly pinned to v0.2.16; inspect the new CI run for results. This is a compatibility test, not proof of support for current Clarke GenVM.
