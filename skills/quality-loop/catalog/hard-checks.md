# Hard checks

What `scripts/checks.py` checks deterministically, how the gatekeeper agent completes it, and the two rules from documented runs: **repair before reject** (a grey tone outside the palette is set to the nearest palette colour, an invented condition is struck; only what cannot be repaired unambiguously goes back to the generator) and **not measured is not passed** (the check line says what was checked and what was not; "layout: not rendered, not checked" appears on the scoreboard). Deterministic checks run before every judge and no judge can overrule them, in either direction.

## Running the script

```bash
python3 "<skill>/scripts/checks.py" --spec spec/checks.toml --target <artifact file or folder> \
  --ground-truth spec/ground-truth.md --out rounds/round-NN/checks.json --md rounds/round-NN/checks.md [--component K1] [--strict]
python3 "<skill>/scripts/checks.py" extract --spec spec/checks.toml --target <artifact> --component K1 --out <blind>/scope/K1.md
python3 "<skill>/scripts/checks.py" --selftest
```

`--target` may be a file, a folder (every file matching `[meta].files`; `notes*.md`, `needs*.md` and `transcript-*.md` are never checked), or a `cases/` folder of running-artifact outputs (`output-s*.md`: every sample is checked and a check fails when any sample fails; an `input.md` next to the samples is an allowlist for the figures that case may repeat). `--strict` exits non-zero when the gate fails (for CI). The printed summary separates `required failed` from `required not measured`. The `html` rule `links_resolve` resolves relative links and anchors only; root-absolute links (`/demo`) are listed as not resolved because the script has no site root. Needs Python 3.11 or newer, standard library only.

## Check types (`type = …` in `checks.toml`)

| Type | Parameters | What it does | Repairable |
|---|---|---|---|
| `placeholders` | `extra = [regex]` | finds `lorem ipsum`, `TODO`, `TBD`, `XXX`, `{{…}}`, `[PLACEHOLDER]`, `<insert …>`, `FIXME`, `???` | sometimes: the gatekeeper fills from ground truth or moves the need to the backlog |
| `banned` | `patterns = [regex]` (case-insensitive), `note` | banned words, phrases, punctuation (the em dash character U+2014), emoji (`[\U0001F300-\U0001FAFF]`) | yes when a replacement is unambiguous (punctuation, a synonym from the brand guide); otherwise back to the generator |
| `required` | `patterns = [regex]`, `min_count` (default 1), `all` (every pattern must hit), `visible_only` (HTML: count in the visible text, not in meta, href or alt) | mandatory elements: a CTA, a legal line, an unsubscribe line, a product name | no: a missing element is content work |
| `forbidden` | `patterns` | alias of `banned` for structural things (a second CTA, an external script tag) | depends |
| `regex_count` | `pattern`, `min`, `max`, `visible_only` | generic counter: exactly one H1, at most one urgency element, 3 to 7 touches | depends |
| `word_count` | `min`, `max` | words per scope (component or whole) | no |
| `slop` | `max_per_100_words` (default 1.0), `extra = [regex]`, `language` | density of generic AI phrasing from the built-in EN and DE lists plus extras | yes: rewrite the sentence; the gatekeeper logs before and after |
| `claims` | `kinds = [money, percent, number, law, cert, year]`, `allow = [tokens]`, `min_digits` (for `number`, default 3) | extracts every money amount, percentage, statute citation, certification and (optionally) number from the artifact and looks it up in the text of `ground-truth.md` (sections whose heading contains "Never", "Retired" or "Banned" are excluded; everything else counts as allowed, so the file must not hold competitor prices or wrong figures); unmatched = fail with the quote; without a ground-truth file the check is `not_measured` | yes when the ground truth holds the correct value (replace); otherwise strike the claim or backlog it |
| `readability` | `min`, `max` (grade band), `language` | Wiener Sachtextformel 1 (de) or Flesch-Kincaid grade level (en), both a school-grade number, per scope; other languages: `not_measured` | no |
| `html` | `rules = [one_h1, title, meta_description, lang, viewport, img_alt, links_resolve, no_empty_href, css_vars_defined, css_selectors_hit, font_face, no_third_party]`, `allow_hosts = []` | structural HTML checks without a browser: exactly one `<h1>`, `<title>`, meta description, `lang`, viewport meta, `alt` on images, relative links and anchors resolve, no `href="#"` or empty href, every `var(--x)` is defined, every id and class selector in `<style>` hits an element, custom font families have an `@font-face`, no third-party hosts in `src`/`href` except `allow_hosts` | partly: a missing viewport meta or lang is a one-line repair; selectors without hits are a defect to fix |
| `sequence` | `touch_pattern` (regex that starts a touch, default `^#{1,3}\s*(Touch|E-?Mail|Mail|Nachricht|Message|Step|Schritt)\b`), `min`, `max`, `each_has = [regex]` | counts touches, checks the band, checks that every touch has what `each_has` requires (a subject line, a CTA) | no |
| `skill` | `max_lines` (default 500) | a Claude Code skill folder: `SKILL.md` exists, frontmatter has `name` and `description`, `name` equals the folder name, every relative path and Markdown link in `SKILL.md`, `PROCESS.md` and `README.md` resolves, `SKILL.md` under `max_lines` (warn) | partly |
| `render` | `viewports = [390, 1440]` | reads `render/index.json` and the metrics produced by `scripts/render.mjs`: horizontal overflow at the mobile viewport, console errors, failed requests, fonts not loaded; without a render folder the check is `not_measured` with the reason; keep `required = false` unless a renderer is available | no |
| `eval_results` | `file` (glob, default `evals/results/*/aggregate-result.json`), `key` (dotted path to the score, default `aggregates.with.score`), `min` (default 1.0) | the `skill` variant: reads the newest report of `claude plugin eval` and compares the score with `min`; `not_measured` when no report exists or the key is absent | no |

## What the gatekeeper agent adds

The script cannot read meaning. The gatekeeper agent (prompt `prompts/gatekeeper.md`) takes `checks.json` and: repairs what is unambiguous (and re-runs the script to prove it), decides on borderline `claims` hits (a statutory penalty amount is a legal fact, not a price), strikes invented conditions ("cancel anytime" when the ground truth does not say so), checks the fixed wordings of `ground-truth.md` §9 literally, and writes `gatekeeper.md` with the repair log (before, after, rule) and the final status. It never changes anything that would change the meaning the generator intended beyond the rule; such cases go back as `fail`.

## Rendering (optional, `html` only)

`node "<skill>/scripts/render.mjs" --target <folder or file> --out <version>/render --viewports 390,1440` (needs Node 18+ and Playwright installed by the user; `NODE_PATH` may point at a project's `node_modules`). It writes per page and viewport: `fold.png`, `tile-NN.png`, `page.md` (visible text in reading order, links and buttons), `metrics.json` (height, words, overflow, console errors, failed requests, fonts used), and `index.json`. Without it, every layout statement on the scoreboard reads "not rendered, not checked", and the `html` adapter's visual dimension judges are given `not_measured` for their visual checks.

## Seeds

Every adapter file carries a `hard_checks` block with a seed `checks.toml`; `catalog/seeds/` holds the complete seed files (`skill.toml` is also the one this repository checks itself with).
