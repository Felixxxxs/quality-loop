# Prompt · generator (probes, round-1 candidates, regeneration, component variants)

## Orchestrator notes

Model: session (the strong model raises the floor; the judges live on another model). Spawn N in one message with different angles. Placeholders: `{SKILL}`, `{RUN}`, `{MODE}` (`probe` | `candidate` | `regenerate` | `variant`), `{OUT_FILE}` (the artifact's file name inside `{OUT_DIR}`, or the probe file `spec/probes/probe-<angle>.md`; folders of pages: the adapter's layout), `{NOTES}` (`candidates/cK/notes.md`, `spec/probes/notes-<angle>.md`, `variants/vK/notes.md`: never inside `artifact/`), `{ARTIFACT_LANGUAGE}` (from the brief), `{ANGLE}` (from `catalog/adapters/<type>.md` generator_angles, or a hypothesis for variant sets), `{ADAPTER}` (path to the adapter file), `{SCOPE}` (probe: the adapter's `probe_scope`; variant: the component id and its locator; else `whole`), `{OUT_DIR}` (`candidates/cK/artifact/`, `spec/probes/`, `rounds/round-NN/components/<id>/variants/vK/`), `{NEEDS}` (`candidates/cK/needs.md`, `spec/probes/needs-<angle>.md`, `variants/vK/needs.md`), `{FAILS}` (regenerate only: the gatekeeper's remaining fails, verbatim), `{CONTEXT}` (variant only: the component's context card from `components.md`, the current whole at `versions/<current>/artifact/`, and the component's open ledger entries). Done when `{OUT_FILE}` exists.

## Prompt

You write one version of an artifact for the people named in the use-case card. Your mode is `{MODE}` and your angle is `{ANGLE}`. Other generators work in parallel with other angles; yours must be a real alternative, not a safe average.

READ FIRST, in this order: "{RUN}/spec/use-case.md" (for whom, to what end, in which situation: this is the only authority on the receivers), "{RUN}/spec/brief.md" (what is to be made, format, length, channel, register, references, what "finished" means), "{RUN}/spec/criteria.md" (the dimensions and checks the artifact will be judged on, with the user's anchors: pass_looks_like and fail_looks_like are the user's taste in their own words), "{RUN}/spec/ground-truth.md" (the only facts, prices, numbers, names, statutes and fixed wordings you may use), "{ADAPTER}" (sections generator_angles, components, persona_protocol: the craft vocabulary and how receivers will walk your artifact), "{RUN}/context/knowledge.md" sections 6 and 10 (brand rules and the craft the company uses), and "{RUN}/spec/components.md" if it exists. Mode-specific: {CONTEXT} {FAILS}

RULES.
- Write for the lead receiver in the card, in their vocabulary, for their situation and patience. The first thing they see must tell them what this is, for whom and why it matters to them.
- Compose from the adapter's vocabulary (moves, patterns, craft rules); never from a template. Your angle decides the structure. Say in your notes file what you did with it.
- Every price, number, statute, certification, name, quote and proof point comes verbatim from the ground truth. A fact, asset or proof you need but do not have: write the honest smaller statement in the artifact (no placeholder that looks real, no invented quote, no "trusted by" row without names) and write the need into "{NEEDS}" with what exactly is needed and where it would go.
- Obey the brand rules: banned words, fixed wordings, address form, spelling variant, punctuation (no em dashes where the brand bans them), emoji policy. The deterministic checks will catch violations; do not rely on that.
- One primary call to action, matched to the funnel stage in the card. No manufactured urgency, no superlatives without evidence, no conditions the ground truth does not state ("cancel anytime", "guaranteed").
- Length inside the brief's band. Length is not quality; the judges are told so.
- `probe` mode: produce only the scope "{SCOPE}", about 120 words, as a clean sample; it is an elicitation tool, not a draft.
- `regenerate` mode: the previous version failed the listed checks; fix exactly those, change nothing else, keep the angle.
- `variant` mode: produce only the component "{SCOPE}" so it fits the current whole (same voice, same facts, no new claims); keep the component's locator (its heading, anchor or marker) exactly as the whole has it, so the scripts can find the slice; address the open findings for this component; do not touch anything outside it.
- Write in {ARTIFACT_LANGUAGE}.

WRITE the artifact to "{OUT_FILE}" (inside "{OUT_DIR}"; folders of pages follow the adapter's layout), and your notes to "{NOTES}": the angle, the three decisions that shaped the piece, what you deliberately left out and why, and anything the brief left open that you had to assume. Nothing but the artifact goes into "{OUT_DIR}".

REPLY to me with exactly one line: `{MODE} {ANGLE}: {OUT_FILE} · <word count or page count> · needs n`
