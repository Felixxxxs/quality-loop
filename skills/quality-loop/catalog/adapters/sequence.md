# Adapter `sequence`

Several touches in order to one audience: an outreach campaign, a nurture or onboarding drip, a re-engagement series. Variants: `outreach` (cold, 3 to 5 touches), `nurture` (warm, 3 to 7), `onboarding`, `re-engagement`. Two to seven touches; more is a programme, not a sequence.

## recognition

Numbered or timed touches (`Touch 1`, `E-Mail 2`, `Tag 5`), one audience, an arc (opener, follow-ups, break-up or close). One e-mail alone is `copy`; a sequence rendered as HTML e-mails is still `sequence` for the arc and uses `html` checks per touch when markup matters.

## probe_scope

Touch 1 (subject line, body, CTA) plus a one-line arc plan: number of touches, timing, the angle of each touch. Three probes, three angles.

## dimensions

Per touch, the `copy` dimensions D1 to D6 apply with `scope: <touch id>`. On top, for the whole:

| Id | Dimension | Checks (PASS when …) | Pass looks like | Fail looks like |
|---|---|---|---|---|
| S1 | **Arc: escalation and value per touch** | S1.1 every touch adds something new (an insight, a proof, a resource, an offer); no touch is only a reminder · S1.2 the angle changes along the arc (problem, proof, offer, exit) and the ask grows with it · S1.3 the last touch exits cleanly: no guilt, the door stays open, a way to say "not now" · S1.4 timing is stated per touch and plausible for the channel and the segment | Touch 2 opens with an observation about the reader's industry that touch 1 did not make | "Ich wollte nur kurz nachfassen, ob Sie meine letzte Mail gesehen haben." |
| S2 | **Coherence across touches** (`constraint` when `components.md` exists; otherwise part of the coherence judge) | S2.1 one voice, one register, one address form in every touch · S2.2 the promise and every number are identical across touches · S2.3 subject lines are distinct and each touch stands alone when read first · S2.4 references to earlier touches are correct (the right day, the right attachment) | | touch 3 quotes a price touch 1 never named |
| S3 | **Ask mechanics** | S3.1 exactly one ask per touch · S3.2 the early asks are low-friction (a one-word reply, a yes or no), the later ones heavier (a call, a pilot) · S3.3 every ask says what happens after the reply (who answers, how fast) | "Antworten Sie mit ‹ja›, ich schicke die zwei Seiten." | two CTAs in touch 1: "book a demo" and "download the whitepaper" |

## hard_checks

Seed (`catalog/seeds/sequence.toml`): `sequence` type (`touch_pattern` default, `min = 2`, `max = 7`, `each_has` = subject line pattern and ask pattern) · `placeholders` · `banned` · `claims` · `slop` · `word_count` band for the whole · `regex_count` of empty reminders ("nur kurz nachfassen", "just following up") `max = 0` · invented conditions (warn). Add in Block D when they apply: per-touch `word_count` bands on component scopes (outreach 60 to 160 words, nurture 120 to 300) and a `required` opt-out line for mass mailings.

## persona_protocol

Relation `consumes`, as a timeline. The persona receives touch 1 in the situation on its card (inbox, moment, unread count, who else is competing for attention), decides open, ignore, reply or unsubscribe from the inbox view (sender, subject, preheader), then reads if opened; then touch 2 after the stated delay, remembering touch 1 as well as a busy person would; and so on. Per touch: in-my-words after the first touch, the action taken, the objection that stopped the reply, what would have made them reply. Over the sequence: the touch at which they replied or left for good, intent for the artifact's goal, keep-list. Done-when template: "I replied or booked by touch n" or "I unsubscribed or ignored for good at touch n because …". Committee roles react differently to the same sequence: that difference is the point.

## components

Touches are the default decomposition; each touch decomposes into subject, opener, body, CTA for component loops. Component question per touch: "would you open this (subject), would you read on (opener), would you reply (CTA)". A chain upstream or downstream (the landing page the touch links to, the planner output it promises) may be added to the journey so the committee judges the promise and the delivery together.

## execution

`static`.

## generator_angles

Arc angles for round 1: `problem-led` (touch 1 names the pain, touch 2 proves it, touch 3 offers), `insight-led` (an observation about the reader's industry first), `proof-led` (a result first), `give-first` (a useful resource before any ask), `question-led`. Vocabulary: subject lines that name the reader's world, not the sender's; one ask per touch; pattern interrupts between touches (format, length, a question, a resource); the "PS" line for the secondary thought; timing patterns (day 0, 3, 7, 14); the break-up touch as a courtesy, not a trick.

## rendering

None. The inbox view (sender, subject, preheader) is quoted as the fold of every touch.

## library_seed

Dimensions above; archetype committee `driver` (lead at outreach), `budget`, `technical`; no cases.

## tier2_defaults

`Brand` (banned list, fixed wordings), `Legal` (claims; sender identity, opt-out and consent rules of the channel), `Delivery` (what the sales team can actually offer: meeting lengths, pilots, prices, response times).
