# Decision units: committees, B2C units, process roles

How Block B builds Tier 1 of the panel from the knowledge base. The receivers are the objective function; the committee is the unit of decision. Evidence behind the design: compact, well-separated personas beat many fine-grained ones, and more personas do not reduce persona collapse; personas specified by background, decision procedure and evaluation criteria (BDE) beat demographic descriptions; LLM personas predict rankings and surface objections usefully, absolute scores and individual reactions poorly. So: few roles that really differ in how they decide, each run in an isolated context, ranked and pair-compared, objections consumed by the optimizer, dispersion measured every round.

## 1. B2B · the buying committee

One committee per segment named in the use-case card; one per industry when the card names several (cap three, then the user prioritizes). Build only the three to five roles that decide at this funnel stage according to `sales-cycle.md` and `funnel.md`. Archetypes:

| Role | Archetype | Decides on | Typical objections | Lead at |
|---|---|---|---|---|
| `driver` | has the pain, initiates, sells internally | relevance, credibility, whether to invest their political capital | "does this solve my problem or a nearby one", "can I defend this internally" | awareness and consideration artifacts: ads, posts, outreach, landing pages |
| `budget` | economic buyer: ROI, the alternative "do nothing", total cost | value, price logic, risk of the vendor | "what does it cost for us", "why not wait", "who else uses it" | pricing pages, offers, business cases |
| `user` | works with it daily | friction, time, whether it fits the routine | "another tool", "will it slow us down" | onboarding, product tours, playbooks, process outputs |
| `technical` | IT, security, data protection, integration | architecture, data flows, failure modes, compliance | "where is the data", "what happens when it is down", "does it fit our stack" | security and architecture pages, technical references |
| `procurement` | procurement or legal: contract, price, liability | terms, comparability, vendor risk | "we need three offers", "the contract", "lock-in" | contract and pricing stages |
| `sponsor` | executive: strategic fit, timing | priority, narrative, risk to reputation | "why now", "is this strategic or a gadget" | concepts, strategy documents, executive summaries |

Rules: exactly one **lead role** per committee, the role that decides at the artifact's funnel stage (the table's last column is the default; the knowledge base's own stakeholder map overrides it, for example a finance sector where compliance holds the budget). Without the lead's yes there is no committee yes. Members get the brain's own vocabulary, pains, objections, buying occasions, competitors and lost-deal reasons; in multi-industry panels each committee gets its industry context. Internal gatekeepers (Legal, Brand, the client) are Tier 2, not committee members.

## 2. B2C · the decision unit

Per segment: the **buyer** (lead), plus **co-deciders** (partner, parent, household) and **influencers** (friends, community, reviews) when the segment knows them. Three cards are usually enough; a single buyer card is allowed for impulse purchases. The buyer's situation (device, moment, mood, what they were doing) matters more than demographics: put it on the card.

## 3. Processes, agents, skills

| Role | Relation | Judges |
|---|---|---|
| `executor` or `user` | uses | walks the process or uses the skill with a case: gets through without asking back, understands what happens, number of questions, time, friction, abandonment point |
| `result-receiver` | consumes or benefits | reads the output: correct, actionable, in the house tone, solves my problem, my conditions met |
| `owner` | benefits | accountable for the outcome through a metric: steerability, consistency across cases, cost |

Lead: the result receiver for outputs that reach customers; the executor for internal tools. Tier 2 adds the **delivery or domain expert** ("could we deliver that, at that price, in that time?") with a veto on the reality-anchor checks, and for skills the **maintainer** (structure, token cost, no violation of the brain's rules).

## 4. The card (BDE schema plus loop fields)

Every Tier-1 card carries, in the first person: who I am (role, organisation, prior knowledge, vocabulary); situation (device, moment, what I was doing, channel, patience); decision procedure (what I look at first, what keeps me reading, what makes me stop, whom I must convince next); evaluation criteria (what "good" means to me, red lines, what earns trust); task with done-when; typical objections; what would convince me. Plus the loop fields: `committee`, `role`, `lead`, `relation` (`consumes` reads in its situation; `uses` walks it with a task; `benefits` receives the result and judges whether it solves the problem under its conditions), `industry_context` where relevant. Each relation has its permitted topics; the aggregator sets aside objections outside them (`PROCESS.md` §12.3): `consumes` judges message, relevance, trust, clarity, the next step and the reading experience, never steerability or process design; `uses` judges steps, friction, errors, microcopy, time and whether the task completes, never brand voice or strategy; `benefits` judges whether the result solves the problem, its conditions, correctness and actionability, never layout or wording craft. Tier-2 cards carry `veto_on` with check ids and the rules they apply verbatim. Template: `interview/templates/panel.md`.

## 5. Deriving cards from the knowledge base

1. From `target_groups.md`: segments, ICP criteria, personas with role in the buying process, pains, triggers, objections, what they need to see, language that resonates or repels.
2. From `sales-cycle.md` and `funnel.md`: which role decides at which stage; the exit criteria of the stage the artifact serves become the done-when template.
3. From CRM overviews: lost-deal reasons by segment; recurring objections become the "objections I usually raise" lines.
4. From `competitors.md`: who the role compares with and the standard "why not X".
5. From the asset analysis: the role the artifact actually addresses; a mismatch with the card is a finding, not a reason to change the committee.
6. Missing roles: when the brain does not map a segment's buyers (for example an SME track with "buyer map open"), propose the archetypes above, mark them `(assumption)` on the card, and ask the user to confirm them in Block B.

## 6. Size, dispersion, merging

Default: one committee with three to five roles plus one gatekeeper. Two committees are justified only when their members differ in decision procedure and context, not only in label. The aggregator measures dispersion within and between committees every round; a committee without dissent is collapsed and counts as a hint that round; two committees whose objections overlapped by more than 80 % in two runs are merged in the library.

## 7. Cases for running artifacts

Four to six cases per run, from the committees: each a realistic input a prospect of that segment would give (from the knowledge base and CRM, anonymized, no personal data), with the committee that owns it; two cases `holdout: true` (confirmation round only), so the artifact is not over-fitted to its test cases. Each case runs with two samples per version, three in confirmation. Template: `interview/templates/components.md`, `cases`.
