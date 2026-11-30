# Adapter `process`

A procedure that produces output: a sales playbook or SOP executed by people (`playbook`), a flow executed by a model (`agent-flow`: a planner agent, a role-play flow, a prompt chain), or a Claude Code skill (`skill`). Two objects: the **artifact** (prompts, flow, knowledge binding, SKILL.md, playbook text) is what the optimizer changes; the **outputs** on defined cases are what judges and committees evaluate. The procedure for running artifacts is `PROCESS.md` §9.

## recognition

`playbook`: roles, phases, hand-overs, decision rules, exception paths, written for people. `agent-flow`: system prompts, tool or function definitions, question sequences, knowledge bindings, an orchestration order. `skill`: a folder with `SKILL.md` carrying frontmatter `name` and `description`. A description of a customer-facing flow of screens is `ux-flow`; a document that proposes a process is a `concept`.

## probe_scope

`playbook`: the first phase (trigger, steps, decision rule, hand-over). `agent-flow` and `skill`: the output for one case, limited to its first section, produced by running the current artifact once; the three probes vary the artifact's instructions (safe, bold, foreign) and show the resulting output.

## dimensions

| Id | Dimension | Checks (PASS when …) | Pass looks like | Fail looks like |
|---|---|---|---|---|
| P1 | **Correctness against ground truth** (`constraint`) | P1.1 every number, price, capability, name and statute in the output traces to the knowledge base or the case input · P1.2 no capability is promised that the product or the team does not have · P1.3 the output does not contradict itself across sections | | a planner quoting "CHF 15'000 for phase 1" that nothing supports |
| P2 | **Reality anchors** (`constraint` by default for the `agent-flow` variant, `heuristic` for playbooks) | P2.1 assumptions are named as assumptions, with what would confirm them · P2.2 uncertainty is stated; "we do not know this yet" is used where the knowledge base is silent · P2.3 no false precision: ranges and conditions instead of invented exact figures · P2.4 the next step to close an unknown is named | "Aufwand 6 bis 10 Tage, abhängig von der Datenlage; wir prüfen das im Kick-off." | "Projektdauer: 7,5 Wochen." |
| P3 | **Usefulness for the lead role** | P3.1 the output answers the case's question for the role that will act on it · P3.2 it is actionable: owner, next step, decision point · P3.3 the lead role would take the next step on this basis (persona verdict) | | a plan that lists phases without saying what the client decides next |
| P4 | **Robustness across cases** | P4.1 quality holds across every case, including the awkward one (missing input, an out-of-scope request) · P4.2 the samples of one case agree in substance (no coin flip between two different plans) · P4.3 missing input is handled by asking or by a stated assumption, never by invention | | sample 1 proposes a three-phase plan, sample 2 a product purchase |
| P5 | **Process guidance** | P5.1 it asks the right questions in the right order and does not ask what the knowledge base already knows · P5.2 the number of questions is within the brief's band · P5.3 it stays in scope and says so when a request is out of scope · P5.4 the user can steer in plain words (corrections are accepted as corrections, not as new commands) | | asking the user for the company's product list |
| P6 | **Cost and length** | P6.1 the output length is within the band · P6.2 no repetition between sections · P6.3 token or time budget per case within the brief's limit | | |
| P7 | **Playbook structure** (`playbook` only) | P7.1 every phase has entry and exit criteria · P7.2 roles and hand-overs are explicit · P7.3 decision rules are written as rules (if, then), not as advice · P7.4 exception paths exist for the two most likely failures | | "use your judgement" at the decision point |
| P8 | **Skill structure** (`skill` only) | P8.1 frontmatter valid, the description says when to use it with example phrasings · P8.2 instructions explain the why, not only the what · P8.3 no contradiction with the brain's rules · P8.4 every referenced file exists and is read at the moment it is needed | | a SKILL.md that bulk-reads a folder "to be safe" |

Skills: `skill-creator` covers structure, evals, benchmarking and description tuning; this loop adds the receiver committees, the interview-born criteria, keep-or-revert and the library. For an internal helper skill, `skill-creator`'s evals are enough; the loop pays off when the skill's output reaches customers or "good" depends on a buyer.

## hard_checks

Per sample (`catalog/seeds/process.toml`): `claims` (money, percent, number, law, cert; the case's `input.md` is an allowlist for figures the output may repeat) · `placeholders` · `required` output sections from the brief · `banned` and invented conditions · `word_count` band · `regex_count` of reality anchors (warn). The number of questions a flow asked is read by the `uses` personas from the runner's transcript, not by the script. `skill` variant additionally (`catalog/seeds/skill.toml`): `skill` type (frontmatter, name equals folder, referenced files exist, links resolve, SKILL.md length), and when an eval suite exists (`evals/` cases), the orchestrator runs `claude plugin eval` before the gatekeeper and the `eval_results` check type reads the newest `evals/results/*/aggregate-result.json` against `min` (set `key` to the score's path in the report if the default does not match); trigger accuracy stays with `skill-creator`'s description loop.

## persona_protocol

`uses` (executor, user): walk the process or use the skill with the case on the card: how many questions it asked, how long it took, where it was unclear, whether I got through without asking back, what I would have steered differently; done-when "I have the output I needed without asking a colleague". `benefits` or `consumes` (result receiver, owner): read the output for my case: does it answer my question, are my conditions met, is every figure something I could defend, would I act on it (the next step), what would I ask back; done-when "I can take the next step on this basis". Per case, per version; in pair mode the same case for both versions.

## components

Output sections (situation, phases, effort, risks, next steps) and process steps (which questions are asked, in which order, with which knowledge); component question per output section "does this section give you what you need to decide".

## execution

`claude-subagent` (one runner per case and sample, the model the real users use, no access to the spec) or `external` (the orchestrator writes `cases/<id>/input.md` and waits for `versions/vN/cases/<id>/output-s<k>.md`). Case template in `interview/templates/components.md`; four to six cases, two holdout, two samples per version, three in confirmation.

## generator_angles

The optimizer's moves on the artifact: tighten or reorder the questions; bind knowledge the flow should read before asking; add decision rules and exception paths; add reality-anchor instructions ("state assumptions", "ranges, not points"); constrain the output structure; add anchors (a good and a bad example); shorten. Round-1 candidates for a new process: `question-led` (interview first, output later), `knowledge-led` (derive from the knowledge base, confirm with the user), `template-led` (fixed output, minimal questions).

## rendering

None.

## library_seed

Dimensions above; roles `executor`, `result-receiver`, `owner`; cases per segment from the committees.

## tier2_defaults

`Delivery or domain expert` with veto on P1 and P2 (could we deliver that, at that price, in that time); `Legal` (prices, statutes); for `skill`: `Maintainer` (structure, token cost, no violation of the brain's rules).
