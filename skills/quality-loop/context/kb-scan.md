# Phase 0 · The knowledge scan

What the knowledge scanner (prompt `prompts/kb-scan.md`) reads, in which order, and what it extracts into `context/knowledge.md`. The scan is targeted: it reads the files below on demand and never the whole brain. Files over about 50 KB are read in sections (headings first, then the sections that match the extraction list).

## 1. Where the files are

| Fact | business-ai-os (`knowledge_base/`) | Legacy brain (`knowledge_base/`) | Standalone |
|---|---|---|---|
| Business model, markets, language, entity | `company/business.md`, root `CLAUDE.md` (north-star KPI, currency, language) | `company_knowledge/business.md`, root `CLAUDE.md` | asked in Block A |
| Products, plans, capabilities, limits | `company/products.md` | `company_knowledge/products.md` | asked |
| Prices, commercial terms | `company/pricing.md` | `company_knowledge/pricing_model.md` | asked |
| Segments, industries, personas, roles in the buying process | `company/target_groups.md` | `company_knowledge/target_groups.md`, `industry_niche_knowledge/industry_value_proposition_frames.md` (verticals), `value_communication_framings.md` (objections) | asked |
| Funnel stages, who decides where | `company/funnel.md` | `company_knowledge/funnel_strategy.md` | asked |
| Sales cycle, length, steps, exit criteria | `market/sales-cycle.md` | `industry_niche_knowledge/enterprise_sales_cycle.md` | asked |
| Brand voice, banned words, mandatory wording, terminology decisions | `company/brand_guidelines.md`, `.claude/rules/style-customer-facing.md` | `company_knowledge/brand_guidelines.md` (§0 terminology overrides older wording), `.claude/rules/style-customer-facing.md` | asked |
| Competitors, "why not X" | `market/competitors.md` | `industry_niche_knowledge/competitor_landscape.md`, `company_knowledge/communication_strategy.md` | asked |
| Regulation, statutes that may be cited | `market/regulatory.md` | `industry_niche_knowledge/regulatory_landscape.md` | asked |
| Real objections and lost-deal reasons | `marketing-sales/crm/leads/lead-pipeline-overview.md`, `customers/customer-overview.md` (status columns, loss reasons only; never interaction histories) | `marketing-sales/crm/lead-management/lead_pipeline_overview.md` | asked |
| Copy and sales craft the company already uses | `playbooks/copywriting.md`, `playbooks/sales-psychology.md` | `marketing_sales_knowledge/copywriting_guide.md`, `sales_consumer_psychology.md` | none |

Unknown layout: look for files whose names contain `business`, `product`, `pricing`, `target`, `persona`, `funnel`, `brand`, `competitor`, `sales` under `knowledge_base/`, `docs/` or the root; list what was found and what was not. Never open `restricted/` or `*.restricted.*`.

## 2. What to extract (the sections of `context/knowledge.md`)

Every fact carries its source path and, for anything that will become a claim, the quote. Where the knowledge base contradicts itself, record both and the dates; do not resolve.

1. **Company and business model**: what the company is, B2B, B2C or both, markets, languages, currency, the north-star KPI, the entity name as it may appear in customer-facing text.
2. **Products and offers** (`n` counted): per product one line: name, who it is for, what problem it solves, how it is delivered, limits ("never claim" items). If more than one product, say so in the ambiguities.
3. **Prices and commercial terms**: every price, plan, trial, pilot, discount, currency rule, with quote and date; "on request" counts as a rule. This section seeds `ground-truth.md`.
4. **Segments and industries** (`n` each): per segment: size, geography, trigger events, disqualifiers; per persona or role: role in the buying process (champion, economic buyer, veto, evaluator, user, gatekeeper), pains, objections, what they need to see, vocabulary that resonates and vocabulary to avoid, channels. Keep the brain's own words; the committees will be built from them (`catalog/decision-units.md`).
5. **Funnel and sales cycle**: stages, what moves a prospect on, which role decides at which stage (the lead role per stage), length, exit criteria, the north-star event, qualification questions.
6. **Brand rules**: voice adjectives, address form per language, spelling variants, banned words and phrases, mandatory wording, terminology decisions with dates, punctuation rules (for example "no em dashes"), emoji policy, claims that are retired. This section seeds `checks.toml` and the brand gatekeeper card.
7. **Competitors and positioning**: named competitors, what may be said about them (public facts only), the standard answer to "why not X", the comparison frame.
8. **Regulation and certifications**: statutes with their exact names per language, certification wording that is allowed (for example "aligned with ISO 27001; certification in progress"), what must never be claimed.
9. **Real objections and lost deals**: from CRM overviews: loss reasons by segment or industry, recurring objections, with counts where visible. Names of people are not needed; roles and organisation types are.
10. **Craft the company uses**: the copy structure, the persuasion rules, the SEO rules it follows (one line each, with path), so the generator writes inside the house style.
11. **Ambiguities and gaps**: `products: n`, `segments: n`, `industries: n`, and every field of the use-case card the scan could not fill. This section drives the H0 questions.

## 3. Rules

- Read only the mapped files and only the sections that carry the facts above; quote, do not paraphrase, anything that may become a claim or a check.
- Dates and decisions in the brain (`decided 2026-10-09, Lea`) are kept with the fact; the newest dated decision wins when wording changed.
- Personal data stays out: no names of leads or contacts, no e-mail addresses, no interaction content.
- Reply to the orchestrator with one line: `knowledge: products n · segments n · industries n · prices n · ambiguities n · layout <kind>`.
