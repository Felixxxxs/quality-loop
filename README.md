# quality-loop

**A skill for Claude Code that makes an artifact measurably better for the people who will consume, use or benefit from it.** Ads, e-mail and outreach sequences, landing pages, websites and paywalls, campaign concepts, UX flows, playbooks, agent flows, Claude Code skills.

It first understands your company (the knowledge base of a [business-ai-os](https://github.com/Felixxxxs/business-ai-os) brain, or six questions standalone) and the asset, derives the buying committees from them, defines quality in an interview with three deliberately different samples, then runs a generate, evaluate, optimize loop: candidates compete, blind receiver committees rank them, every new version is pair-compared blind against the previous one, deterministic checks repair what they can and block what they cannot, and a version is kept only when the committees prefer it and no constraint is lost. The loop stops at a pre-defined quality gate confirmed by fresh agents, at a round cap, at a plateau, when it needs a human decision, or at the budget. Pure Claude: sub-agents and files, no external services.

> Status: **v0.1.0, used by the maintainer on several real runs.** The two scripts have self-tests and the structure validates. Results from other teams are still missing: feedback and pull requests welcome.

## What makes it different from "ask Claude to improve this"

- **Understand before judge.** Phase 0 reads products, segments, prices, brand rules, funnel and lost deals, analyses the asset, and asks only what stays open. Two products or two segments in the knowledge base always mean a question, never a guess.
- **Better means better for the receivers.** The objective is a panel of receiver committees (a B2B buying committee per segment, a buyer plus co-deciders in B2C, executors and result receivers for processes), built from your own knowledge base. Gatekeepers (Legal, Brand, delivery) hold vetoes, not votes. Rubric criteria are heuristics that diagnose; they never decide alone.
- **Criteria from samples, not from the whiteboard.** Three probes (safe, bold, foreign) in the interview surface the silent criteria; the user's reactions become the anchors of binary, evidenced checks.
- **Blind judges on another model, with a commit-first protocol.** Judges and personas never see the round, the diff or each other; they write their expectation before reading; they quote evidence or say "unknown"; the judge model is never the generator model.
- **Keep-or-revert by the committees.** Each new version is pair-compared blind against the previous one with balanced positions; constraints (hard checks, vetoes, coherence) are never traded for preference.
- **Whole first, parts for the hotspots, whole decides.** Objections carry a location; a heatmap decides where component loops (best-of-n on one section) are worth it.
- **Running artifacts.** Playbooks, agent flows and skills are judged on their outputs over cases with samples and holdout cases, so a planner that invents a price once in three runs fails.
- **A library that learns.** Criteria, committees, checks and cases are versioned per product and segment; `calibrate` later holds real outcomes against the committees' predictions and turns them into trust weights.

## Quick start

```text
/quality-loop define --asset marketing-sales/content/website/landing.html
/quality-loop run
/quality-loop define+run --asset outreach/sequence.md --type sequence
/quality-loop check --asset paywall.html --type html        cheap audit, no loop
/quality-loop status · resume · calibrate --outcomes results.csv
```

The skill is a deliberate ritual (`disable-model-invocation: true`): invoke it by name. A default run costs about 75 to 100 sub-agent calls; the launcher explains the profiles (`lite` is about 30).

## Install

**Option 1: Claude Code plugin (recommended)**

```text
/plugin marketplace add Felixxxxs/quality-loop
/plugin install quality-loop@quality-loop
```

**Option 2: copy the skill folder**

```bash
git clone https://github.com/Felixxxxs/quality-loop
cp -r quality-loop/skills/quality-loop <your-project>/.claude/skills/   # one project
cp -r quality-loop/skills/quality-loop ~/.claude/skills/               # every project
```

Requirements: Claude Code with sub-agents; `python3` 3.11 or newer for the two scripts (standard library only). Optional for rendered websites: Node 18+ with Playwright installed by you.

## How a run goes

```
define   Phase 0  understand    knowledge scan ∥ asset analysis → use-case card → H0: you confirm product, audience, goal, receivers
         Phase 1  interview     mandate · committees · three samples · limits · challenge · gate → spec/ → H1: you freeze it
run      Phase 2  breadth       N candidates (+ status quo) → repair and hard checks → committees rank → vetoes → judges → H2: calibration with you
         Phase 3  depth         optimizer → [runner] → gatekeeper → judges ∥ committee pair comparison ∥ vetoes → keep-or-revert · component loops
         Phase 4  close         fresh holistic judge · final report · H3: sign-off · library
calibrate later   real outcomes against the committees' predictions → trust weights
```

Everything is persisted in a run folder (`quality/runs/<date>-<slug>/`): the spec, every version, every blind report, the scoreboard, the findings ledger, the human backlog, the final report. A run survives a context reset and resumes from `state.json`.

## With or without business-ai-os

Inside a **[business-ai-os](https://github.com/Felixxxxs/business-ai-os)** brain the skill reads `knowledge_base/company/` and `knowledge_base/market/` on demand (products, pricing, target groups, funnel, brand guidelines, sales cycle, competitors) and the CRM overviews for lost-deal reasons, builds the committees from them, files runs under `quality/`, and adds a to-do with the run pointer to the owner's weekly briefing at every stop. It never edits the knowledge base; proposed updates go into the final report.

Standalone, Phase 0 asks for the equivalents (product, audiences, brand rules, prices) and marks every card field as asked.

## What is inside

```
skills/quality-loop/
  SKILL.md                      the launcher: modes, arguments, hard rules
  PROCESS.md                    the procedure: phases, rounds, decisions, stop rules, schemas, cost profiles
  context/                      Phase 0: knowledge scan, asset analysis, the use-case card template
  interview/                    the interview guide and the spec templates (brief, criteria, panel, components, checks, gate, ground truth, decisions)
  catalog/                      adapter contract, eight adapters (copy, sequence, html, concept, ux-flow, process, variant-set, generic),
                                decision units (committees, B2C units, process roles), hard checks, seed check files
  prompts/                      thirteen agent prompts: scanner, analyst, generator, optimizer, runner, gatekeeper, dimension judge,
                                coherence judge, receiver persona, gatekeeper persona, comparator, holistic judge, aggregator
  scripts/checks.py             deterministic checks (placeholders, banned words, claims against ground truth, slop, readability,
                                HTML structure, sequences, skills, render metrics), with --selftest
  scripts/tally.py              the mechanical aggregation: committee verdicts, rankings, intents, pass ratios, gate lines, with --selftest
  scripts/render.mjs            optional Playwright renderer for HTML (fold and tiles at 390 and 1440 px, text, metrics)
  evals/                        three test cases in the claude plugin eval layout
```

## Decisions taken for v0.1

The main design decisions in this version: global install with library and runs per project; binary checks with pass ratios; `interactive` checkpoints by default; hard checks by script; rendering optional; judges on Opus 5.5 (Sonnet in `lite`), generator and optimizer on the session model; the committee pair comparison decides keep-or-revert; one skill with adapters and a `generic` fallback; whole first, component loops for hotspots, whole decides; `claude-subagent` and file-based `external` execution; two samples per case, three in confirmation, two holdout cases; `skill` as a variant of `process`; H0 stays in autonomous mode; the delivery gatekeeper holds a veto on reality anchors. Three deliberate deviations from the concept's letter: `checks.toml` instead of `checks.yaml` (Python's standard library parses TOML, not YAML); H2 re-measures the round-1 winner with the corrected spec instead of repeating the whole candidate ranking (same zero point, a third of the cost); outputs of running artifacts live under `versions/vN/cases/<id>/` so every version is self-contained for the blind copies. Change them in `spec/decisions.md` per run or in a pull request.

## Your data

Run folders contain business material: knowledge extracts, drafts, judge reports. Keep them in a private repository or folder; the `.gitignore` of this repo excludes `quality/`. The skill never uploads, publishes or pushes anything. Details and how to report a security issue: [SECURITY.md](SECURITY.md).

## Contributing

Contributions are welcome: new adapters, better anchors, prompt improvements, documented runs, translations. Read [CONTRIBUTING.md](CONTRIBUTING.md), open an [issue](https://github.com/Felixxxxs/quality-loop/issues/new/choose), or start a thread in [Discussions](https://github.com/Felixxxxs/quality-loop/discussions). This project follows the [Code of Conduct](CODE_OF_CONDUCT.md).

## Maintainer

- **Felix Zeeb** ([@Felixxxxs](https://github.com/Felixxxxs))

## License

[MIT](LICENSE).
