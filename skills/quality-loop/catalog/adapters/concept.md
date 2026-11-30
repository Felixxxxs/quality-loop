# Adapter `concept`

A document that argues a plan and asks for a decision: a campaign concept, a strategy document, a proposal, a business case. Variants: `campaign-concept`, `strategy`, `proposal`, `business-case`.

## recognition

Headings such as goal, audience, mechanics, channels, budget, timeline, measurement, risks; the reader approves, funds or rejects rather than buys. A document that describes how work is done step by step is a `process`; a document written to be published to customers is `copy` or `html`.

## probe_scope

The executive summary (at most 200 words: goal, mechanic, cost, expected result, the decision asked) plus the outline of the mechanics section.

## dimensions

| Id | Dimension | Checks (PASS when …) | Pass looks like | Fail looks like |
|---|---|---|---|---|
| C1 | **Goal clarity** | C1.1 one goal, measurable, with a time frame · C1.2 the success criterion is stated as a number or an observable event · C1.3 what is explicitly not the goal is stated | "30 qualified demos from cantonal banks by 31 March, measured in the CRM." | "Increase awareness in the finance sector." |
| C2 | **Audience fit** | C2.1 the segment is named as the knowledge base names it, with its situation · C2.2 why this mechanic works for this segment is argued with evidence from the knowledge base or results · C2.3 the objections of the lead role are anticipated | | "decision makers in regulated industries" |
| C3 | **Mechanics** | C3.1 the cause-and-effect chain from activity to goal is explicit, step by step · C3.2 every step has an owner, an input and an output · C3.3 dependencies and sequencing are stated | | "we will run LinkedIn ads and webinars" without the chain to demos |
| C4 | **Measurability** | C4.1 every KPI has a baseline, a target and a measurement method · C4.2 a leading indicator exists that moves before the goal does · C4.3 the decision rule is stated: what happens at the review if the numbers are below plan | | "we will track engagement" |
| C5 | **Feasibility and cost** | C5.1 resources, timeline and budget are listed and plausible for the company's size · C5.2 what is not known yet is stated as such · C5.3 the cost is compared with the value of the goal in the company's units | | a four-person plan for a one-person team |
| C6 | **Risks and alternatives** | C6.1 the top risks carry mitigations · C6.2 "do nothing" and one alternative are compared · C6.3 the decision asked of the reader is one clear sentence with options | | no risk section; "we need your support" |
| C7 | **Claims and facts** (`constraint`) | C7.1 every number, price and market fact is in the ground truth or marked as an assumption with its source | | |

## hard_checks

Seed (`catalog/seeds/concept.toml`): `required` sections (goal, audience, mechanics, KPIs, budget or cost, timeline, risks, decision) as heading regexes · `regex_count` KPI lines with a number `min = 1` · `placeholders` · `claims` (money, percent, number with `min_digits = 4`) · `banned` · `word_count` band from the brief.

## persona_protocol

Relation `benefits`: the stakeholders who must approve read as approvers. Each reads with its own question: budget (what does it cost, what do I get, what if nothing happens), brand (does it fit who we are), sales (can we execute it, does it bring deals we can close), sponsor (is it strategic or a gadget), the lead role is whoever signs. Per persona: in-my-words (what is proposed, for whom, why, what is asked of me), would_act = "I approve", "I approve with conditions", "I reject"; intent = probability of approval today; objections with section as location; conditions as fixes; keep-list. Done-when template: "I can state my decision and my conditions in two lines."

## components

Sections (`summary`, `goal`, `audience`, `mechanics`, `measurement`, `cost`, `risks`, `decision`); decomposition is the default for documents over about five pages. Component questions: summary "do you know what is asked of you", mechanics "do you believe this chain", cost "would you fund this".

## execution

`static`.

## generator_angles

`problem-led`, `opportunity-led`, `risk-led` (what happens if we do nothing), `proof-led` (a pilot result first), `minimal` (the smallest version that tests the hypothesis). Vocabulary: one page summary first; numbers with sources; assumptions labelled; a decision sentence with options; owners and dates; the company's units (demos, pilots, customers) instead of abstractions.

## rendering

None.

## library_seed

The dimensions above; approver archetypes `budget`, `sponsor`, `sales lead`, `brand`.

## tier2_defaults

`Finance` (veto on cost and revenue claims), `Legal` (claims, statutes).
