# Workflow: every shopper on their own store

Strategy: systematic · Depth: deep · Plan only (no code yet)
Created: 2026-12-03 · Source: analytics insight "Send Every Shopper to Their Own Store" (baseline 11-30 Nov 2026)

**Status: plan, waiting for the owner's decisions in section 4.**

## 1. Problem

UK and European shoppers land on the US store, which cannot sell to them, and the UK store gets almost none of its own country's traffic.

| Signal (GA4 clean sessions, 11-30 Nov) | Value |
|---|---|
| Visitors from Germany, UK, Romania, Hungary on the US store | 372 sessions, no purchase |
| Same countries on the Europe store | 826 sessions, converting |
| UK shoppers who land on the UK store | 29 of 187 |
| Google Search Console | The US host outranks the Europe host in Hungary, Romania, Germany and Poland |

Order counts and revenue for the baseline are kept out of this public repo (private memory note "analytics baseline").

## 2. Facts (audited 2026-12-03)

### Markets per store (Admin API, read-only)

| Store | Host | Plan | Markets (countries) | Market web presence |
|---|---|---|---|---|
| UK | uk.lifepharm.com | Plus | United Kingdom (GB) | none |
| US | shop.lifepharm.com | Plus | US, CA, MX, AU, NZ, JP, PH, JM, KZ, RU, UA (9 markets) | none |
| Europe | europe.lifepharm.com | Plus | "Europe" 32 countries, plus "Germany (test)" (DE), "Hungary Romania Slovakia" (HU, RO, SK), "Netherlands" (NL) | none |
| Staging | staging.lifepharm.com | | "USA and Europe" 236 countries | password page |
| News | news.lifepharm.com | | US | blog only |

- **The US store does not sell to GB or to any EU country.** A UK or European shopper on it cannot finish an order. That is the leak, not a conversion-rate problem.
- The Europe store has overlapping markets (DE twice; HU, RO, SK twice). Probably left over from tests; it is the owner's call.

### Same page on each store (Admin API, published only)

| Type | US | UK | Europe | On all three |
|---|---|---|---|---|
| Products | 21 | 14 | 15 | 14 |
| Collections | 7 | 6 | 10 | 2 (`cell-regeneration` = `nutritionals`, `skin-regeneration` = `skin-health`, via `stores.json` remap) |
| Pages | 59 | 40 | 49 | 40 |

Most pages share a handle, so a generated handle map covers them. US-only products (packs, enrolment kit) have no counterpart.

### Signals in place today

- **No hreflang on any store** (`tools/seo/reports/seo-*.json`, 24 Nov; TD-035).
- Canonical: `layout/theme.liquid:104` (`lp_seo_alias | default: canonical_url`).
- The country selector (D-084, D-107) only switches markets inside one store. The UK store shows no selector (one market).
- Referral: the Exigo script adds `?ref=<webalias>` to links, and `assets/lp-premium.js` keeps it on links to the other LifePharm stores (D-092, D-103). Any cross-store link we add must keep it.
- Weglot is installed on every store (`docs/multi-store/APPS.md`). Whether it serves translated URLs, and whether it emits its own hreflang, is not checked yet.

### What Shopify offers (docs read 2026-12-03)

- **Inside one store**, Markets gives each market its own domain, subdomain or subfolder, and then "Hreflang tags and meta tags are automatically created for every international domain or subfolder that you set up", plus automatic redirection by country. Shopify does not redirect EU visitors on an EU ccTLD market. Our hosts are `.com` subdomains, so that exception does not apply. Plus stores also get automatic country pre-selection. Source: help.shopify.com `markets/automatic-redirection`, `international/managing-international-domains`.
- **Across separate stores** Shopify does neither: no shared hreflang, no redirect. Only apps or theme code can do it.
- `/browsing_context_suggestions.json` returns `detected_values.country.handle` from the visitor's IP (shopify.dev `themes/markets/localization-discovery`). Shopify's guidance: suggest, never block browsing outside the detected country (GeoIP is imperfect, VPNs, gifts shipped abroad).
- Google: reciprocal hreflang per page, self-referencing, pointing at the canonical URL only; `x-default` for the fallback.

## 3. Root causes

1. Three separate Shopify stores serve near-identical English pages with nothing linking them, so Google ranks the strongest host (US) everywhere.
2. The US store cannot sell to the UK or Europe, so every such visit is lost.
3. Nothing on the site tells a visitor that their own store exists, except the UK and Europe links in the footer menus (if any). Referral links from IBOs may also point at the US store for everyone (to measure in B0).

## 4. Options and recommendation

