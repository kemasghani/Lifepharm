# Product Labels: Ingredient Fact Check

Every ingredient list on a store is the text of **that store's own product label**, word for word (D-221, D-222). This page is the rule, the source and the routine. The label text the site must show is kept in `tools/qa/labels/<store>.json`, and `tools/qa/label_check.py` checks the theme and the pages against it.

## Rules

1. **The label is the source, nothing else.** Not the product data (`custom.ingredients`, written 2024, wrong in places), not another store, not a supplier sheet, not memory. If there is no label for a product, ask Letisha for it and leave the product as it is.
2. **Each country follows its own label.** US store = US label. EU store = EU label. **UK follows the EU label** (Letisha, 2026-12-22). Never copy a list across stores: the formulas differ (EU LAMININE has shark cartilage, vitamin C, pea protein and D3; US LAMININE has the OPT9 blend with phyto protein).
3. **Word for word**, including the allergen line. US labels print "CONTAINS ..." and the site shows it as the last bold line (sentence case, for example "Contains eggs and fish."). EU labels have no "Contains" line: the allergens are bold in the list and named in the warning, and the site follows that. A label without an allergen line gets none on the site.
4. **Only two changes from the print, both reported to Letisha (2026-12-22):** box typos "Helianthus tuberous" (site: tuberosus) and "Hyluronate" (site: Hyaluronate). Do not "fix" anything else, and do not drop or add words.
5. **Amounts** (mg, CFU, enzyme units) are shown only where they are part of the label's ingredient text (1.5 Billion CFU, 4.5 AGU, 1AP). Supplement-facts amounts per serving are not added.
6. **Never edit the product data** (project rule). The text lives in the store branch's locale, `lp.ingredients.<key>_html`, where `<key>` is the product handle without `-120-count`, `-ibo-autodelivery` or `-promotion`, with `-` as `_`. Shopify rejects a locale value over **1000 characters**: a longer list continues in `<key>_2_html` (Power Cream).
7. **A new label replaces the old one in full**: the label file first, then the locale, then the check (routine below). Note the label's file name and date.

## Where the list shows

`snippets/lp-label-ingredients.liquid` outputs the locale text, or nothing when the store has no key (then the product data shows, as before). It is used by:

- `snippets/product-info.liquid`: any collapsible text block in the buy box whose title contains "ingredient" ("Ingredients" dropdown).
- `sections/lp-pdp-formula.liquid`: "Full ingredient list".
- `sections/lp-pdp-faq.liquid`: a question that contains "ingredient".

Other copy that names an ingredient (LAMININE pages, FAQ answers, comparison rows, timelines) is template text: search the store branch for the old word when a label changes (for example "pea protein" on the US LAMININE pages, D-221).

## Routine for a change

1. Get the label from Letisha (Dropbox "Products", the current packaging). Read it yourself; write down file name and date.
2. Update `tools/qa/labels/<store>.json`: `html` is the text the site must show, `label` the source, `must_not_contain` the wrong terms that must never come back.
3. Update `lp.ingredients.<key>_html` in that store branch's `locales/en.default.json` to the same text (split at 1000 characters).
4. `python3 tools/qa/label_check.py --store <store> --root <checkout of the store branch>` must pass.
5. Upload to a draft theme, then `uv run --no-project --with playwright python tools/qa/label_check.py --store <store> --render --theme <draft id>` must pass. Send Letisha the **preview link for each product changed** and say plainly that live has not changed yet (on 2026-12-23 she checked the live site and saw the old lists).
6. After her OK: push the store branch, run the render check again without `--theme` (live), record evidence in `docs/progress.md`.

## Status per store (2026-12-23)

| Store | Products on the label text | Label source | State |
|---|---|---|---|
| US (`us`) | IMMUNE+++ (+120), DIGESTIVE+++, LAMININE, OMNIA, Cellnergy Power Cream (+promotion) | `tools/qa/labels/us.json` | **Live** 2026-12-23 (commit 1b84f59), render check 7/7 OK |
| EU (`eu`) | none yet: shows product data | EU labels below | To do: needs an EU draft theme |
| UK (`master`) | none yet: shows product data | EU labels (UK follows EU) | To do after EU |

Open: **Extrim Shape** has no label in the folder (the product data lists Croscarmellose twice; Priscillia says the second is Sodium Carboxymethylcellulose). Priscillia's "whole plant, mongolicum" for DIGESTIVE+++ is on no label; the label says Dandelion (Taraxacum officinale, leaf), and the site follows the label. US LAMININE 120 count label not seen yet (the 30 count is used).

## Labels in the folder (transcribed 2026-12-22)

US texts are in `tools/qa/labels/us.json`. EU texts, for the EU and UK work (not on any site yet):

- **IMMUNE+++ EU** (2024-01-10 V1): Vitamin C (Ascorbic Acid), Polysaccharides from Reishi Mushroom Extract, Camu-Camu, Maitake Mushroom Powder, Acerola, Ashwagandha Powder, Sea Buckthorn Powder, Pomegranate Juice Powder, Reishi (Lingzhi Mushroom) Powder; Stabiliser: Vegetable Magnesium Stearate; Filler: Microcrystalline Cellulose; Anticaking agents: Silica, Stearic Acid, Calcium Carbonate with Maltodextrin. No allergen line.
- **DIGESTIVE+++ EU** (2024-01-10 V1): Bacillus Coagulans, Fructooligosaccharides, Enzyme Blend (Lactase, Amylase, Protease, Alpha-galactosidase, Glucoamylase, Invertase, Lipase, Acid Maltase, Peptidase), Jerusalem Artichoke, Dandelion Leaves, Yacon Root, Flaxseed, Anticaking agents: Silica, Vegetable Magnesium Stearate, Rice Flour; Capsule: Hydroxypropyl Methylcellulose. Warning: "Avoid this product if you are allergic to wheat or soy."
- **LAMININE EU** (2024-01-10 V1): Fertilized Avian Egg Extract, Shark Cartilage Powder, Vitamin C (Ascorbic Acid), Pea Protein, Vitamin D3 (Cholecalciferol); Capsule: Hydroxypropyl Methylcellulose; Anticaking agents: Vegetable Magnesium Stearate, Silica. Warning: "Avoid this product if you are allergic to eggs or fish."
- **OMNIA EU** (2024-01-10 V1): Spirulina (Spirulina Platensis) Powder, Vitamin C (Ascorbic Acid), L-Cysteine, **Egg Protein**, Red Clover Extract, Hyaluronic Acid, Grape Seed Extract, Calcium (Tricalcium Phosphate), **Fish Collagen**, Niacin, Vitamin B6 (Pyridoxine Hydrochloride), **Soy Extract**, Pantothenic Acid (D-Pantothenate, Calcium), Magnesium (Magnesium Gluconate), Thiamin (Thiamin HCl), Riboflavin, Zinc (Zinc Gluconate), Biotin (D-Biotin), Vitamin A (Beta-Carotene), Vitamin D (Cholicalciferol), Vitamin B12 (Cyanocobalamin), Folate (Folic Acid), Selenium (Selenium Yeast); Capsule: Gelatin, Anticaking agents: Vegetable Magnesium Stearate, Silica.
- **Cellnergy Power Cream**: one multilingual box for every market (2026-07-30 V1), the same text as `us.json`.

Read the EU labels again from the Dropbox before building the EU locale: these notes are a transcription, and the label wins.
