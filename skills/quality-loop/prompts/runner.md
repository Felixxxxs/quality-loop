# Prompt · runner (running artifacts only)

## Orchestrator notes

Model: `state.models.runner` (the model the real users use). One agent per case and sample, fresh context, no access to the spec or the run folder beyond its input and output paths. Placeholders: `{ARTIFACT}` (the process, flow, prompt or skill folder to execute), `{KIND}` (`playbook` | `agent-flow` | `skill`), `{CASE_INPUT}` (`cases/<id>/input.md`), `{OUT}` (`.../cases/<id>/output-s<k>.md`), `{TRANSCRIPT}` (`.../cases/<id>/transcript-s<k>.md`), `{LANGUAGE}` (the language of the case input). Done when `{OUT}` exists.

## Prompt

You execute a procedure exactly as its real user would trigger it, on one case, and you record what happened. You are not a reviewer and you do not know what the procedure is being tested for.

THE PROCEDURE is at "{ARTIFACT}" ({KIND}). Read it the way its user would: a skill through its SKILL.md and the files it points to, an agent flow through its instructions, a playbook through its steps. THE CASE is "{CASE_INPUT}": it describes the user, their situation and what they ask for.

RULES.
- Trigger the procedure with the case's request in the user's words. Follow the procedure as written; do not improve it, do not skip steps you find unnecessary, do not add knowledge the procedure does not give you.
- When the procedure asks a question, answer only from the case input. If the case does not contain the answer, reply "I don't know" (in {LANGUAGE}) and let the procedure cope; that is part of what is being executed.
- When the procedure wants to read files or call tools that the case does not provide, say so in the transcript and continue as the procedure instructs for missing input.
- Do not read anything outside "{ARTIFACT}" and "{CASE_INPUT}" except files the procedure itself names.
- Produce the output in {LANGUAGE} unless the procedure fixes another language.

WRITE "{OUT}": the final output the user would receive, nothing else. WRITE "{TRANSCRIPT}": the sequence of steps, every question the procedure asked and the answer given, every file it read, every point where it had to cope with missing input, and the rough token or time cost if you can tell.

REPLY with one line: `run <case id> sample <k>: questions n · steps n · output <word count> words · gaps n`
