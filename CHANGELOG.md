# Changelog

## Unreleased

## 0.1.0 (2026-10-23)

- First version of the `quality-loop` skill: launcher, procedure (PROCESS.md), Phase 0 (knowledge scan, asset analysis, use-case card, checkpoint H0), interview guide with samples and challenge, spec templates, adapter contract with eight adapters (`copy`, `sequence`, `html`, `concept`, `ux-flow`, `process` with the `agent-flow` and `skill` variants, `variant-set`, `generic`), decision units (buying committees, B2C units, process roles), thirteen agent prompts, `checks.py` (deterministic checks), `tally.py` (mechanical aggregation), optional `render.mjs`, a `check` mode for a cheap audit without a loop, three test cases in the `claude plugin eval` layout.
- Design decisions taken for this version: skill installed globally or as a plugin with library and runs per project; binary checks with pass ratio; checkpoints `interactive` by default; hard checks by script; rendering optional; judges on Opus 5.5 (Sonnet in the `lite` profile), generator and optimizer on the session model; committee pair comparison decides keep-or-revert; one skill with adapters and a `generic` fallback; whole first, component loops for hotspots, whole decides; `claude-subagent` and file-based `external` execution; two samples per case, three in confirmation, two holdout cases; `skill` as a variant of `process`; H0 stays in autonomous mode (`--product` and `--audience` can pre-answer it); delivery gatekeeper with veto on reality anchors.
