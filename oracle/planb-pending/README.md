# Plan B pending scenarios

Scenarios written for the deck-card suites (DECISIONS 2026-12-04 K) that do not match between phase-rs and the oracle, or that the scenario language cannot express in both engines. CI does not run this directory. Nothing here counts as coverage.

Each file names, per scenario, the kind (`engine-bug`, `xmage-bug`, `forge-bug`, `harness-gap`), what each engine did, and the rule or ruling. A scenario moves to `oracle/scenarios/<card>.toml` in the PR that fixes the bug or adds the harness capability.
