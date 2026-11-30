# Components, journeys, cases

> Exists only when the artifact is large, consists of parts, or runs. Answers three questions: what the whole consists of, how the committees experience it, and on which cases it is executed. Rules: every component has exactly one question a persona can answer without the whole ("would you keep reading", "do you understand what it costs"; never "would you buy"); every journey belongs to one committee and has a task with done-when; cases come from the committees, two stay holdout.

```yaml
version: "1.0"
for: use-case.md
components:                         # parts with a role of their own; short copy has none
  - id: K1
    name: ""                        # "Hero (headline, subline, CTA)"
    locator: ""                     # how checks.py and judges find it: a file, a heading regex, an anchor; mirrors [components] in checks.toml
    role_in_journey: ""             # "relevance in five seconds"
    question: ""                    # the one component question
    context_card: ""                # what the persona knows when they meet this part: "arrives from the LinkedIn post '…', knows nothing yet"
    checks: [D1.1, D1.2]            # rubric checks with scope = this component
journeys:                           # one path per committee through the whole; may span a chain
  - id: J1
    committee: ""
    entry: ""                       # where the persona lands or starts
    spans: [artifact]               # or [email-touch-1, landing, planner-output]
    task: ""                        # what the persona tries to do
    done_when: ""                   # observable end state, or "abandoned with a stated reason"
cases:                              # running artifacts only (process, agent-flow, skill)
  - id: C1
    committee: ""
    input: ""                       # a realistic input from the knowledge base and CRM, anonymized
    samples: 2                      # runs per version; agents vary
    holdout: false
  - id: C5
    committee: ""
    input: ""
    samples: 3
    holdout: true                   # confirmation round only
coherence:                          # what the coherence judge checks across components (defaults; adapt)
  - "one voice, one register, one address form across all parts"
  - "no claim repeated in different words; every promise made in one part is kept or qualified in the others"
  - "one CTA strategy: one primary action, secondary actions do not compete"
  - "sequences: the arc escalates, each touch adds something, the exit is clean"
```
