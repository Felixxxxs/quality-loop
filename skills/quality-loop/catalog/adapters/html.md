# Adapter `html`

A built page or a set of pages: a landing page, a website, a paywall, an HTML e-mail. Variants: `landing-page`, `website` (several routes), `paywall`, `html-email`.

## recognition

HTML files or a folder of pages, CSS present, links and buttons, layout that depends on the viewport, a rendered page export. Markdown copy for a page is `copy`; a flow of screens described in text is `ux-flow`; a paywall described as copy with plan names is `copy` until it is built.

## probe_scope

The hero (headline, subline, primary CTA, a one-line description of the first visual) plus a section outline with one line of content per section. Never a full page.

## dimensions

| Id | Dimension | Checks (PASS when …) | Pass looks like | Fail looks like |
|---|---|---|---|---|
| H1 | **Clarity in five seconds** (scope: hero) | H1.1 above the fold a reader can state what is sold, for whom and against which problem, matching the card's intended message · H1.2 the headline names a benefit or a problem, not the product name or a claim that fits any vendor · H1.3 nothing on the first screen could be mistaken for a generic vendor of the category | "Mitarbeitende nutzen KI. Kundendaten bleiben im Haus." | "Die Zukunft der sicheren KI." |
| H2 | **Hierarchy and findability** | H2.1 the journey's task is answered within two clicks or one scroll from the entry page · H2.2 headings alone tell where the answer sits · H2.3 navigation labels mean what they say · H2.4 no two sections say the same thing in different words | | the pricing answer is three clicks deep behind "Solutions" |
| H3 | **Consumability** | H3.1 every mechanism the journey needs (how it works, where data goes, how a pilot runs) is shown by a diagram, table, example or screenshot, not only told · H3.2 text comes in short blocks under headings, one idea per section · H3.3 on the card's device the page is readable without zooming and has no text wall (rendered: tiles; unrendered: `UNKNOWN`) | a data-flow diagram with trust boundaries | four paragraphs of prose on "how it works" |
| H4 | **Trust and credibility** | H4.1 who, where, since when and under which law is visible where a sceptical reader looks (about, footer, the page itself) · H4.2 every fact is consistent across pages and with the ground truth · H4.3 honest scope markers: what it solves and what it only contributes to · H4.4 no stock or AI-generated imagery, no "trusted by" row without names, no generic design tells (§rendering) | "Aligned with ISO 27001; certification in progress." | "FINMA-konform" as a claim |
| H5 | **Conversion: the next step** (LIFT) | H5.1 one primary CTA where the reader looks for it, with a verb, what happens next and how long it takes · H5.2 the next step fits the reader's size and role (demo for enterprise, self-serve for small firms) · H5.3 the anxiety nearest the CTA is answered (data handling, commitment, how a price is obtained) · H5.4 at most one urgency element and none manufactured · H5.5 no competing CTAs or distractions in the decision section | "45 Minuten, live an Ihrer Software, kein Verkaufsdeck. Termin wählen." | "Kontakt" as the only path; three equal buttons in the hero |
| H6 | **Paywall rules** (optional: `variant = paywall`) | H6.1 one to three plans, exactly one visually recommended · H6.2 the annual plan is anchored with a monthly equivalent · H6.3 trial length and the price after the trial are explicit · H6.4 the headline is benefit-led, not feature-led · H6.5 a social-proof element exists and is true · H6.6 prices are localized and the currency is right · H6.7 the dismiss affordance matches the hard or soft intent | | "Kostenlos testen" without the price after the trial |
| H7 | **Technical integrity** (`constraint`) | H7.1 exactly one H1, a title and a description per page · H7.2 no horizontal overflow at 390 px (rendered; `UNKNOWN` without rendering) · H7.3 no placeholder, no broken image or link, no cut-off text | | |
| H9 | **Design craft** | H9.1 the five generic design tells are absent: a warm cream background with a high-contrast serif display and a terracotta accent; a near-black background with a single acid accent; a broadsheet layout with hairline rules and zero radius; a kit of identical rounded cards with the same radius and faint shadows; template chrome such as tracked-out all-caps eyebrows, middle-dot meta strings, stand-in blacks and arrows appended to links · H9.2 one accent colour and a consistent spacing scale (rendered) · H9.3 real content in every component, no decorative filler | | |
| H8 | **Claims and conditions** (`constraint`) | H8.1 every price, number, statute, certification, name and proof point is in the ground truth · H8.2 no invented condition or promise | | |

