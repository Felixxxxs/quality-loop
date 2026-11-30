# Gate and stop rules

> Written in Block F; thresholds are proposals, confirmed in F and adjusted once at H2, never afterwards. The math behind every line: `PROCESS.md` §12.4.

```yaml
version: "1.0"
gate:
  hard_checks: all_pass                  # after repair; running artifacts: every sample
  gatekeepers: no_veto                   # Tier 2: no veto on their named checks
  must_pass_dimensions: all_checks_pass  # dimensions with layer: constraint
  soft_dimensions: pass_ratio >= 0.80    # dimensions with layer: heuristic, each
  coherence: pass                        # only when components.md exists
  receivers:
    committee_pass: all                  # per committee: lead would act, budget sees the value, no open severity-3 entry from any member
    intent_median: 70                    # over all Tier-1 personas; a floor, not the optimization signal
    committee_floor: 55                  # no committee's median intent below this
    open_severity_3_shared_by_2: 0       # no blocker seen independently by two personas
    message_match: "P - 1"               # personas whose in-my-words match the card's intended message
    cases: majority_per_committee        # running artifacts
  beat_reference: false                  # true: the final version must win the committee pair comparison against versions/v0
  comparator: never_lost_to_previous     # guaranteed by keep-or-revert; on a tied committee verdict the comparator decides (two calls, swapped)
  confirmation: true                     # the gate must hold again with fresh agents; running artifacts: on the holdout cases
  human_signoff: interactive             # interactive | autonomous
stop:
  max_rounds: 4                          # round 1 = breadth, 2 to 4 = depth
  candidates_round_1: 3
  component_loops: 2                     # per run
  variants_per_component: 4
  plateau: 2                             # rounds without a committee win and without a newly passed check
  changes_per_round: 3
  budget_agent_calls: 90
```
