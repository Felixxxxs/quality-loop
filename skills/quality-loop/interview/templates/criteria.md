# Criteria

> Written in Blocks C and E, seeded from `catalog/adapters/<kind>.md`, anchored with the user's words from the probes, completed at H2 (version 1.1). Rules: no scales; two to four checks per dimension; every check is a question a judge answers PASS or FAIL with a quoted piece of evidence; `pass_looks_like` and `fail_looks_like` are real examples, preferably the user's own words from the probes; the score of a dimension is its pass ratio. Three to six dimensions. What cannot be phrased as an evidenced question is taste and belongs to the persona cards.

```yaml
version: "1.0"
for: use-case.md
adapter: ""
dimensions:
  - id: D1
    name: ""                        # a name a judge understands without the interview
    layer: heuristic                # heuristic (score = pass ratio, gate ≥ 0.80) | constraint (every check must pass)
    checks:
      - id: D1.1
        question: ""                # "Does the headline name a benefit for the reader instead of a feature or the product name?"
        scope: whole                # whole | <component id from components.md>
        pass_looks_like: ""         # a real example, quoted
        fail_looks_like: ""         # a real example, quoted
        source: ""                  # catalog | probe-safe | probe-bold | probe-foreign | example | H2 | user
      - id: D1.2
        question: ""
        scope: whole
        pass_looks_like: ""
        fail_looks_like: ""
        source: ""
anchors:                            # added at H2: the user's yes/no answers to strict judgments, as examples
  D1.1:
    pass: []
    fail: []
tradeoffs:                          # from Block E, in order; applies when checks or roles conflict
  - "honesty before urgency"
  - "clarity before originality"
  - "driver before procurement"
taste:                              # what the user said that is not checkable; routed to the persona cards
  - ""
```
