# Phase 1 · The interview

The interview turns the user's intent into a specification a blind judge applies without asking back. It is a **delta to the use-case card**: what Phase 0 proved is shown and confirmed, never asked again. Six blocks, two to four questions per message, in the user's language, with a short reflection after every block ("So the committee is …, the lead role is …, correct?"). The user is usually the founder or the owner of the artifact and knows the business better than the knowledge base; the knowledge base is the default, the user is the authority.

Depth (`--depth`): `deep` runs every block fully (20 to 30 questions); `standard` runs A to D fully, E with three angles, F as one confirmation message with defaults; `quick` loads the library and asks only what changed. Skip any question whose answer the card or the library already holds; say that you skipped it and why.

## Block A · Mandate (perspective: the client)

Writes `spec/brief.md` from `interview/templates/brief.md`.

1. Show the card. "Is this right: product X, for audience Y, the artifact is Z, the goal is that the receivers do W, done when V?" Correct in place; provenance `asked`.
2. Format, length, channel, language, register (address form), anything fixed by the medium.
3. Status quo and references: the current version (already in `versions/v0`), one model the user admires (a competitor's page, a campaign, a document), one competitor the artifact will be compared with. References feed the generator's vocabulary and the challenge block; they are never copied. `beat_reference` is something else: the Tier-1 committees pair-compare the final version against the current version (`versions/v0`) in the confirmation round.
4. What "finished" means to the user: the one sentence they would say when signing off.
5. Does the artifact run (a process, an agent, a skill)? If yes: how it is executed today (where, by whom, on which model), whether the loop can execute it (`claude-subagent`) or has to wait for outputs (`external`), and where its outputs go.

## Block B · The decision unit (perspective: the market)

Writes `spec/panel.md` v1 (`interview/templates/panel.md`) and the journeys and cases in `spec/components.md` (`interview/templates/components.md`). Build the proposal first, then ask; never ask the user to invent personas from nothing.

1. Propose the committees from `context/knowledge.md` with `catalog/decision-units.md`: per segment or industry in the card, the three to five roles that decide at this funnel stage, the lead role, each role's pains, objections, vocabulary and lost-deal reasons from the knowledge base. Show them as a table. "Strike, add, correct."
2. Situation at consumption per lead role: device, moment, what they were doing, prior knowledge, patience in pages, seconds or sentences, how they arrive (channel).
3. Internal gatekeepers: who has a veto and on what (Legal on prices and terms, Brand on voice, the client on scope, the delivery lead on what can be promised). One to three cards, each with named veto checks.
4. Running artifacts: one or two realistic cases per committee (an input a real prospect of that segment would give), from the knowledge base and the CRM, anonymized; two of them will be holdout.
5. Chains: is there an artifact before (the promise) or after (the delivery) this one that the committee should see together with it?

## Block C · Quality by example (perspective: practice)

Writes `spec/criteria.md` v1 (`interview/templates/criteria.md`), seeded from the adapter catalog.

1. Two examples the user admires and one they reject, each with the reason in one sentence. Ask for the artifact of the same kind where possible. The reasons become the first candidate checks.
2. **Three probes.** Spawn three generators (`PROCESS.md` §4.3) with the angles `safe` (the obvious, competent version), `bold` (a risky angle the user may hate), `foreign` (a style from another industry or register). Show them one after the other. For each: thumb up or down, and two sentences: what is right, what is wrong. Write the reactions under the probe.
3. Distil. For every reaction, write the trait as a check question: "the bold one is too loud, but the opening is right" becomes `D1.2 Does the first sentence name the reader's problem before the product?` with the probe's opening as `pass_looks_like`, and `D3.1 Does the text avoid superlatives and exclamation?` with the loud line as `fail_looks_like`. Keep the user's words in the anchors. Read the candidate checks back; the user confirms, merges or drops.
4. Group the checks into three to six dimensions; give each dimension a name a judge understands without the interview. Mark what is taste rather than a checkable question and move it to the persona cards (as "what convinces me", "what makes me leave").

Why this block matters most: people find their criteria while judging real outputs, not in the abstract (criteria drift). Three deliberately different probes surface the silent criteria before anything is frozen; three to six labelled examples are enough for a judge to calibrate, if the anchors keep the user's words.

## Block D · Limits (perspective: the rulebook)

Writes `spec/checks.toml` (`interview/templates/checks.toml`, seeded from the adapter's `hard_checks` and `context/knowledge.md` §6) and `spec/ground-truth.md` (`interview/templates/ground-truth.md`, seeded from §3 and §8 of the knowledge report).

1. Brand voice and banned words: show the list from the knowledge base; add or remove.
2. Claims: which prices, numbers, statutes, certifications, names and quotes may appear. Show the ground-truth draft; the user strikes and adds. Anything not on the list is forbidden.
3. Mandatory elements: CTA, legal line, logo slot, unsubscribe, a specific wording; length bands per component; technical constraints (platform, characters, HTML rules); accessibility.
4. Confirm which checks are `required` (gate) and which only warn. HTML: the `render` check stays `required = false` unless a renderer is available (Block F); without rendering the scoreboard says "layout not rendered, not checked" and the layout checks of the judges are `UNKNOWN`.

## Block E · Challenge (perspective: devil's advocate)

Completes `spec/criteria.md`: catalog checks the user did not name, contradictions, the trade-off order.

Five angles, each as one or two questions: **the sceptical buyer** ("what would make the lead role close the tab in five seconds?"), **the competitor** ("which claim would they attack, which gap would they exploit?"), **the lawyer or brand keeper** ("which sentence would they strike?"), **the five-second reader** ("what must the first screen say, and what must it never say?"), **the person who measures** ("what will you look at in 30 days to see that it worked?"). Then: name the adapter catalog dimensions the user did not mention and ask whether they belong in; name contradictions ("bold and safe at the same time", "short but complete") and force a ranking for the conflict case, also between committee roles ("driver before procurement", "user before budget"). The order goes into `criteria.md` under `tradeoffs` and into the panel's lead-role marks.

## Block F · Gate and operation (perspective: the operator)

Writes `spec/gate.md` (`interview/templates/gate.md`) and `spec/decisions.md` (`interview/templates/decisions.md`).

Show the defaults and ask only for deviations: must-pass set (which dimensions are constraints), thresholds, `max_rounds`, `candidates_round_1`, committee size, decomposition yes or no (components exist?), component loops, checkpoints (`interactive` or `autonomous`), the judge model (and the rule that it differs from the session model), rendering (html: available or not), work folder and in-place editing, library use, the run language, the agent-call budget with the cost estimate from `PROCESS.md` §15.

## Closing the interview

Show the spec compactly (criteria table with must-pass marks, panel table, gate list, cost estimate) and ask for the freeze (H1). After the freeze the spec changes only at H2 (version 1.1) and never afterwards. Changes the user wants later are a new run that starts from the library.

## Question bank (use when a block needs more)

- Who else sees this before the receiver does (an assistant, a procurement portal, a spam filter, a designer)?
- What happened the last time something like this went out: what worked, what did not, what did people reply?
- Which word must appear, which word must never appear?
- If the receiver could ask one question after reading, what would it be, and does the artifact answer it?
- What does the receiver believe about you before reading, and what should they believe after?
- What is the cost of a false promise here (legal, trust, delivery)?
- Who signs the final version, and what do they look at first?