Coherence over pages (coherence judge, when `components.md` exists): one voice and register, one product vocabulary on every page, consistent facts, one CTA strategy, the promise of the entry page kept on the inner pages.

Sources: the LIFT model (value proposition, relevance, clarity, urgency, anxiety, distraction) for H1 and H5; the ArtifactsBench checklist (layout structure, visual fidelity, feedback, UX clarity) and the published paywall rules (one to three plans with one recommended, annual anchored to monthly, trial explicit, social proof, urgency sparingly, localized prices) for H3, H6 and H7; the generic design tells from the frontend-design negative list; a documented website run (ten buyer personas, six dimensions) for H1 to H5.

## hard_checks

Seed (`catalog/seeds/html.toml`): `html` with every rule (`one_h1`, `title`, `meta_description`, `lang`, `viewport`, `img_alt`, `links_resolve`, `no_empty_href`, `css_vars_defined`, `css_selectors_hit`, `font_face`, `no_third_party` with `allow_hosts`) · `render` (overflow at 390, console errors, failed requests, font fallback; `not_measured` without a render folder) · `placeholders` · `banned` · `claims` · `required` CTA phrase · `slop`. Two lessons from documented runs: a check that reads markup without applying CSS reports "0 errors" on broken pages (undefined variables, selectors that hit nothing, fonts without `@font-face`), so these structural checks run always; and a model that never sees its page rendered cannot see cut-off text or overflow, so rendering is strongly recommended.

## persona_protocol

Relations `consumes` and `uses`, as a journey with an entry page, a device and a task (`components.md` journeys). Stage 1, five seconds: the fold only (`render/<page>/<device>/fold.png`, or the first screen's text from `page.md`, or the first 120 words of the HTML text when unrendered); in-my-words with confidence. Stage 2, ninety seconds: scroll the entry page (tiles in order, then `page.md`); note where interest dropped. Stage 3, the task: move only through links that exist on pages seen; opening a page means reading its folder on the card's device; stay inside the patience budget in pages; count clicks; record dead ends. In-my-words again; task result against done-when. Stage 4, decide: intent, would_act, value_clear, blocker. Stage 5, consumption: every explanation that should have been a picture. Stage 6, appearance: does this look like a company I would trust with my data; every rough edge seen. Objections carry page and section. Done-when templates: "form opened or booking started", "plan chosen", "forwarded with a one-line why", or "abandoned with a stated reason".

## components

Pages, then sections (`hero`, `problem`, `mechanism`, `proof`, `offer`, `faq`, `cta`); the default decomposition for websites and long landing pages; not for an HTML e-mail under one screen. Component questions: hero "would you keep reading", mechanism "do you understand how it works and where your data goes", offer "do you know what it costs or how you find out", cta "do you know what happens next".

## execution

`static`.

## generator_angles

`narrative` (problem, mechanism, proof, offer), `proof-led`, `comparison-led` (against the alternative the card names, public facts only), `show-the-product` (a demo or screenshot first), `faq-led` (the five buyer questions as structure). Vocabulary: one accent colour, a spacing scale, real content from the ground truth, diagrams with trust boundaries, tables for comparisons and plans, short blocks under headings, visible focus states, reduced-motion fallbacks, no third-party assets, no stock photos. The generator writes semantic HTML with the project's design tokens when they exist; it never invents brand colours.

## rendering

Optional: `node "<skill>/scripts/render.mjs" --target <folder> --out <version>/render --viewports 390,1440`. Judges then read `fold.png`, `tile-NN.png`, `page.md` and `metrics.json` per page and viewport. Without rendering, every layout check (H3.3, H7.2, parts of H7.3 and H7.4) is `UNKNOWN` for judges and `not_measured` for the script, and the scoreboard says "layout: not rendered, not checked". Rendered persona calls cost several times more tokens than text-only ones (documented: 180 to 330 thousand per persona on a ten-page site); say so at H1.

## library_seed

The dimensions above; the committee archetypes of the card's segment; journeys per committee with entry page and task; no cases.

## tier2_defaults

`Brand` (banned list, fixed wordings, visual identity), `Legal` (claims, statutes, imprint facts), `Maintainer` (no third-party requests, design tokens untouched, routes in scope only).
