# Use-case card

> The first file of the spec and the reference for every prompt. Generator, judges, personas and comparator read "for whom, to what end, in which situation" from here, never from the brief. Confirmed at H0 (`state.use_case_confirmed: true`); a field may change afterwards only at H2 with a version bump. Every field carries its provenance: `kb` (quoted from the knowledge base), `asset` (quoted from the artifact), `inferred` (derived; must be confirmed), `asked` (the user said so).

```yaml
use_case:
  product: ""                       # exactly one product or offer; several in the knowledge base → asked
  audience:
    segments: []                    # one or more segments as the knowledge base names them; "all" → one committee per segment
    industries: []                  # B2B: industries, one committee each when more than one (cap 3, then prioritize)
  artifact:
    kind: ""                        # copy | sequence | html | concept | ux-flow | process | variant-set | generic
    variant: ""                     # process: playbook | agent-flow | skill; variant-set: the base kind
    what: ""                        # one line: "in-article paywall, mobile, German"
    status_quo: ""                  # versions/v0 | none
    location: ""                    # copied | in-place
  goal:
    action: ""                      # the desired action or benefit, in the receiver's terms
    done_when: ""                   # observable: "plan chosen, checkout started"
    metric: ""                      # what moves in reality: conversion, reply rate, booked meetings
    funnel_stage: ""                # awareness | consideration | decision | retention
  receivers:
    - who: ""                       # "reader arriving from a social link"
      relation: ""                  # consumes | uses | benefits
      lead: true                    # exactly one lead receiver per segment: the role that decides at this funnel stage
  situation: ""                     # device, moment, prior state, patience: "smartphone, evening, mid-article, 20 seconds"
  constraints_owners: []            # who holds a veto: Legal (prices, terms), Brand, the client, the delivery lead
  intended_message:                 # the four elements of the message-match test
    what: ""
    for_whom: ""
    why: ""                         # the problem or the gain
    next_step: ""
  chain:                            # optional: artifacts before and after this one
    upstream: []
    downstream: []
provenance:
  product: ""
  audience.segments: ""
  audience.industries: ""
  artifact.kind: ""
  artifact.variant: ""
  artifact.what: ""
  artifact.status_quo: ""
  artifact.location: ""
  goal.action: ""
  goal.done_when: ""
  goal.metric: ""
  goal.funnel_stage: ""
  receivers: ""
  situation: ""
  constraints_owners: ""
  intended_message: ""
  chain: ""                           # n/a when there is no chain; then it is not asked
sources:                            # the quotes behind kb and asset fields, one line each with path
  - ""
```

Confirmed when no field is empty or `inferred` and `checkpoints/H0.md` carries a `decision:` line.
