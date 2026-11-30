# Brief

> Written in Block A. The card (`use-case.md`) says for whom and to what end; the brief says what is to be made and what "finished" means to the client. Judges read the card, not the brief; the generator, the optimizer and the holistic judge read both.

```yaml
status: draft                       # draft | frozen (set at H1)
artifact:
  kind: ""                          # from the card
  format: ""                        # Markdown, HTML, plain text, folder of pages, prompt, skill folder
  channel: ""                       # where it appears or is sent
  language: ""                      # with register: "de-CH, Sie"
  length: ""                        # band: "120 to 180 words per touch", "one screen above the fold"
  fixed_by_medium: []               # subject line limits, platform rules, character caps
status_quo: ""                      # versions/v0 | none; one line on its state
references:
  model: ""                         # one piece the user admires, with the reason; vocabulary only, never copied; not the beat_reference (that is versions/v0)
  competitor: ""                    # the piece the artifact competes with
finished_when: ""                   # the client's own sentence
runs: false                         # true for process, agent-flow, skill
execution:                          # only when runs: true
  mode: ""                          # claude-subagent | external
  runner_model: ""                  # the model the real users use
  where_outputs_go: ""
notes: []                           # anything else the client said that the generator must know
```
