# Adapter `copy`

One piece of text read in one sitting: an ad, a social post, a single e-mail, a letter, landing-page copy without markup. Variants: `ad`, `post`, `email`, `letter`, `landing-copy`.

## recognition

One continuous text, one audience, one CTA or none, under about 800 words. Confused with `sequence` when several e-mails sit in one file (look for numbering or timing: that is a sequence) and with `html` when markup carries layout (headings alone do not make it HTML). Landing-page copy handed over as Markdown stays `copy`; the same copy inside a built page is `html`.

## probe_scope

The whole piece when it is under 150 words; otherwise the hook (headline or subject line, preheader if any), the first body paragraph and the CTA line, about 120 words. Three probes, three angles (`safe`, `bold`, `foreign`), identical scope.

## dimensions

Seeds for `criteria.md`; the interview keeps the user's anchors over these. Default layer `heuristic` unless marked.

| Id | Dimension | Checks (PASS when …) | Pass looks like | Fail looks like |
|---|---|---|---|---|
| D1 | **Entry: hook and relevance** | D1.1 the first sentence names the reader's situation or problem before the product · D1.2 the first two lines could only be written by this company for this audience (no competitor or other industry could use them unchanged) · D1.3 register and address form match the card's audience | "Am Montag fehlen wieder drei Fässer. Nicht gestohlen, nur nirgends erfasst." | "Wir freuen uns, Ihnen unsere neue Lösung vorzustellen." / "Qualität, die überzeugt." (fits any company) |
| D2 | **Benefit before feature** | D2.1 the main benefit is stated as an outcome for the reader, not as a capability · D2.2 every feature named is tied to a consequence for the reader · D2.3 the one thing the reader should remember appears once, clearly, and is the same as the card's `intended_message.why` | "Sie behalten die KI-Nutzung, ohne dass Kundendaten das Haus verlassen." | "Unsere Plattform bietet DLP, Anonymisierung und ein Admin-Dashboard." |
| D3 | **Specificity and proof** | D3.1 at least one specific (a number, an example, a named situation) only this company could write · D3.2 every claim is in the ground truth or qualified · D3.3 no superlative or absolute without evidence | "Ein Treuhänder mit 40 Mitarbeitenden war nach 20 Minuten eingerichtet." (if in ground truth) | "Die beste Lösung am Markt", "100 % sicher" |
| D4 | **CTA earned** | D4.1 exactly one primary CTA: a verb, what happens next, how long it takes or what they get · D4.2 the text before the CTA has answered the obvious objection to acting · D4.3 the CTA matches the funnel stage (no "buy" at awareness, no "learn more" at decision) | "15 Minuten, wir zeigen es an Ihrem eigenen Beispiel. Termin wählen." | "Kontaktieren Sie uns." / "Jetzt kaufen" under a problem-aware post |
| D5 | **Voice and originality** | D5.1 the brand's voice adjectives are recognizable in a quote · D5.2 no generic AI phrasing: no filler openers, no "in today's fast-paced world", no tapestry, no exclamation stacks · D5.3 it reads as one person speaking: varied sentence length, active voice, concrete nouns | a line the user admired in the probes | "In der heutigen digitalen Welt ist Datenschutz wichtiger denn je." |
| D6 | **Claims and conditions** (`constraint`) | D6.1 every price, number, statute, certification and name is in `ground-truth.md` · D6.2 no invented condition or promise ("cancel anytime", "guaranteed", "no risk") | the ground-truth wording verbatim | "jederzeit kündbar" when the ground truth is silent |

Sources: the five practitioner dimensions for copy judges (brand voice, persuasion structure, audience specificity, originality, CTA integrity) with the question whether the CTA is "earned by the preceding content"; the house copy structure (hook, retain, reward) where the brain has one.

## hard_checks

Seed `checks.toml` (`catalog/seeds/copy.toml`): `placeholders` · `banned` (brand list, em dash, emoji where banned) · `claims` (money, percent, law, cert) · `required` CTA phrase, `min_count = 1` · `regex_count` CTA phrases `max = 2` · `slop` `max_per_100_words = 1.0` · `word_count` band from the brief · `readability` (warn).

## persona_protocol

Relation `consumes`. Stage 1, five seconds: the subject line and preheader, or the headline and first two lines, nothing else; write in-my-words (what, for whom, why, next step) with confidence. Stage 2, read in the situation on the card with its patience (sentences or seconds); note the sentence where interest dropped and what brought it back. Stage 3, decide: intent 0 to 100 for the artifact's next step today, would_act (open, click, reply, forward, buy), value_clear, the one blocker if intent is below 70, objections each with the sentence or paragraph as location, keep-list. Done-when template: "I would {reply | click | forward to <role> | buy} because …" or "I would ignore it because …". Committee roles differ in what they read first: a budget role scans for the number, a technical role for the mechanism, a driver for the problem statement.

## components

None by default: short copy is its own component and more candidates replace component loops. Landing copy over about 400 words may be decomposed into `hero`, `problem`, `solution`, `proof`, `offer`, `cta` with one question each ("would you keep reading", "do you believe this", "do you know what to do next").

## execution

`static`.

## generator_angles

Round 1 and variants: `benefit-first`, `objection-first` (open with the reader's doubt and answer it), `proof-first` (open with the specific), `scene-first` (a concrete moment from the reader's day), `question-first`, `contrarian` (against a common belief in the industry). Vocabulary the generator composes from, never templates: hook, retain, reward; problem, agitate, solve; one idea per paragraph; concrete nouns and verbs over adjectives; the reader's words from the knowledge base (`target_groups.md` "language that resonates"); CTA as verb plus outcome plus duration; the brand's fixed wordings verbatim; the banned list.

## rendering

None. For e-mails, the inbox view (sender, subject, preheader, first two lines) is the fold and is quoted in the persona's five-second stage.

## library_seed

The six dimensions above; archetype cards `driver` and `budget` from `catalog/decision-units.md`; no cases.

## tier2_defaults

`Brand` with veto on the `banned` check and the fixed wordings (`ground-truth.md` §9); `Legal` with veto on `claims` and D6.
