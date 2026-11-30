# Contributing to quality-loop

Thanks for helping make this skill better. Everyone is welcome to contribute: marketers, founders, consultants, product people and developers. Every contribution has to work for *someone else's* company and artifacts, not just yours.

## Ways to contribute

- **Report a problem**: open an Issue with the bug template (a script error, a prompt that produces the wrong report shape, a loop that does not stop when it should).
- **Propose a criterion, check or adapter**: open an Issue with the proposal template. The best proposals come with evidence: what you saw in a real run, what the rule should be, and why.
- **Ask questions, share results, discuss ideas**: [GitHub Discussions](https://github.com/Felixxxxs/quality-loop/discussions).
- **Send a pull request**: a fix, a new adapter, better anchors in a catalog, a prompt improvement, documentation, a translation of the README.

Issues labelled `good first issue` are a good start.

## Workflow

1. Fork the repo and create a branch: `feat/<short-name>`, `fix/<short-name>` or `docs/<short-name>`.
2. Make your change. One concern per pull request.
3. Check your change (see below).
4. Add a line to `CHANGELOG.md` under `## Unreleased`.
5. Open a pull request and fill in the template. The maintainer reviews it; expect questions, not rubber stamps.

## Where things belong

| You want to change | Edit |
|---|---|
| The launcher: modes, arguments, hard rules | `skills/quality-loop/SKILL.md` (keep it a launcher; the procedure lives in PROCESS.md) |
| The procedure: phases, rounds, decisions, stop rules, resume | `skills/quality-loop/PROCESS.md` |
| What Phase 0 reads and asks | `context/kb-scan.md`, `context/asset-analysis.md`, `context/templates/use-case.md` |
| The interview | `interview/guide.md` and `interview/templates/` |
| Criteria, hard checks, persona protocol for one artifact type | `catalog/adapters/<type>.md` (fill every field of `catalog/adapter-contract.md`) |
| Committee roles and persona cards | `catalog/decision-units.md` |
| What an agent is told | `prompts/<role>.md` |
| Deterministic checks and the tally | `scripts/checks.py`, `scripts/tally.py` |
| Test cases | `evals/<case-name>/` |

## Ground rules

- **No real company data.** Never commit knowledge-base extracts, drafts, judge reports, prices, customer names or credentials. Use fictional companies in examples and test fixtures.
- **Judges stay blind, scripts stay deterministic.** Pull requests that show a judge the round number, the diff or another judge's report, or that let a judge overrule a hard check, will not be merged.
- **Evidence over opinion.** A new criterion, check or threshold says where it comes from (a study, a documented run, a source) or is marked as a rule of thumb.
- **Generic over specific.** An adapter must make sense for a SaaS company, a service business and a publisher. Industry-specific checks are marked optional with the condition when they apply.
- **Standard library only in scripts.** `python3` 3.11+ without third-party packages, so the scripts run anywhere. The optional renderer (`render.mjs`) may use Playwright because the user installs it explicitly.
- **English** for all skill and documentation text. No em dashes. Prompts explain the why, not only the what.

## Checking your change

- Scripts: `python3 -m py_compile` on every changed file, then `python3 skills/quality-loop/scripts/checks.py --selftest` and `python3 skills/quality-loop/scripts/tally.py --selftest`.
- Skill text: `claude plugin validate .` and one run of the changed phase in Claude Code on a test project.
- The CI workflow checks script syntax, the self-tests and the plugin manifests on every pull request.

## Licensing of contributions

By submitting a pull request you agree that your contribution is licensed under the [MIT License](LICENSE) of this project.

## Code of Conduct

This project follows the [Code of Conduct](CODE_OF_CONDUCT.md). Be kind, be specific, assume good intent.
