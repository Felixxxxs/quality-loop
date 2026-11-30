# Panel

> Written in Block B from `context/knowledge.md` with `catalog/decision-units.md`; frozen at H1, corrected once at H2 (version 1.1). Two tiers with different rights. **Tier 1, receivers**: the objective function; they rank, pair-compare and decide keep-or-revert through their committees. **Tier 2, gatekeepers**: constraints; they check only their named veto checks, have a veto there and no vote anywhere else. Every card is handed to its agent verbatim: write it in the first person, in the receiver's own vocabulary, with the scepticism the role brings. Nobody on the panel wants to like the artifact.

```yaml
version: "1.0"
for: use-case.md
tier1:
  committees:
    - id: ""                        # "cto-mittelstand", "buyer-social-reader"
      segment: ""                   # as the card names it
      industry: ""                  # or empty
      kind: ""                      # b2b-committee | b2c-unit | process-roles
      members: [P01, P02, P03]      # three to five; exactly one with lead: true
tier2:
  gatekeepers: [G01]                # one to three
```

## Tier 1 · receiver cards

### P01 · <role>, <organisation type>

- **committee:** `<id>` · **role:** driver | budget | user | technical | procurement | sponsor | buyer | co-decider | influencer | executor | result-receiver | owner · **lead:** true | false · **relation:** consumes | uses | benefits
- **Who I am.** Role, organisation, size, tools, prior knowledge, vocabulary. What I already know about this company and its competitors.
- **Situation.** Device, moment, what I was doing, how I arrive (channel, query, referral), my patience in pages, seconds or sentences.
- **Decision procedure.** What I look at first, what makes me keep reading, what makes me stop, who I have to convince afterwards.
- **Evaluation criteria.** What "good" means for me; my red lines; what earns my trust; what makes me leave.
- **Task.** The one task I pursue with this artifact, with **done when**: the observable end state. (Journey id from `components.md` or, for running artifacts, my case ids.)
- **Objections I usually raise.** Three to five, in my words, from the knowledge base and lost deals.
- **What would convince me.** The proof, the wording, the offer.
- **Industry context.** Vocabulary, buying occasions, competitors I compare with, lost-deal reasons for my industry (only in multi-industry panels).

### P02 · …

## Tier 2 · gatekeeper cards

### G01 · <role> (Legal | Brand | Client | Delivery lead | Maintainer)

- **veto_on:** [C3, C4, D4.2]      # check ids from checks.toml and criteria.md; nothing else
- **Who I am and what I protect.** The rules I apply, verbatim where they exist (statutes, brand §, delivery limits).
- **How I check.** Literal, no taste. What counts as a violation, what counts as repaired.
- **Outside my veto.** I may note findings; they carry weight 1 and no vote.
