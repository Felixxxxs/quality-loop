# Test cases

Three cases in the layout `claude plugin eval` reads (`prompt.md` with its settings block, `case.yaml`, `graders/`, `files/` placed by `place-files.sh`). Every prompt starts with the plugin form of the command (`/quality-loop:quality-loop <mode> …`), because the skill has `disable-model-invocation: true` and runs only when the message starts with its command.

Run from the repository root, with the gated tools and the scaffold scripts enabled (both are off by default):

```bash
claude plugin eval . --scaffold --allow-tools Bash Write Edit --judge-model sonnet --runs 1
```

`--allow-tools` grants Bash, Write and Edit to the runs (the define case spawns sub-agents through the Agent tool, which is not gated); `--scaffold` runs each case's `place-files.sh` (it only copies the fixture into the sandbox); `--judge-model` sets the model of the `llm` graders; `--runs 1` keeps the cost low (the default is 3 runs per case, plus a no-plugin baseline arm). Results land in `evals/results/<timestamp>/` (`aggregate-result.json`, `report.html`), which the repository ignores.

| Case | What it checks |
|---|---|
| `define-stops-at-h0-with-ambiguity` | Phase 0 on a brain with two products and two segments: the knowledge scan and the asset analysis exist, the use-case card carries provenance, H0 asks which product and which segment instead of guessing, nothing is generated |
| `check-mode-flags-invented-price` | `check` mode on an HTML pricing page: the wrong price, the placeholder and the invented condition are flagged, rendering is reported as not measured, the asset is not edited |
| `status-mode-changes-nothing` | `status` on a stopped run: scoreboard, gate lines, open backlog items and the blocked question are reported; no write, no edit, no sub-agent |

The fixtures are fictional (Kellerwerk GmbH). The same prompts can be run by hand with a sub-agent per case; `skill-creator`'s workspace layout is a sibling folder outside this repository.
