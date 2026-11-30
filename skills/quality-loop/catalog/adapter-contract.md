# The adapter contract

The loop is the same for every artifact: understand, spec, blind evaluation, pair comparison, keep-or-revert, library. What makes it good is type-specific: the criteria catalog, the hard checks, the persona protocol, the generator vocabulary, the rendering. One skill with adapters, not one skill per type: separate skills would duplicate the mechanics and split the library. The contract below is what every adapter file in `catalog/adapters/` fills, in this order, with these headings. A field that does not apply says `none` and why.

## Entry condition (every adapter)

An artifact is suitable when all four hold: (1) it exists as text, HTML, a structured document or a description of a procedure, or can be produced as such, and a generator can rewrite it; processes are optimized through their description, never through their live execution; (2) there are nameable people who consume, use or benefit from it; (3) the desired action or benefit can be written as "done when"; (4) whether it is good can be judged by reading or walking it; what is only measurable in reality (conversion, reply rate) belongs to `calibrate`. Not suitable: video, audio, physical products, artifacts without nameable receivers, code.

## Fields

| Field | Content |
|---|---|
| `id`, `variants` | the adapter id as used in `--type`; variants as used in `--variant` |
| `recognition` | what Phase 0 recognizes the type by (file type, structure, CTA, step sequence, frontmatter); when it is confused with another adapter and how to decide |
| `probe_scope` | what the three probes of Block C produce (a hero and outline, the first touch, one case output), so they stay cheap and comparable |
| `dimensions` | the catalog: three to six dimensions, two to four checks each, with `pass_looks_like` and `fail_looks_like`, the default `layer` (`constraint` or `heuristic`) and the default `scope` (`whole` or a component type). The interview seeds `criteria.md` from here and keeps the user's anchors over the catalog's |
| `hard_checks` | what `checks.py` or the gatekeeper agent checks deterministically; a seed `checks.toml` block with ids |
| `persona_protocol` | per relation (`consumes`, `uses`, `benefits`): how the persona experiences the artifact, the journey template, the component questions, the done-when template, the patience unit |
| `components` | the typical decomposition and whether it is the default; what is never decomposed |
| `execution` | `static`, `claude-subagent` or `external`; the case template for running artifacts |
| `generator_angles` | the angles for round-1 candidates and component variants; the vocabulary the generator composes from (patterns, moves, craft rules), never a template library: from a library a model copies, from a vocabulary it composes |
| `rendering` | whether and how the artifact is rendered for judges; what counts as "not measured" without rendering |
| `library_seed` | starting criteria, archetype cards and cases when the library is empty |
| `tier2_defaults` | which gatekeeper cards usually apply and their veto checks |

## Rules for writing an adapter

- Checks are questions with evidence, never scales. A dimension whose checks cannot be answered by quoting the artifact belongs to the persona cards.
- Every default is a default: the interview may override it, the library may replace it.
- Industry-specific checks are marked `optional` with the condition when they apply.
- Name the source of a rule where one exists (a study, a documented run, a practitioner source); mark rules of thumb as such.
- The `generic` adapter is the fallback for anything suitable that no adapter fits; the scoreboard marks such a run as `generic adapter, catalog incomplete`, and its learnings seed the next adapter.
