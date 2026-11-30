# Ground truth

> The only facts, prices, numbers, names, statutes, certifications, proof points and fixed wordings the artifact may state. Seeded in Block D from `<run>/context/knowledge.md` §3 and §8, confirmed by the user, frozen at H1 (a fact the user supplies at a `blocked` checkpoint is appended with date and `source: user`). Every line cites its source. The optimizer may **request** an addition through `human-backlog.md`; it never adds one. `scripts/checks.py` (type `claims`) matches every money amount, percentage, statute and certification in the artifact against the text of this file: **every value written here counts as allowed**, except in sections whose heading contains "Never", "Retired" or "Banned", which the script excludes. So never write a competitor's price, a wrong figure from the asset or a disallowed condition anywhere else in this file; banned phrasings belong in `checks.toml`, not here.

## 1. Entity facts
- `<legal name, brand, seat, registration>` (source: `knowledge_base/company/business.md`)

## 2. What the product does (may be claimed)
- `<capability, verbatim>` (source: `products.md`)

## 3. In development (only labelled as such)
- 

## 4. Never claim
- 

## 5. Prices and commercial terms allowed
- `<plan, price, currency, billing, conditions>` (source: `pricing.md`, decided <date>)

## 6. Statutes and their exact names per language
- `<Art. 47 BankG | DSG | FINMA 08/2024 …>` (source: `market/regulatory.md`)

## 7. Proof points allowed (awards, programmes, references, with conditions)
- 

## 8. People who may be named, with titles
- 

## 9. Fixed wordings (CTA, claims, product names, mandatory qualifiers)
- 

## 10. Retired claims (excluded from the allowlist by the script; the banned phrasings go into checks.toml)
- 
