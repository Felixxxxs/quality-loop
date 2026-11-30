# Adapter `variant-set`

Two or more variants of the same artifact, each built on one hypothesis, meant for an A/B test: e-mail variants, paywall variants, ad variants. The base kind (`copy`, `sequence`, `html`, `ux-flow`) is required (`--variant <base kind>` or detected); every variant is judged with the base adapter's catalog, and the set is judged on top. The run delivers k variants that all pass the gate, with the hypothesis, the expected winner per committee and the measurement plan; `calibrate` fetches the real result later.

## recognition

Several versions of one piece side by side, labelled A, B, C or by hypothesis; a test plan or a hypothesis list. Several unrelated pieces are several runs, not a set.

## probe_scope

The hypothesis list (one line per variant: the variable, the expected effect, why) plus the base adapter's probe for one variant.

## dimensions

The base adapter's dimensions per variant (scope: the variant), plus:

| Id | Dimension | Checks (PASS when …) | Pass looks like | Fail looks like |
|---|---|---|---|---|
| V1 | **Hypothesis clarity** | V1.1 every variant names one variable and one expected effect on the metric · V1.2 the reason why the effect is expected cites the knowledge base or a result · V1.3 the variants' hypotheses are different from each other | "B leads with the statute because compliance leads in finance open with the obligation." | "B is a fresher version" |
| V2 | **Isolation** (`constraint`) | V2.1 the variants differ only in the hypothesis variable · V2.2 length, CTA and facts are the same unless they are the variable · V2.3 no variant breaks a base-adapter constraint | | B has a new headline and a new offer and a new CTA |
| V3 | **Measurement plan** | V3.1 the metric, the sample or duration and the decision rule are stated · V3.2 who reads the result and when · V3.3 the committees' predicted winner is recorded per committee (from `predictions.json`) | | "we will see which performs better" |

## hard_checks

The base adapter's seed per variant, plus `regex_count` variants `min = 2` and `required` a hypothesis block per variant (`catalog/seeds/variant-set.toml`).

## persona_protocol

The base adapter's protocol per variant in `rank` mode: the committees rank the set and name the expected winner with the reason; objections per variant. The pair comparison in depth rounds runs per variant against its own previous version. The aggregator writes the predicted winner per committee into `predictions.json`; the final report lists it next to the measurement plan.

## components

As the base adapter.

## execution

As the base adapter.

## generator_angles

Each variant is one hypothesis; round-1 candidates are candidate sets, each with k variants and the same hypothesis list.

## rendering

As the base adapter.

## library_seed

As the base adapter plus the set dimensions.

## tier2_defaults

As the base adapter; `Measurement owner` with veto on V3 when the company has one.