| | **A. One store with Markets** (owner's recommendation) | **B. Keep three stores, bridge them** |
|---|---|---|
| What it is | One Plus store; UK and Europe become markets with their own domains (`uk.` and `europe.lifepharm.com` can stay as market domains, so URLs survive) | Theme-side hreflang between the stores, a "shop in your country" suggestion, a region switcher |
| Routing and hreflang | Native: automatic hreflang, redirect, country pre-select | Our own code, kept in sync by a generator |
| Effect on the leak | Removes the cause | Treats the symptom; Google takes weeks to apply hreflang |
| Effort | Months: migration project | About 3 to 5 working days, every branch |
| Main risks | Exigo sync, Skio subscriptions, customer accounts, payments and legal entities (A1) | Reciprocity errors, stale handle map, banner fatigue |
| Reversible | Hard | Easy (one setting turns it off) |

**Recommendation.** A is the right end state and matches Shopify's best practice. It is a business migration, though, and its blockers sit outside the theme. So:

1. **Start A1 (discovery) now.** Decide go or no-go on facts, in one to two weeks.
2. **Build B in parallel, small and switchable**, because the leak costs real orders every week and A will take months. B is not wasted: the handle map it builds is the same URL map A needs for its 301 redirects and market domains. If the owner commits to A with a launch inside about six weeks, ship only B2 (hreflang) and skip the suggestion.

### Decisions needed (owner, then Letisha for copy)

| # | Question | Default if no answer |
|---|---|---|
| Q1 | Start discovery for one store (A1)? | Yes |
| Q2 | `x-default`: which store do visitors from unserved countries get? | US store (largest catalogue) |
| Q3 | Publishing: hreflang only works once it is live on all three stores together. Publish the redesign drafts, or port only these snippets to the live themes? | Ask; nothing goes live without approval |
| Q4 | Clean up the Europe store's overlapping markets ("Germany (test)", HU/RO/SK twice)? | Leave as is, note in DECISIONS |
| Q5 | Suggestion copy and look (Letisha) | Draft in B3 |

## 5. Workflow

### Track A: one store (discovery only in this plan)

**A1 Discovery checklist.** Each item gets an owner and a yes, no or cost:

| Area | Question | Who |
|---|---|---|
| Exigo (Teqnavi Sync Engine) | Can one Shopify store map each market to its Exigo warehouse, currency, price type and country? The connector is configured per store today | Teqnavi |
| Skio | Can subscription contracts move from the UK and Europe stores into the target store without asking customers to re-enter cards? | Skio |
| Customers | Customer accounts and Exigo metafields (`Exigo.CustomerId`, `Webalias`, `Referral`) move to the target store; old orders stay in the old stores | Developer + Teqnavi |
| Payments, tax, entity | Which legal entity sells in the UK and in the EU? Same payment providers per market? UK VAT and EU OSS registrations | Owner / finance |
| Apps | Per-store apps (`APPS.md`): Stamped reviews merge, Gorgias, Klaviyo lists, Weglot, referral app | Developer |
| SEO | Keep `uk.` and `europe.` as market domains; map the 2 collection handles that differ; 301 the rest | Developer |
| Analytics | GA4 already one property; Clarity per store merges into one | Developer |

**A2 Go or no-go**, recorded as a decision; D-002 ("branch per store") gets superseded if it is a go.
**A3 If go:** a separate exec plan `workflow_one_store_migration.md` (target store, cut-over date, freeze, rollback).

### Track B: bridge the three stores

```
B0 baseline ─┬─> B1 store map ─┬─> B2 hreflang ──────────┐
             │                 ├─> B3 suggestion ────────┼─> B5 all branches ─> B6 measure
             │                 └─> B4 region switcher ───┘        │
Q2,Q3,Q5 ────┴────────────────────────────────────────────────────┘ (Q3 gates going live)
```

**B0 Baseline and checks (no code)**
- GA4: split the 372 sessions by source (organic, IBO `?ref=` links, direct, email). If most come from referral links, B3 matters more than B2.
- GSC: clicks and position per country per host, saved as the "before" for B6.
- Weglot: which languages and URL format it serves on each store, and whether it already prints hreflang. If it does, B2 must merge with it, not duplicate it.
- Checkpoint: numbers written into this plan (traffic only, no sales).

**B1 Store map generator: `tools/seo/store_map.py`**
- Reads, per store, through the Admin API (read-only): markets (country lists), published product, collection and page handles; applies the collection remap in `tools/store-audit/stores.json`.
- Writes `snippets/lp-store-map.liquid` (generated, header "do not edit"). It holds (1) country to store, built from the markets; (2) for each page type, which stores have the handle and under what handle.
- Store identity comes from `shop.permanent_domain`/`shop.domain`, so one file works on every branch. Staging and News map to "off".
- Re-run it whenever a market, product, collection or page is added. Add it to the routine in `docs/knowledge/multi-store-ops.md`.
- Checkpoint: the generated map against the Admin API counts in section 2 (14 products, 40 pages, 2 collections on all three).

**B2 Cross-store hreflang: `snippets/lp-hreflang.liquid`, rendered in `<head>` after the canonical**
- Only on index, product, collection and page templates, only when the page is its own canonical (no `lp_seo_alias`), and without query strings or pagination.
- Tags: `en-GB` → UK; `en-<cc>` for each Europe-store country → Europe; `en` (all other English) and `x-default` → US (Q2). Each page lists itself. About 36 tags; skip any store where the handle is missing.
- If Weglot serves translated URLs (B0), add `<lang>-<cc>` for those too, or leave them to Weglot and do not double up.
- Use `shopify-plugin:shopify-liquid` and validate with `validate_theme`.
- Checks: extend `tools/seo/seo_check.py` with a reciprocity test (every A→B has B→A, every target answers 200 and is canonical). Add a `check_theme.py` guard that the snippet is rendered and the generated map is not hand-edited.

**B3 "Shop in your country" suggestion: `snippets/lp-region-prompt.liquid` + `initRegionPrompt` in `assets/lp-premium.js`**
- Logic: skip on staging and News, for bots, when the visitor already chose (localStorage `lp-region-choice`, 30 days, wrapped in try/catch), and while another dialog is open (referral dialog, Klaviyo). Otherwise fetch `browsing_context_suggestions.json?country[enabled]=true` after the page is idle and map `detected_values.country.handle` through B1. If the visitor's store is a different one, show the card.
- Target URL: the matching `link[rel=alternate][hreflang]` from B2 for that store (same page), else that store's homepage. Keep `?ref=` and `utm_*` (D-092, D-103).
- Never an automatic redirect: Shopify's guidance, VPNs, IBOs who buy abroad on purpose, and EU geo-blocking rules on forced re-routing.
- Look (brand rules): a light ivory card, fixed at the bottom so it causes no layout shift and never covers the hero trust chips. On phones it sits above the sticky add-to-cart and the chat bubble (same stacking rule as commit 58ce0d9). Flag, heading "Shopping from the UK?", one line of market copy built from the target store's currency and delivery threshold (L-068, never typed by hand), primary amber button "Go to the UK Store", text button "Stay Here". Title case, no em dashes, 44px targets, visible focus, `role="region"` with a label (not a modal), CSS slide-in 600ms `cubic-bezier(.16,1,.3,1)`, none under `prefers-reduced-motion`.
- Test hook: `?lp_region_test=GB` forces a detected country on draft previews only (we cannot fake IPs from here).
- GA4 events: `lp_region_prompt` with `action` = shown, accept or dismiss, `detected_country`, `target_store`.
- Theme setting `lp_region_prompt_enabled` (default on for US, UK and Europe) so the owner can turn it off without code.

**B4 Persistent region switcher**
- A "Region" row in the footer of all three stores: United Kingdom (GBP), Europe (EUR), United States (USD), each linking to the same page on that store via B2's alternates. It gives Google crawlable links between the stores, and the UK store, which has no country selector, gets a way out.
- Not in the mobile menu (D-108 keeps it short); revisit only if the data asks for it.

**B5 Rollout (owner's every-branch rule)**
- `./init.sh --full` on master; push; verify the UK draft at 390px and 1440px: no horizontal scroll, no new JS errors, title-case sweep, `?lp_region_test=` for GB, DE, US and ID (ID = unserved, no card).
- Copy the code files to `us`, `eu`, `uk`; merge, never overwrite, `config/settings_data.json`. Staging by API upload with the feature off by store identity. News: skip (no products), record that in DECISIONS.
- Going live needs Q3. Hreflang must reach all three live stores the same day, or Google sees non-reciprocal tags.

**B6 Measure (2, 4 and 8 weeks after going live)**
- UK sessions on the UK store (baseline 29 of 187); sessions from Europe-store countries on the US store (baseline 372); suggestion accept rate; GSC host per country for HU, RO, DE, PL, GB. Use the clean bot filter from the baseline.
- Success at 8 weeks: most UK sessions on the UK store, Europe-country sessions on the US store down by at least half, the Europe host ahead of the US host in GSC for those four countries.

## 6. Risks

| Risk | Guard |
|---|---|
| hreflang points at a 404, a redirect or a non-canonical page, so Google ignores the cluster | The generator uses published handles only; reciprocity check in `seo_check.py` |
| The map goes stale when the merchant adds a product | Re-run in the routine; the check flags handles live on a store but missing in the map |
| Hreflang live on one store only | Q3: same-day release on all three |
| The suggestion annoys IBOs who buy abroad on purpose | Shown once; the choice is remembered 30 days; never redirect |
| `browsing_context_suggestions.json` changes shape | Feature-detect the field and fail silent (no card) |
| Storefront rate limits during checks (L-075) | One store at a time, one run per batch |
| Weglot hreflang conflict | B0 check before B2 |

## 7. When executing

- Feature `geo-001` in `docs/feature_list.json` (in_progress), one store branch at a time.
- Decision D-118 (track choice, x-default, no auto-redirect); TD-035 hreflang part closed by B2.
- Skills: `shopify-plugin:shopify-liquid` (+ `validate_theme`), `lifepharm-marketing:seo-audit` for the reciprocity review, `/sc:implement` per phase.
