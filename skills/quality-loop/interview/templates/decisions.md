# Decisions

> Everything the user decided for this run, with date, and the operating parameters. Read by the orchestrator at resume. Never edited by an agent.

```yaml
run_language: ""                   # the language of reports, checkpoints and the final report
operation: interactive             # interactive | autonomous
depth: standard                    # deep | standard | quick
profile: default                   # default | lite | multi-industry | agent-flow
models:
  session: ""                      # the model the orchestrator runs on (from the system prompt)
  generator: session
  judge: opus                      # never the session model; lite: sonnet
  runner: session                  # running artifacts: the model the real users use
rendering: none                    # none | render.mjs (html only; needs node + playwright)
asset_location: copied             # copied | in-place (git required)
library: use                       # use | ignore
work_folder: quality/
decisions:                         # one line per user decision, newest last
  - date: ""
    who: ""
    decision: ""
```
