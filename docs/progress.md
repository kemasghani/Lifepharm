# Progress Log

Session-to-session continuity. **Read the snapshot and the top entry at the start of every session; update both before ending one.** Newest entry first. Keep entries short: what changed, evidence, what is next. Long-form history goes to [PROJECT_HISTORY.md](PROJECT_HISTORY.md) at milestones.

## 2026-12-23 · pdp · LAMININE opens on 120 Count through a variant metafield (D-223)

- Done: variant metafield `custom.pre_selected` (True or false) created on the US store and set true on LAMININE 120 Count; the product page opens on it when the URL names no variant (A `us` 8c21b06, B `us-pdp-b` 933c035 uploaded and read back).
- Evidence: A and B at 390 and 1440: /products/laminine opens on 120 Count, cards 30 / 120 / Family, button and Skio picker on 120 (B One-Time $199, A Subscribe $149.25), Add to Cart puts 120 Count in the cart (A with its plan); `?variant=` (30 Count) is kept; OMEGA unchanged; no horizontal scroll, no theme JS errors.

## 2026-12-23 · pdp-b · Review quotes loop and go on after a swipe (D-220)

- Done: owner's request. The quote carousel under the rating loops (a copy of the last quote before the first and of the first after the last; resting on a copy jumps to the real quote), and autoplay goes on 6 s after a swipe or a dot instead of stopping for good. Focus pauses it only from the keyboard (a tapped dot keeps focus). Each dot's tap area no longer spills over its neighbour (tapping dot 2 opened quote 3). `us-pdp-b` 10b31cd, uploaded to theme 194831057205 and read back.
- Evidence: /products/omega at 390 on theme B: swipe past the last quote lands on the first and back past the first on the last, dots follow, autoplay moves on 6 s after a swipe and after a dot tap, a tap on dot 2 shows quote 2, no horizontal scroll, no theme JS errors (the test's synthetic touches raise `clientX` errors in another listener only).

## 2026-12-23 · pdp-b · Chat suggested questions show on B as on the live theme (D-220)

- Done: owner's call ("saya gamau itu"): B no longer hides Gorgias's suggested questions while the buy box is on screen (`initChatHold` and the `lp-chat-hold-tips` rule removed from `assets/lp-premium.js` / `lp-premium.css`, `us-pdp-b` 888214a, uploaded to theme 194831057205 and read back). A and B now differ in layout only, not in the chat.
- Evidence: /products/omega at 390 on B and on the live theme: the question bubble shows about 6 s after the first scroll on both, no new JS errors.

## 2026-12-23 · pdp-b · Shopper journey on every product of PDP B (D-220)

- Done: `tools/qa/pdp_b_products.py`: on theme 194831057205 (preview), 16 products at 390 (iPhone, touch) and 1440. Per product: open state (benefit line, quotes, chips, size cards, picker, checklist, button price), another size, Subscribe then Change interval then back to One-Time, sticky bar, Add to Cart from the main button, drawer line and price, quantity + and -, remove (confirms "Remove Item?", D-191), cart cleared. Report in `tools/qa/reports/pdp-b-products-latest.json` (not committed).
- Evidence: LAMININE, OMEGA+++, DIGESTIVE+++, IMMUNE+++, REFIVE, OMNIA, Power Cream pass the whole journey at both widths; One-Time chosen on open, "Extra saving of $X on every order", button price follows size and plan, drawer line price equals the button, no horizontal scroll. Quick buy on collection cards does not use the picker or the B blocks (`snippets/product-quick-buy.liquid`).
- Found, B only: CELLNERGY DIFFUSER has two identical "Every 3 Months" Skio plans, so B shows "Change" with a dropdown of two identical options (fix ready: count distinct plan names in `lpGroupContent`; not uploaded, waiting for the owner since B is live for half the US visitors).
- Found, A and B alike (apps, not the theme): the sign-up popup ("10% Off Your First Order" on mobile, "SIGN ME UP" on desktop) opens mid-visit over the buy box; the script closes it like a shopper. CELLNERGY WELLNESS asks to confirm the voltage before adding (intended). Short pages (Enrollment Kit) never show the sticky bar. `powerhouse` does not exist. JS errors `shouldShowBanner` / `t is not a function` come from apps.
- Note: the storefront answers 429 after ~8 fresh product pages; the script waits 90 s between products. A cart.js reply of `<!DOCTYPE` or "Failed to fetch" is that limit, not a theme fault.
- Next: owner's go for the Diffuser fix; raise the sign-up popup on product pages with Letisha; tidy the duplicate Diffuser plan in Skio (admin).

## 2026-12-23 · pdp-b · A/B test scheduled in Shopify Rollouts (D-220)

- Done: Rollouts experiment "PDP B test (US, all products)" on the US store (rollout 18415925): Control = live theme Lifepharm/us, Treatment = "Lifepharm/us PDP B (A/B test)" (194831057205), 50/50, all eligible visitors, from 2026-12-22 14:00 PST (moved forward at the owner's request, "sekarang aja") to 2027-02-16 16:00 PST (8 weeks; Shopify estimates ~352 visitors a week, so only a large difference will show). Status Active; six fresh browsers on /products/laminine got 3 × live theme 193373995317 and 3 × B 194831057205 (B with its benefit line). Owner approved the launch in chat ("Approved, Submit now").
- Owner's calls: control stays as the live site is, including the D-218 purchase-choice test ("variant a (current site) keep as is"); B has no purchase-choice popup because it opens on One-Time. The referral popup at checkout must stay in both ("pop up referal wajib ada"); it is unchanged in B (journey QA above).
- Next: read results in Rollouts and Clarity after the end date; D-218 is read inside the control group only.

## 2026-12-23 · pdp-b · Version B layout on every product, no per-template switch (D-220)

- Done: owner's call ("semuanya untuk version b, tidak ada pengkondisian"). On `us-pdp-b` (fb8313e, theme 194831057205 by `theme_upload.py`): the Skio picker forces B's options in code (One-Time first and chosen, "Extra saving of $X on every order", interval line with Change); `product-info.liquid` adds the benefit line under the title (`lp-pdp-benefit`, the product's own short summary; LAMININE keeps its B line) and review quotes under the rating for the main product only; the summary no longer repeats the lead. Quotes live in `snippets/lp-review-quotes-data.liquid`: 22 excerpts from verified 5-star Stamped reviews, word for word, none with a disease or medical claim; products without suitable reviews show none. The unused `lp_review_quotes` block type is gone. `us` (D-221/D-222 ingredient labels) merged into B.
- Evidence: Shopify theme validator passes on every changed file. Preview of B (theme id confirmed) on OMEGA+++, LAMININE, DIGESTIVE+++, LAMIDERM APEX and CELLNERGY FOOTCHARGE at 1440 and OMEGA+++, IMMUNE+++ at 390: benefit line and quotes in place, One-Time chosen, checklist and Change shown, no horizontal scroll, no JS errors; FOOTCHARGE (no subscription, no reviews, no short summary) unchanged.
- Next: the size note ("New to LAMININE?") stays LAMININE only (dosing). Rollouts then tests B for the whole store; stop D-218 first.

## 2026-12-23 · pdp-b · Shopper journeys on PDP B, referral to checkout (D-220)

- Done: `tools/qa/pdp_b_journey.py`: three shopper journeys on theme 194831057205 at 1440 and 390 (iPhone, touch), each in a fresh browser, stopping on Shopify's checkout page (no order). (1) IBO link `?ref=Jeans` -> 120 Count One-Time -> drawer shows Jean Standard, locked (D-144) -> Checkout goes straight on. (2) No link -> Subscribe & Save 8 weeks -> sticky bar -> Checkout -> referral question -> Add My Referrer -> the app's search -> pick -> drawer shows the name -> checkout. (3) No link -> 30 Count -> question -> "No, Continue to Checkout" -> checkout with the store default.
- Evidence: every step passes at both widths. Before checkout the cart carries `Referral=Jeans` + `Referrer Name=Jean Standard` (1, 2) or `RetailDirect` with no name (3); the line carries the size and the Skio plan "8 weeks" at $39; checkout shows the same product and amount. B changes no referral code (diff with `origin/us`), and its Teqnavi Sync Engine and Enrollment Handler embeds and header group equal the live US theme's. No express checkout button on the LAMININE page. Real US orders since 2026-11-26 (Admin API): new customers who came with an IBO referral carry that IBO as their Exigo enroller (metafield `Exigo.Referral`), one exception that is likely an existing Exigo customer (L-042); web orders without `Referral` are a handful, the rest are Skio renewals, POS and the Claude connector.
- Note: the storefront answers 429 after a few fresh sessions; the script blocks images and fonts and waits 150 s between journeys. On mobile the checkout folds the order summary; the script opens it.
- Next: unchanged from 2026-12-22 (owner review, test tool and audience, stop D-218 first).

## 2026-12-23 · ingredients-labels · US ingredient lists live, label fact check (D-222)

- Done: Letisha approved the draft. `us` 1b84f59 pushed: IMMUNE+++ (+120), DIGESTIVE+++, LAMININE, OMNIA and Power Cream (+promotion) show the US label text on shop.lifepharm.com; US LAMININE pages say phyto protein. Label fact check added: `tools/qa/labels/us.json` (the text the site must show, from the labels) and `tools/qa/label_check.py` (locale and rendered pages); rule in CLAUDE.md §3 and `docs/knowledge/product-labels.md` (routine, EU label transcriptions).
- Evidence: before the push the live render check failed 7/7 pages (40 problems) and the draft passed 7/7; after the push live passes 7/7 (theme 193373995317). Live US theme files were compared with `origin/us` before pushing (same content). 390 and 1440 px: scrollWidth equals the viewport on the five products and /pages/laminine; only page errors are "Variant HTML: HTTP 429" from fast repeated requests. Theme guard: only the 3 old US FAILs.
- Next: Extrim Shape label from Letisha. EU locale from the EU labels on an EU draft theme, then UK (follows EU). Merge into `us-pdp-b` before PDP B is published. Carry the snippet to `master`/`eu`/`staging` with the EU work.

## 2026-12-22 · ingredients-labels · Ingredient lists from each country's label, US draft (D-221)

- Done: Priscillia's ingredient findings checked: the errors are in product data from 2024 (not the redesign). The US draft 194628845877 shows the current US packaging text Letisha sent (Dropbox "Products"): IMMUNE+++ (label 2026-06-23), DIGESTIVE+++, LAMININE, OMNIA and Cellnergy Power Cream, with each label's allergen line, in the buy-box dropdown, "Full ingredient list" and the PDP FAQ. US LAMININE copy says phyto protein. Worktree branch `ingredients-by-label-us`, not committed, nothing live.
- Evidence: draft pages fetched in Chrome (theme 194628845877 confirmed): IMMUNE, IMMUNE 120, DIGESTIVE, LAMININE, OMNIA, Power Cream and its promotion copy show the new terms and none of the old ones (Rice Bran, Ginkgo, Caviar, Arctic Root, 15 Billion, 45 AGU, Pea Protein, Polyvinyl Alcohol, Silicon Dioxide, Titanium Dioxide, Chlorophyll, Hemp Seed Oil); 390 px (Playwright) scrollWidth 390; Shopify validator: no new errors; theme guard: only the 3 old US FAILs.
- Next: Letisha confirms the draft; Extrim Shape label (not in the folder). Then EU locale from the EU labels (needs an EU draft theme), UK the same as EU (Letisha), merge with `us-pdp-b`, live after the owner's go-ahead.

## 2026-12-22 · pdp-b · LAMININE product page version B on an unpublished US theme (D-220)

- Done: `themeDuplicate` of the US live theme into "Lifepharm/us PDP B (A/B test)" (194831057205, unpublished); branch `us-pdp-b` with the owner's picks from the 10-strategy PDF (2B, 3B, 4A + icon row, 5A, 6A, 7E, 8A + 8B, 9B, 10A + 10B) and no purchase dialog. Files: Skio picker component, `lp-premium.js`/`.css`, `product-info`, `buy-buttons`, `option-value`, `lp-trust-row`, `lp-pdp-summary`, new `lp-guarantee-line` and `lp-review-quotes`, `main-product` schema, LAMININE template, `en.default` strings.
- Evidence: Shopify theme validator passes (two old warnings in `product-info`); the theme guard's 3 failures are on the US branch already (admin values). `tools/qa/pdp_b_check.py` at 1440 and 390: badges as on the live theme in whole dollars (cards $9 and $64; plan $13 on 30 Count, $49 on 120 Count; Add to Cart strike as live), Change opens the select, One-Time clears the badges, Choose 120 Count picks it, Details opens Shop Pay, HSA and Afterpay, sticky bar hidden until past the button and names the plan, quotes advance, sticky Add puts the chosen size and plan in the cart with no dialog, no horizontal scroll, no JS errors from theme code.
- Preview: `https://shop.lifepharm.com/products/laminine?preview_theme_id=194831057205`.
- Next: owner review; then decide the test tool and audience (stop the D-218 dialog test on the US first, both use the same pages). Afterpay's line keeps the 30 Count amount after a size change (the app's own widget, as on the live theme).

## 2026-12-22 · bsr-pack-pricing · Blood Sugar Reset Pack: $300 first pack, $200 each after (US, D-219)

- Done: Discount Function in a new app "LifePharm Pack Pricing" (`~/code/life-pharm-pack-pricing`), deployed, installed on the US by the owner, automatic discount active; interim Buy X Get Y deactivated. No theme change.
- Evidence: 17 fixtures pass; live draft-order calculation 8/8; storefront cart 3 packs $700; another product stays full price.
- Next: tell Letisha. The page still says "Buy 1, get the 2nd for $200" (true; she may want a line that every extra pack is $200).

## 2026-12-21 · pdp-plan-confirm · Purchase-choice dialog measured, US test without it, US Clarity to the owner's project (D-218)

- Done: `assets/lp-premium.js` (Clarity events and the US split), `snippets/lp-plan-confirm.liquid` (`data-lp-planq-test` on the US), `snippets/lp-deferred-apps.liquid` (US Clarity `xo0ed259zq`). All branches pushed (master ba8c4ab, uk 28ec498, us 9d888af, eu 57d3970, staging f83c5a9, uk-home-b edb10db, promo-glowgift a2eff25); staging and uk-home-b uploaded.
- Draft then live: US draft in real Chrome at 1440: skip adds Subscribe & Save at once; ask shows the dialog; Subscribe, One-Time and Esc send the right events and the item lands in the cart. Live: the US page carries the test attribute and `xo0ed259zq`; EU and UK keep the dialog for everyone; the live `lp-premium.js` on all three has the events. Layout untouched (no CSS change); not rechecked at 390.
- Findings: the EU JS error "cannot read properties of null (reading 'addEventListener')" (mostly collection pages) stopped on 15 Dec, when the EU redesign went live, and the share of EU sessions with errors fell by about three quarters; the rest is `importScripts` in a third-party worker (the theme starts none). The LAMININE add-to-cart drop from mid-November happened on the old US theme; desktop add-to-cart fell site-wide in the same weeks and Black Friday shoppers landed on `/collections/all` instead; the LAMININE drop alone is not significant (p about 0.1).
- Tested live (`tools/qa/plan_confirm_check.py`, fresh browser per case, 1440 and 390): US 16/16 on LAMININE (ask with Subscribe, One-Time, Esc then Subscribe, sticky bar; skip on main and sticky; picker touched first; "Don't ask me again" holds after a reload) and 8/8 on OMEGA+++ at 390; EU 8/8 and UK 8/8 (dialog for everyone, a stored skip is ignored). Events and cart contents match each case; no page errors. `tools/qa/e2e_flows.py` now answers the purchase question and reads `/cart` as the drawer (D-172): every flow passes on each store at one width or both; the rest failed only while the store served its 429 "Just a moment" check to the burst of automated loads (seen on a direct load), and mobile search is absent by design (D-108).
- Next: read the test in Clarity (US) after enough sessions; Shopify orders for Subscribe & Save share.

## 2026-12-19 · performance · Accordion stutter fixed: no inline-style test inside :has(), live (D-217)

- Done: `assets/lp-premium.css` (chat rule uses `html.lp-app-modal`), `assets/lp-premium.js` (the app-search watcher sets that class), guard check in `tools/harness/check_theme.py`, `tools/perf/accordion-jank.mjs`. All branches pushed, staging and uk-home-b uploaded.
- Live: desktop accordion toggles draw about 3 times as many frames, style and layout in long frames about 2,900 ms to about 260 ms at CPU 4x (US, EU, UK checked). Chat still hides under cart, dialogs and the app search; no JS errors; no horizontal scroll at 390 and 1440.

## 2026-12-19 · product · Timeline step titles from each step's text and search data, live (D-216)

- Done: `sections/lp-pdp-timeline.liquid` reads `lp.timeline.<handle>_<n>` from the locale (metafield heading as fallback); titles in `locales/en.default.json` (UK Wellness its own) and in the three Cellnergy block-mode templates. All branches pushed, staging and uk-home-b uploaded.
- Live: every timeline product on US, EU and UK shows the new titles (13 products checked per store, fetched from the live theme); each fits one line by measurement in the live card (three cards 200 px, four cards 123 px at 1000 px). `./init.sh --full` READY, Shopify validation passed.
- Note: the Chrome window could not be resized here, so 390 px was checked by measurement (text space 267 px) rather than by eye.

## 2026-12-19 · performance · Scroll stutter measured, fixes tried, none shipped (D-215)

- Done: `tools/perf/scroll-jank.mjs` (flicks with reading pauses, Long Animation Frames, BLOCK, INJECT, JSFILE). Phase 1 (apps staggered after the first touch) and Phase 2 (`lp-scrolled` by IntersectionObserver) measured no better; reverted, the draft restored. Nothing changed on the stores.
- Open (owner's call): start the apps after load once the page is still, without waiting for a touch (stutter about -25% product page, -55% Home), against D-208 and at a Lighthouse cost.

## 2026-12-19 · product · Size picker: no stuck size, no price flicker; gift card chooses One-Time (D-214)

- Done: `assets/theme.js` (failed variant fetch leaves the cache), `assets/lp-premium.js` (`syncUnits` before paint, plan from Skio), `assets/lp-premium.css` (gift link off while another plan is chosen). All branches pushed, staging and uk-home-b uploaded.
- Live: LAMININE per-frame trace on US, EU, UK shows no in-between prices (Subscribe and One-Time); a failed preload no longer blocks 15 mL; gift tap with Subscribe chosen picks One-Time; One-Time, OMNIA, back, sizes switch; 1440px no horizontal scroll.
- Open: "Cannot read properties of null (reading 'sequence')" comes now and then from a third-party script (seen on live before D-214). The OMNIA link carries the page's `selling_plan` (added by an app, not the theme).

## 2026-12-19 · offer · Gift row as a grey card with the struck price and Free (D-213)

- Done: `snippets/lp-gift-offer.liquid` ("+ OMNIA", struck price, "Free"), `assets/lp-premium.css` (grey card, the cart's saving highlight on the struck price, orange FREE). All branches pushed, staging and uk-home-b uploaded.
- Live US, EU, UK at 390px and US at 1440px: card 25px clear of the Free Shipping badge, highlight and orange computed, no horizontal scroll, no JS errors.
- Note: inside the plan picker `--lp-amber` is hex, so gift CSS uses plain colour values.

## 2026-12-19 · offer · Gift row links to OMNIA, picture cut to the bottle (D-212)

- Done: `snippets/lp-gift-offer.liquid` (link, CDN region crop for `omnia`, line from Theme settings > Gift offer), `assets/lp-premium.css` (picture sized to the bottle, line 12px), new setting `lp_offer_gift_note`. All branches pushed, staging and uk-home-b uploaded.
- Live US, EU, UK at 390px and US at 1440px: picture 31 x 60 px with room above and below (made smaller after the first pass), "for healthy and glowing skin" at 12px, tap opens /products/omnia, no horizontal scroll, no JS errors.
- Dropped: narrowing Gorgias Convert's question strip on phones (tried on the draft, owner kept Gorgias as it is).

## 2026-12-19 · performance · Size taps paint before the re-render, INP (D-211)

- Done: `assets/theme.js` `onOptionChanged_fn` waits one frame before `selectCombination`. All branches pushed, staging and uk-home-b uploaded; live UK, US, EU serve it (CDN file checked).
- Live US product page, INP median of 3 (CPU 4x mobile): 2nd size tap 472 to 96 ms; 1st tap 536 to 456 ms, the rest is Gorgias starting on the first interaction (owner keeps Gorgias as it is). Checked at 390px on all three stores and 1512px on US: variant, URL, picture follow; rapid taps end on the last; no horizontal scroll, no theme errors.
- New tools: `tools/perf/inp.mjs` (INP per interaction), `tools/perf/prof.mjs` (CPU profile of one tap) (L-118).
- Next: field INP (CrUX p75, 262 ms) updates over 28 days: re-check PageSpeed weekly. Lower-priority theme candidate: the language dialog `open()` forces a layout (184 ms, mostly Gorgias).

## 2026-12-19 · performance · Klaviyo loads on first interaction (D-210)

- Done: Klaviyo onsite embed off on US and EU; `snippets/lp-deferred-apps.liquid` loads `klaviyo.js` on first touch, key or scroll, or at once for Klaviyo email clicks (`_kx`). All branches pushed, staging and uk-home-b uploaded; live US and EU checked in Chrome (0 Klaviyo requests on load, loads after a scroll, API answers, no console errors).
- Draft, 10 v 10: popup no longer lands in Lighthouse runs (spoiled runs 4 of 10 to 0); score, TBT, LCP unchanged within noise. Per-app measurement (L-117): no single app moves LCP; GTM/Facebook and Weglot were left as they are (owner).

## 2026-12-19 · performance · Pictures below the hero wait for it (D-209)

- Done: `snippets/lp-hold-img.liquid` on hero slides 2+, press logos, steps, product tab cards, science and life pictures; released by the after-view loader. All branches pushed, staging and uk-home-b uploaded; live UK, US, EU checked in Chrome (no picture left held, below-the-fold pictures start after the hero, no console errors, no horizontal scroll); PDP and collection unaffected.
- Lighthouse US mobile: images before LCP 431 to 70 KB. Draft (5 v 5): LCP 3.44 to 3.28 s, score 62 to 68. Live (6 v 5): LCP median unchanged at 2.9 s, FCP 1.75 to 1.58 s.
- Next for LCP: the 101 KB (gzip) HTML, half of it inline app code (Globo Form Builder, CustomerHub): owner's decision (L-117).

## 2026-12-19 · performance · Gorgias chat and Clarity load on first interaction (D-208)

- Done: embeds off, `snippets/lp-deferred-apps.liquid` loads them on first touch, key or scroll; stand-in bubble opens the chat on tap. master 664cb0c, uk bb3f046, us 76d2d52, eu 9cc5846, staging and uk-home-b uploaded. Live themes checked by Admin API.
- Live US homepage, Lighthouse mobile median of 3: score 60 to 78, TBT 1447 to 690 ms; no Gorgias or Clarity request before interaction, no console errors; tap on the stand-in opens the chat (US draft).
- Open: the UK still loads Gorgias at once through its old 1-click script tag (L-116), removal is the owner's call in Gorgias. The Klaviyo popup inflates single PageSpeed runs. 390px size of the stand-in (50px) checked by CSS, not yet on a phone.

## 2026-12-19 · cart · Footer design 1C live on every store (D-207)

- Done: owner picked 1C from the 15-option canvas (3 orders x 5 designs). Saving row has its tag icon on the left; HSA/FSA and free shipping are two pills above Checkout. us 919ff87, eu 264ee7b, master 5384688, uk a3f702b, staging 4605154 and uk-home-b 618c048 (uploaded). Live themes checked by Admin API.
- Checked on the US draft in Chrome at desktop width; not yet looked at on a real 390px phone.

## 2026-12-19 · cart · Checkout button carries the total, compact footer, live on every store (D-206)

- Done: us cbc4a47, eu 0921f8d, master 775636d, uk 43a6059, staging 33f43d2 (uploaded), uk-home-b db85576 (uploaded). Live themes checked by Admin API (new footer present).
- Checked on the US draft in Chrome: footer order, struck price and total in the button, You're saving, no per-line tick, no horizontal scroll; a $1,234.00 total still fits the button at 390.
- Next: the owner finds the order odd; 3 orders x 5 designs are being drafted as mockups.

## 2026-12-19 · store data · HSA/FSA on every US product (D-204); laminine-product page hidden (D-205)

- Done: us 9ba70ff, staging 4b41f35 (uploaded): `lp_hsa_mode` "only" to "all" in `config/settings_data.json`. Live US theme reads "all" (Admin API). Pages: `laminine-product` unpublished on US, UK, EU and staging; live storefronts answer 404.
- Checked live in Chrome: "Pay with HSA/FSA via Truemed" on LAMININE, OMEGA+++, DIGESTIVE+++, IMMUNE+++, LAMIDERM APEX and CELLNERGY WELLNESS. Cart tick not re-checked (same eligibility snippet).
- Next: owner picks a 301 target for `/pages/laminine-product` (`/pages/laminine` or `/products/laminine`).

## 2026-12-18 · performance · Skio starts after the first picture, live on US, EU, UK (D-202)

- Done: us 8605727, eu 729f38e, master 4dc47dd, uk e86a862, staging 1139c04 (uploaded), uk-home-b ce06555 (uploaded), promo-glowgift 6ce75dc (uploaded); one file, `layout/theme.liquid`.
- Evidence, simulated slow phone (1.6 Mbps, CPU 4x, median of 6): homepage LCP 2.70 to 2.45 s, Science 2.75 to 2.45 s, cart ready 3.4 to 3.0 s, CLS 0. Live on the three stores: Skio after the first view on the homepage, in the head on the product page, Subscribe & Save reaches the cart (390), no horizontal scroll, no new JS errors. US draft: menu (390), quick add at 390 and 1440.
- Not checked: subscription at 1440, and the US product page at 1440 (429 from the storefront); the product page's code is unchanged.
- Field data still says Failed (LCP 2.5 s): it is a 28-day average and mostly covers the old theme.
- Next: field data again in mid January.

## 2026-12-18 · pdp · OMEGA+++ clinician reviews back on, live on US, EU, UK (D-201)

- Done: master b1b93f2, us 8b56325, eu 3288b39, uk 549fc69, staging 42c70f3 (uploaded), uk-home-b 17dc0f4 (uploaded), promo-glowgift (uploaded).
- Evidence: US draft then live US in real Chrome: both clinician reviews render between the comparison table and Customer Reviews, no console errors; live theme files on EU and UK carry the change (API). Theme guard: no new FAILs.
- Next: UK compliance call (see D-201).

## 2026-12-18 · payments · HSA/FSA tick and Truemed note in the cart, live on US (D-200)

- Done: master 466a965, us 969c1f8, eu 66fd0f5, uk 9a15834, staging 6770161 (uploaded), uk-home-b a0e6623 (uploaded), promo-glowgift (uploaded).
- Evidence: US draft, then live US (real Chrome, test cart saved and restored): IMMUNE+++ 120 line shows "Pay with HSA/FSA", DIGESTIVE+++ line does not, one "HSA/FSA eligible via Truemed" note in the drawer and on the cart page, product page line unchanged; no JS errors. Theme guard: no new FAILs on any branch. 390 px not checked in the browser (the window did not resize); the tick and note are short single-line flex rows.
- Next: Letisha's list of Truemed-approved products (TD-016). The current list reaches almost no retail shopper: seven are IBO-only packs, two are unlisted copies.

## 2026-12-18 · performance · Homepage videos without 22 font files, live on US, EU, UK (D-199)

- Done: us a4a04e1, eu e93f81b, master 0f2e0f5, uk 053b0ab, staging b83cd6d (uploaded), uk-home-b 68056c6 (uploaded); one line in `templates/index.json`.
- Evidence: real Chrome, live: EU and UK 22 TTF files (1,383 KB, from 1.2 s and 1.5 s) before, 0 after; US 22 before, 0 after. Carousel the same height with 24 videos on the three stores.
- PageSpeed mobile, US: page weight 6,255 KiB before (one run, 2026-12-17, before D-196 too), 4,700 to 4,738 KiB after (three runs). Score 80 before, 74, 77 and 81 after; largest paint 3.0 s before, 3.2 to 3.4 s after: **no gain in the score**, the runs differ by 7 points on their own. Agentic Browsing 3/4 to 4/4 (D-196). Speed Index 15 to 17 s is still the Klaviyo popup.
- Next: field data again in mid January (28-day average; LCP 2.5 s, FCP 2.4 s on 2026-12-18).

## 2026-12-18 · gift-offer, performance · Gift shows with 50 mL only, live (D-198); Tolstoy copy without fonts on the US draft (TD-050)

- Done, live: us 985908a, eu ed16dc0, master fb13faa, uk 6e233e1, staging 8605f21 (uploaded), uk-home-b 8cdebaf (uploaded), promo-glowgift e2dd500 (uploaded).
- Evidence: live on the three stores at 390 and 1440: 15 mL is a plain option, 50 mL shows the gift and badge, back to 15 mL hides them, the promo link opens on 50 mL One-Time with the gift, no horizontal scroll. US draft cart: 15 mL alone is $59 without gift or code; 50 mL gives OMNIA at $0 and GLOWGIFT, $172.
- Done, draft only: the Tolstoy copy is published (on no live theme) and its id is in `templates/index.json` of the US draft. Real Chrome at 1485 and 500 wide: 0 TTF files (live: 22), same height and 24 videos as live, arrows and player work.
- Known: "t is not a function" in the console comes from the Stamped review app's own script (widget.min.js), not from the theme's code.
- Next: the owner's OK, then the same id on every store. After 2026-12-31 23:59 PT take the GLOWGIFT slide down and switch the gift offer off.

## 2026-12-17 · gift-offer · Gift row with a Free Shipping corner badge, live on US, EU, UK (D-197)

- Done: us 867efaa, eu ef4ee11, master 9b6256d, uk fe50316, staging e172684 (uploaded), uk-home-b 569b7cd (uploaded), promo-glowgift 0a3c331 (uploaded).
- Evidence: live on the three stores at 360, 390 and 1440: badge and texts right on 15 mL and 50 mL, a tap chooses 50 mL and One-Time, badge never over the text, no horizontal scroll, no JS errors. US draft: Add to Cart gives LAMIDERM + OMNIA Free + GLOWGIFT, Subscribe adds no gift, with 10OFF winning OMNIA is taken off. "One-Time Purchase" stays on one line at 390 (it wrapped before); at 375 and below it still wraps.
- Open: Tolstoy widget without fonts is ready as a draft copy (TD-050), waiting for the owner's OK to publish it and test it on the US draft theme.
- Next: after 2026-12-31 23:59 PT take the GLOWGIFT slide down and switch the gift offer off.

## 2026-12-17 · performance · Promo slideshow: accessible links, faster first picture, live (D-196)

- Done: us b202186, eu 8479547, master 6376233, uk 4ba3d7f, staging 45810fc (uploaded), uk-home-b 885c6ee (uploaded), promo-glowgift b07ecf7.
- Evidence: Lighthouse 13 live, two runs per store: "Accessibility tree" and link name pass on US, EU and UK (failed before). US live on a slow phone (1.6 Mbps, CPU 4x): largest paint 10.2 s before (median of 5), 6.6 s after (median of 4); first paint 1.65 s before, 1.85 s after. One file per device at 390 and 1440, no horizontal scroll. `./init.sh --full` READY.
- Known: the report's field numbers are a 28-day average. Speed Index 17 s is the Klaviyo popup opening at about 10 s, not a slow page.
- Next: Tolstoy widget fonts (tech debt), then read the field data again in January.

## 2026-12-17 · gift-offer · Gift offer for every shopper, live on US, EU, UK (D-195)

- Done: us e7c0828, eu 7c36b49, master 6ccac6d, uk 1365833, staging fdb3bea (uploaded), uk-home-b b64fcfa (uploaded), promo-glowgift 67762d1 (uploaded). Live themes compared with git: same content on each store.
- Evidence: live on the three stores without any link parameter, 390 and 1440: tiles visible on 15 mL, a tap chooses 50 mL and One-Time, Add to Cart gives LAMIDERM + OMNIA Free + GLOWGIFT ($172, €195, £189), Subscribe adds no gift, no horizontal scroll, no JS errors. US draft: with 10OFF winning, the OMNIA line (58.50) is taken off. `./init.sh --full` READY.
- Not seen: another code typed at checkout itself (outside the theme's reach).
- Next: after 2026-12-31 23:59 PT take the GLOWGIFT slide down and switch the gift offer off.

## 2026-12-17 · referral · Share link and default ?ref= fixed, pick rule live on US, EU, UK (D-193, D-194)

- Done: us 85d3403, eu 43e82ed, master 152fd4a, uk f30030d, staging 05803d0 (uploaded), uk-home-b and promo-glowgift (uploaded). Live themes compared with the pushed files: equal on each store.
- Evidence: the header link test failed on EU live before (Jeans became RetailDirect) and passes on EU and UK live after (new tab, `/cart?ref=retaildirect`, `/cart?ref=CorpOrphan`). Share on EU live: none gives CorpOrphan, Jeans gives Jeans, a changed referrer gives the new one; on the US and UK drafts the same with their defaults. Opened link: products and Referral arrive. Pick, remove and another IBO link checked on the UK draft. `./init.sh --full`: ready.
- Not seen: a real order through to Exigo; sharing as a signed-in IBO (customer type 3); a friend with a saved IBO opening a link without a referrer. Automated runs hit the storefront limit (429) after a few pages: leave 10 minutes between them.
- Next: a type 3 test account from LifePharm, then a test order.

## 2026-12-17 · cart · Cart redesign live on US, EU, UK (D-191); referrer pick rule held on the draft (D-192)

- Done: us 1eb2565, eu cddfe30, master 70fed1b, uk c0e1637, staging 498fb7b (uploaded), uk-home-b 6bae6b1 (uploaded). Live themes compared with the pushed files: 7 of 7 equal on each store.
- Evidence: live on the three stores: drawer fills 390x844 and is a panel at 1440, no horizontal scroll, no JS errors, the bin opens the dialog with the item's name, Cancel keeps the cart, chat bubble hidden while the cart is open. On the US draft: plus, gift removed and last item removed all match the server cart. `./init.sh --full`: ready, theme check at baseline.
- Held: D-192 is commit eaa0c29 on `promo-glowgift` (US draft 194628845877). A pick works and stays editable; opening its `?ref=` address again is not proven yet (storefront rate limit stopped the test).
- Next: Rori's answer on D-192, then port it to every branch. Do not copy `assets/lp-premium.js` from the draft before that: it contains D-192.

## 2026-12-17 · gift-offer · Gift tiles and amber selected state live on US, EU, UK (D-190)

- Done: us 3e20e52, eu f13b99a, master b29e6c8, uk dab0c42, staging 12bc1d7 (uploaded), uk-home-b e5afda2 (uploaded).
- Evidence: live at 390 and 1440 on the three stores through the offer link: two tiles, no horizontal scroll, no JS errors; Add to Cart gives LAMIDERM + OMNIA Free + GLOWGIFT, subtotal $172 / €195 / £189. LAMININE (3 sizes) checked on the US draft. `./init.sh --full`: 0 fail, theme check at baseline.
- Next: after 2026-12-31 23:59 PT take the GLOWGIFT slide down and switch the gift offer off. Sold-out size card not seen in the new style.

## 2026-12-17 · gift-offer · Amber selected state and gift tiles on the US draft (D-189)

- Done: `promo-glowgift` latest commit, uploaded to the US draft 194628845877. Nothing live changed.
- Evidence: draft at 390, 320 and 1440, One-Time and Subscribe chosen: no horizontal scroll, no JS errors. Liquid validator and theme guard: 0 fail.
- Next: on the owner's OK, port to master, us, eu, uk, staging and uk-home-b (the selected state changes every product page: check one 3-card product and one sold-out size first), and update the selected-card line in CLAUDE.md section 2.

## 2026-12-17 · gift-offer · Gift offer as two quiet rows, indented with a plus, on the US draft (D-187, D-188)

- Done: `promo-glowgift` latest commit, uploaded to the US draft 194628845877. Nothing live changed.
- Evidence: draft at 390, 320 and 1440: nothing cut off, no horizontal scroll, no JS errors. Liquid validator and theme guard: 0 fail.
- Next: on the owner's OK, port to master, us, eu, uk, staging and uk-home-b (each store needs "Gift benefit line" in its settings).

## 2026-12-17 · gift-offer · Gift value panel on the US draft (D-186)

- Done: `promo-glowgift` latest commit, uploaded to the US draft 194628845877: snippet, CSS, locale, setting "Gift benefit line". Nothing live changed.
- Evidence: draft at 390, 320 and 1440: nothing cut off, no horizontal scroll, no JS errors; saving reads $89.00. Liquid validator and theme guard: 0 fail.
- Next: on the owner's OK, port to master, us, eu, uk, staging and uk-home-b (each store needs the benefit line in its settings).

## 2026-12-17 · gift-offer · Ticked "Included With Your Order" list on the US draft (D-185)

- Done: `promo-glowgift` fb136a3 and b315090, uploaded to the US draft 194628845877 (gift offer settings switched on there again). Nothing live changed.
- Evidence: draft at 390, 320 and 1440: no horizontal scroll, no JS errors; One-Time shows the list and the sticky gift, Subscribe hides the sticky gift. Liquid validator: all files pass. Add to cart not repeated (its code is unchanged).
- Next: on the owner's OK, port snippet, CSS and locale strings to master, us, eu, uk, staging and uk-home-b.

## 2026-12-17 · GLOWGIFT live on the UK and EU stores too (D-183)

- master 76ebbf1 (UK) and eu e5380f0: homepage banner, promo bar with countdown, gift offer on. uk, staging, uk-home-b: section and locale only (staging and UK B themes uploaded).
- Evidence (live, user's cart saved and restored each time): UK theme 189821452674: bar 15d 00h to 31 Dec 23:59 UK time, Shop Now lands on One-Time with the OMNIA row, Add to Cart gives LAMIDERM £189 + OMNIA Free, GLOWGIFT applicable. EU theme 168919728345: bar to 31 Dec 23:59 PT, same flow, LAMIDERM €195 + OMNIA Free, GLOWGIFT applicable. No JS errors. Theme guard: master 0 fail; eu only its 6 old instalment-journey FAILs.
- Next: UK banner fine print says 11:59 PM PT while the UK discount ends at 00:00 GMT (owner to decide: extend the UK discount or new UK image). After the end: take the slide down and switch the gift offer off on all three stores; US GLOWGIFT code has no end date.

## 2026-12-17 · Beige to the style guide's light grey; GLOWGIFT bar names 50 mL (D-182)

- Letisha: "can you specify LAMIDERM 50 ML here" → US live bar and the draft read "Buy LAMIDERM 50 mL, Get OMNIA Free" (us 3aecce7, promo-glowgift f6e63e0, draft upload).
- Letisha: "change all the beige on the site to the light grey we normally use on our style guide" → #E2E3E4 everywhere beige was (token, footer, selected cards #F1F1F2, lines #CFD1D2); muted text #5F5E60 for AA. `tools/brand/beige_to_grey.py` run on master, us, eu, uk, staging, uk-home-b, promo-glowgift and News (lp-news.css).
- Evidence: US GLOWGIFT draft 194628845877: `--lp-sand` 226 227 228, selected size card rgb(241,241,242), footer rgb(226,227,228), no horizontal scroll, no JS errors. `./init.sh --full`: 0 fail, theme check at baseline.
- Next: check the cart drawer and collection filters on a live store; orange footer headings on the grey are pre-existing low contrast (as on the sand).

## Snapshot (overwrite each session)

- **Active feature:** `news-data` steps 1 to 3 done (D-124, D-125: News posts render structured fields in the Bloggle format on the unpublished theme; pilot post filled; D-126: cards anywhere in the text); `geo-001` passing on the drafts (D-118: cross-store hreflang, store suggestion, footer Region row), goes live with the publish; `perf-001` still in progress (TD-039). Off-repo: `int-002` lpsync (private marketing repo).
- **Theme state (2026-12-16):** live on every store: `master` = UK 189821452674, `us` = US 193373995317, `eu` = EU 168919728345, `news` = News 190930518311, all connected, so a push goes live at once. `staging` = 193151959352 (API upload, live on the staging store). UK test draft: B theme 190162272642 (`uk-home-b`, API upload).
- **Waiting on Letisha / owner:** owner fixes from the storefront QA (TD-023 to TD-031: the 0.00 jade roller, CELLNERGY WELLNESS 110V first on the UK and Europe, the UK footer Join Us link, which claims apply to skin care and devices, Stamped settings), apps Keep/Remove decisions (`apps-001`), News review (`news-001`), science hero artwork + video (`sci-002`), checkout extension deploy approval (`ref-002`), publish approval (`launch-001`), Impact 7.2.0 in a library (`ms-003`), which products Truemed accepts for the US HSA/FSA note (TD-016), Stamped review requests for the products with no reviews (TD-019), struck reference prices and the compare-at field (TD-022).
- **Known risks:** see [tech-debt.md](tech-debt.md) (top: customer data in public CSVs).
- **Next suggested step:** pick one `not_started` or newly requested item; run `./init.sh` first.

## Entry template

```
## YYYY-MM-DD · <feature id> · <one-line summary>
- Done: ...
- Evidence: commits, ./init.sh --full result, draft checks (390/1440), screenshots
- Decisions: D-NNN added? (docs/DECISIONS.md)
- Lessons: L-NNN added? (docs/LESSONS.md)
- Next: ...
- Blockers: ...
```

---

## 2026-12-17 · gift-offer · GLOWGIFT live on the US store (D-181)
- Done: `us` commit 0343803: `sections/lp-promo-bar.liquid`, `sections/header-group.json`, `templates/index.json`, `lp.promo_bar` strings and the Gift offer settings (current) from the draft; live US theme files were compared with git first (equal).
- Evidence: theme guard on the `us` copy: no new failures (3 old FAILs in ibo-pack, minimal, signup-fee product templates, untouched); Shopify validator: all five files valid. Live US theme 193373995317 (main): promo bar with countdown and GLOWGIFT slide on the homepage; Shop Now lands on One-Time with the OMNIA row; Add to Cart gives LAMIDERM $172 + OMNIA Free, GLOWGIFT applicable, total $172; no JS errors; user's cart restored.
- Next: after 2026-12-31 23:59 PT take the GLOWGIFT slide down and switch the Gift offer off (the bar hides itself). EU and UK only on the owner's word.

## 2026-12-17 · chat-yield · Chat widget steps aside from buy buttons (D-180)
- Done: `initChatYield` in `assets/lp-premium.js` and its CSS in `assets/lp-premium.css`: Gorgias launcher and suggested questions fade out while they would cover the buy box buttons, the sticky bar or the drawer's Checkout; measured at rest (lift included) and by the visible bubble; open chat untouched.
- Evidence: US draft 194628845877 at 1512 wide: Add to Cart at the bottom edge hides launcher and questions, low hides the questions only, middle/top/past (sticky)/footer show both; drawer open hides the launcher over Checkout; open chat untouched, closing it re-measures; no JS errors. Phones not seen directly (the browser window could not be resized): the rest-position and inset rules were checked by hand against the 29px lift. `./init.sh --full`: 0 fail.
- Decisions: D-180. Lessons: L-110.
- Next: owner to glance at a phone (390px) with the sticky bar on and off.

## 2026-12-17 · gift-offer · Gift offer only through the banner link; gift row in the One-Time option and the sticky bar (D-179)
- Done: `?offer=<code>` gate (head script, sessionStorage), One-Time preselected on arrival, compact gift row slotted into the Skio One-Time option, gift image and "+ OMNIA FREE" in the sticky Add to Cart, settings text updated (end label setting dropped), locale trimmed; draft banner and promo bar links carry `&offer=glowgift`.
- Evidence: US draft 194628845877: direct PDP visit shows nothing and a 50 mL one-time add gives LAMIDERM only, no code; banner click lands on One-Time with the row and the sticky gift; Subscribe hides the sticky gift, 15 mL removes the row; sticky ADD gives LAMIDERM + OMNIA Free + GLOWGIFT (applicable). Row fits one line at a 358px picker; no JS errors; user's cart restored. `./init.sh --full`: 0 fail.
- Decisions: D-179.
- Add to cart speed (owner: "ada delay ... 1 detik"): root cause was three cart calls before the theme's add with no busy state (1.8 s dead button, 2.95 s to drawer). Fixed: gift rides in the theme's add via `formdata`, code first only when missing, busy at once, double press guarded. Measured on the draft: busy 11 ms; drawer 1.5 s first add, 1.0 s with the code on (plain add 0.9 s); request bodies checked (one-time, subscription untouched, direct visit untouched); triple press gives one add (L-109).
- Next: switch the offer on for a live store only on the owner's word.

## 2026-12-17 · gift-offer · Gift offer in sync from product page to checkout; GLOWGIFT on the US draft (D-178)
- Done: theme settings > Gift offer; `snippets/lp-gift-offer.liquid` (buy box card: on / plan / size), `snippets/lp-gift-offer-config.liquid`, `initGiftOffer` in `assets/lp-premium.js` (gift line and code added before the theme's add, cart kept in step after), gift line in `snippets/lp-cart-line.liquid` (Free Gift label, "Free", no stepper). Off on every store; on in the US draft 194628845877 with GLOWGIFT. Draft promo bar without the code chip; banner and bar link to the 50 mL variant. Add Referrer row only after a removal (D-175 refinement).
- Evidence: draft at 1512 and a 350px card: 50 mL one-time add gives LAMIDERM + OMNIA Free + GLOWGIFT (applicable) in one drawer render; quantity 2 gives 2 OMNIA free; checkout opens with GLOWGIFT, OMNIA FREE, savings $130; removing the gift removes the code and it is not re-added; removing LAMIDERM empties gift and code; Subscribe & Save adds no gift and no code; no JS errors. `./init.sh --full` 0 fail.
- Decisions: D-178. Lessons: L-107 (BXGY codes skip subscriptions), L-108.
- Next: owner/Letisha review the draft; to go live, the owner approves publishing the draft or turning Gift offer on in the live US theme (UK and Europe have GLOWGIFT too, same rules).
- Blockers: none.

## 2026-12-17 · study-links · Dead study links gone from store data too; Achilles study off the UK (D-176)
- Done: `tools/store-audit/fix_dead_links.py` (dry run by default, backup, read-back) on staging, UK, US and Europe: 118 values, 171 links in product metafields and articles (23 of them study 1, which also sat in product data); OMNIA study title corrected. Theme (master, uk, us, eu, staging, uk-home-b): study 1 opens the PDF in Shopify Files; the Achilles heel study removed on the UK branches (19 studies there, 20 elsewhere).
- Evidence: every value read back equal to what was sent; second dry run finds nothing left to change; UK draft B at 390 and 1440: 19 links open, filter counts right, no horizontal scroll, no JS errors; `./init.sh --full` 0 fail.
- Left (LifePharm to answer): five old price lists in the article "Important update regarding pricing changes" and the old LAMIDERM APEX page (`lifepharm.com/media/lamidermapex/`) in four articles, US and Europe. Two draft CELLNERGY WELLNESS products on the UK keep the old Achilles link (not visible).

## 2026-12-17 · ref-drawer · No pop-up once a referrer is set; drawer row changes or removes it (D-175)
- Done (master, uk, us, eu, staging, uk-home-b): `assets/lp-premium.js` (`initReferralCheckout`: straight to checkout with a referrer, `removeReferrer`, inline confirm, lock guards), `sections/cart-drawer.liquid` (name chip with pencil, bin, confirm, removed note), `snippets/lp-referral-nudge.liquid` (confirmed state and its CSS gone, row styles), `locales/en.default.json` (new `lp.referral` keys, unused ones dropped). B 190162272642 and staging 193151959352 by API upload.
- Evidence: B 190162272642: picked referrer → Checkout opens checkout with no dialog; no referrer → dialog asks; bin → confirm (focus on Keep) → Keep returns focus to the bin; Remove → `Referral` = retaildirect, `Referrer Name` empty, home `?ref=retaildirect` with the drawer open and "Referrer removed."; outside `?ref=jeans` → locked, no pencil or bin, forced clicks change nothing; row fits a 390px drawer (name truncates, bin 44px); no console errors; validator passes, `./init.sh --full` 0 fail.
- Fix (same day, owner found on US): Remove came back (Teqnavi kept its stored referrer, L-106) → Remove clears `sync_engine_referral` and the app session; Change from the drawer did not reopen the drawer after the app's reload → reopen flag set on `pagehide`. Staging 193151959352 (same Teqnavi as the US): pick → drawer opens; Change by name → drawer opens with the new name; Remove → `Referral`, `referrer_webalias` and the app's storage all RetailDirect, still RetailDirect on the next page; console clean. Sync audit (owner: "pastikan semuanya sync sampai checkout, including cart attribute"): our `Referrer Name` lagged one change behind (the app's reload cancelled the write and a sessionStorage note blocked the retry) and outlived a return to the default → `writeName` now compares with the cart's real value and clears the name when `Referral` is a default. After pick, change and remove: `Referral` = `referrer_webalias` = app storage, `referrer_name` = `Referrer Name`, `ReferralSessionId` = the app session; Teqnavi's checkout Referral block shows the same (Nadine Smith, James Smith, then Corporate Retail Direct). UK B: `Referral`, `Referrer Name` and exigoscript's `refId` cookie agree after pick and remove. Then (owner: "row ini ganti ke buat milih lagi"): the "Referrer removed." line became an "Add Referrer" row shown whenever no referrer is set; B 190162272642: Add opens the app search, pick → drawer with the name, Remove → Add row back, fits a 390px drawer (button never truncates), console clean.

## 2026-12-17 · ref-entry · Change stays in the drawer after picking a referrer (D-174)
- Done (master, uk, us, eu, staging, uk-home-b): `assets/lp-premium.js` (`initReferralCheckout`: `lp-ref-entry` only from outside the store), `snippets/lp-cart-redirect.liquid` (records a link to /cart). B 190162272642 and staging 193151959352 by API upload.
- Evidence: B 190162272642: internal link with `?ref=` (same-origin referrer) → nothing recorded; typed `?ref=` → recorded; typed `/cart?ref=` → recorded, home with the drawer open; no console errors; validator passes.
- Found by the owner on US: after a dialog pick, Change showed once, then vanished on the next page view.

## 2026-12-17 · study-links · Study links no longer open a 404 (LifePharm team's list, D-173)
- Done (master, uk, us, eu, staging, uk-home-b): 12 studies and the FOOTCHARGE manual now open the copies in Shopify Files, on Our Studies, Science and the FOOTCHARGE FAQs; on the US and Europe also the IMMUNE+++ and joint pain pages, and on the US the event registration and enrol pages (Product Booklet). The new guard check warns on `lifepharm.com/media`.
- Evidence: each PDF opened and its title matched to the study; UK draft B at 390 and 1440: links open, no horizontal scroll, no JS errors; `./init.sh --full` 0 fail.
- Left: the same dead links in product metafields (`custom.studies`, manuals) and blog articles on the stores (data, needs the owner's OK); the Achilles heel study on the UK (D-173); study 1 (omicsonline.org) did not answer; staging refuses `page.enroll-page.json` (a section it uses is missing there).

## 2026-12-17 · cart-page-off · No cart page: /cart opens the cart drawer (D-172, Rori)
- Done (master, uk, us, eu, staging, uk-home-b): new `snippets/lp-cart-redirect.liquid` replaces `snippets/lp-checkout-return.liquid` (render in `layout/theme.liquid`); `templates/cart.json`: `custom_liquid_E3qpCr` (old referral box) `"disabled": true`, merged per branch. B 190162272642 and staging 193151959352 by API upload.
- Evidence: B 190162272642: /cart?utm_source=… → home with the UTM and the drawer open; checkout cart icon from the LAMININE page → back on LAMININE with the drawer open; /cart without JS = 200 with the cart page and no old box; no console errors; `./init.sh --full` 0 fail, theme check at baseline; Shopify validator passes.
- Left: Rori tests shared cart, back to cart from checkout and the drawer referral on the live stores.

## 2026-12-16 · cart-drawer-speed · Cart drawer light and quick, ignored taps fixed (owner, D-171)
- Done (master, uk, us, eu, staging, uk-home-b): `assets/theme.js` (one compositor slide; no second drawer on refresh, L-102), `assets/lp-premium.js` (price label no longer rewrites itself for ever, L-103), `assets/lp-premium.css` (trust line animation pauses while the drawer is closed). New check `tools/qa/cart_drawer_check.py`.
- Evidence: `./init.sh --full` READY. UK page with the local files, 4x CPU slowdown: open about 305 ms (was 725), close about 240 ms (was 800), 32 of 32 real taps answered (was 3 to 6 ignored of 12).
- Next: the menu, search and filter drawers still use the theme's slower motion; same change if the owner wants it.

## 2026-12-16 · checkout-return + cart-page-fit · Back from checkout opens the drawer; cart page fits phones (owner)
- Done (master, uk, us, eu, staging, uk-home-b): `snippets/lp-checkout-return.liquid` + render in `layout/theme.liquid` (D-170). `assets/lp-premium.css`: on the cart page the referral search field shrinks, the share link wraps, the IBO tooltip spans its heading (its fixed 300px box ran off a phone screen even while hidden), side padding on phones.
- Evidence: B 190162272642: checkout cart icon → back on the LAMININE page with the drawer open; /cart opened directly stays the cart page; order column at 340px: nothing past its edge (search field 183px). Validator: no new findings.

## 2026-12-16 · compare-at-undo · Compare-at prices cleared again (owner, D-169)
- Done: every variant changed in D-168 restored from the backup (re-run: 0 left on all four stores); `show_discount: false` removed from `config/settings_data.json` on every branch and on staging 193151959352 and B 190162272642.

## 2026-12-16 · compare-at · Compare-at prices filled in the admin (owner, D-168)
- Done: compare-at = the struck price the theme already showed, on UK, US, EU and staging (`productVariantsBulkUpdate`, dry run first, live values spot-checked: £188, £206, $520, $195, €147, €216). "On sale" badge off in `config/settings_data.json` on every branch, and on staging 193151959352 and B 190162272642 by API upload.
- Evidence: re-run reports 0 variants left to change on all four stores; B theme: no `on-sale-badge` on cards or PDP, LAMININE Family Pack ATC still struck £500. UK checkout checked: no struck price (expected).
- Next: struck prices in checkout need a checkout UI extension (waiting on the owner).

## 2026-12-16 · cart-footer-size · Smaller cart footer text (owner)
- Done (master, uk, us, eu, staging, uk-home-b): `assets/lp-premium.css`: "You’re saving" row 12px, "Tax included…" note 11px, free delivery line 13px with a 26px icon chip. B 190162272642 and staging 193151959352 by API upload.
- Evidence: `./init.sh --full` READY; computed sizes on the B theme 12px / 11px / 13px, icon 26px.

## 2026-12-16 · cart-trust-rotate · Mobile trust line rotates every 3s; smaller saving row (D-167)
- Done (master, uk, us, eu, staging, uk-home-b): `assets/lp-premium.css` only. B 190162272642 and staging 193151959352 by API upload.
- Evidence: `./init.sh --full` READY; on the B theme with the mobile rules applied, the trust row stays 19px tall and the two lines alternate at 0s, 3s and 6s; saving row 13px. Headless checks on the UK storefront now meet a bot check, so this was verified in Chrome.

## 2026-12-16 · cart-saving-in · The saving row eases in when a saving appears (D-166)
- Done (master, uk, us, eu, staging, uk-home-b): `data-lp-save-row` in `sections/cart-drawer.liquid`, ease-in in `assets/lp-premium.css`, one small observer in `assets/lp-premium.js`. B 190162272642 and staging 193151959352 by API upload.
- Evidence: `./init.sh --full` READY; on the B theme a footer swap like Impact's (replaceChildren) with the saving already shown adds no animation; after a state with no saving the new row gets `is-entering` and plays `lp-save-in`.

## 2026-12-16 · cart-saving · "You’re saving" total above the subtotal (D-166)
- Done (master, uk, us, eu, staging, uk-home-b): new `snippets/lp-line-was.liquid` (one source for a line's struck total), `snippets/lp-cart-line.liquid` uses it, `sections/cart-drawer.liquid` sums it minus `cart.total_price`, `assets/lp-premium.css`, `locales/en.default.json` (`lp.cart.savings` = "You’re saving"). Staging 193151959352 and B 190162272642 by API upload.
- Evidence: `./init.sh --full` READY (theme check 13 = baseline); Shopify `validate_theme` passes; B theme at 390 and 1440: Hydration 3 Count + LAMININE subscription x3 + one-time 30 Count gives −£64.50 (= struck sum − subtotal £279.50); after +1 Hydration −£91.50 on £396.50 (cart restored); no horizontal scroll, no page errors.

## 2026-12-16 · cart-line-price · Struck price on cart lines, Share in the drawer header (D-165)
- Done (master, uk, us, eu, staging, uk-home-b): `snippets/lp-cart-line.liquid` (struck reference price), `sections/cart-drawer.liquid` (Share beside the close button), `assets/lp-premium.css`, `locales/en.default.json` (`lp.cart.share_short`). Staging 193151959352 and B 190162272642 by API upload.
- Evidence: `./init.sh --full` READY (theme check 13 = baseline); Shopify `validate_theme` passes; B theme at 1512 (Chrome) and 390 (Playwright, real tap): Hydration 3 Count £144.00 struck / £117.00, LAMININE subscription x3 £150.00 / £112.50, one-time 30 Count £50.00 with no struck price (as the button); header on one row, no focus ring after a tap, no horizontal scroll, no page errors.

## 2026-12-16 · cart-free-line · Free delivery line above Checkout, no keyboard on drawer open (D-164)
- Done (master, uk, us, eu, staging, uk-home-b): `sections/cart-drawer.liquid` (delivery row moved to `.lp-cfree` above Checkout, `initial-focus=".drawer__close-icon"`), `assets/lp-premium.css`, `locales/en.default.json` (`lp.cart.free_order_html` replaces `delivery`/`free`). Staging 193151959352 and B 190162272642 by API upload. News has no cart drawer.
- Evidence: `./init.sh --full` READY (theme check 13 = baseline); Shopify `validate_theme` passes; preview on the B theme checked in Chrome (line shows at £150, old row gone, focus lands on the close button, no horizontal scroll).

## 2026-12-16 · copy-wellness-stand · Letisha's CELLNERGY WELLNESS STAND copy (UK only)
- Done: template `product.cellnergy-wellness-stand.json` on `master`, `uk`, `uk-home-b` (+ B theme upload): eyebrow "Hands-Free Comfort", heading "Hands-Free. Exactly Where You Want It.", new Adjustable Height, Multi-Angle and Hands-Free Sessions text. UK admin (Letisha's request): `custom.product_short_summary` and `custom.header_1` take the new tagline; `custom.value_1` (was empty) holds "Hands-free sessions, Relaxation, Home use, Travel" so the Ideal-for row changes on the UK only without touching the shared snippet default. Backup `~/Documents/Lifepharm-backups/2026-12-16-uk-wellness-stand/`.
- Evidence: live UK theme file read back (NEW); uk.lifepharm.com/products/cellnergy-wellness-stand shows the new copy and none of the old; no horizontal scroll at 390/1440, no JS errors. "Home use" has no matching icon and shows the regenerate icon.
- Not changed: US, EU and staging (owner: UK only); they keep the old stand copy.

## 2026-12-16 · copy-us-spelling · US spelling on the US and EU stores (D-163)
- Done: Letisha asked for US spelling on the US and EU sites. `us`, `eu`, `staging`: `locales/en.default.json` (referral question "recognized" x2, NSF "organization", "Canceled on") and the visible template copy (aging, anti-aging, fertilized, normalized, fiber, colors, unauthorized, harmonizing, alkalization, practicing, enroll; EU test pages: fulfillment, installment). Admin: 14 product image alt texts per store ("labeled", "alkalization"), backup in `~/Documents/Lifepharm-backups/2026-12-16-us-spelling/`. CLAUDE.md copy rule now says spelling follows the store.
- Evidence: commits us 952634a, eu da1a878, staging 74d0bd7; live US and EU theme files read back through the Admin API with no British forms left; shop.lifepharm.com and europe.lifepharm.com LAMININE and Science pages show none in the served HTML. Staging theme API upload: 11 of 13 files; `page.friend` and `page.referral-rewards` are refused there because they use an AI block (`ai_gen_block_300753b`) the staging theme does not have (existing gap, not from this change).
- Not changed: customer review quotes ("sceptical", "mum"), URL handles, code and comments; the Pandectes cookie banner says "personalisation" and is edited in the Pandectes app.
- Next: Letisha to confirm whether the EU store should really use US spelling (she asked for it) and the KPI baseline period.

## 2026-12-16 · compliance-001 · Letisha's revised CELLNERGY WELLNESS headline
- Done: UK tagline (`custom.product_short_summary`) is now "Soothing warm and red-light handheld device", Letisha's wording; the SEO description starts with it. "to suit you" removed from the third benefit, in `custom.text_benefits` and the benefits card in `templates/product.one-time-purchase.json` (master, uk, uk-home-b; B theme by API upload). UK only, as D-159. Backup: `~/Documents/Lifepharm-backups/2026-12-15-uk-cellnergy-wellness/product-before-2026-12-16-headline.json`.
- Evidence: live UK and the B draft serve the new headline (3 times) and "Three speed and heat settings" with no "to suit you" and no old headline.
- Next: still waiting on Letisha for the UK plug, the terahertz spec and the manual PDF.

## 2026-12-16 · pdp-reviews-002 · Pairs Well With follows the cart, answers on request, one pagination (D-160 to D-162)
- Done (master, us, eu, uk, staging, uk-home-b): `assets/lp-premium.js`, `assets/lp-premium.css`, `assets/lp-mark.webp`. News has no product page or Stamped, so nothing to port. US and EU are live themes now; docs corrected.
- Evidence: answers check PASS on live UK and EU at 390/1440; pairs check PASS on live EU at 390 and on the live UK page with the local files (4 of 4). Pagination: 30 of 30 on a saved copy of the real widget (360 to 1440, first, middle and far pages, with the US custom CSS). `./init.sh --full` READY, theme check 13 (baseline). The US serves the same files as the UK (compared byte for byte).
- Next: the stores answer 429 or a bot check after many automated loads, so the staging run and the full live pairs run are still to repeat. Some published LifePharm answers in Stamped need a content review by the client (safety wording, a customer's details, old prices).
- Blockers: none.

## 2026-12-15 · compliance-001 · UK CELLNERGY WELLNESS after the MHRA review (D-159)
- Done: UK product data (110V removed, copy rewritten in Letisha's words, studies and concern filter deleted, five claim images off the product, LAMININE alt); UK templates (product and FAQ page); every store: Clinicians' Choice off WELLNESS on the UK, single-voltage products skip the voltage tick, four new Ideal-for icons, `pdp_compare.py` respects a disabled comparison.
- Evidence: master b971afb (live UK), uk 998bcd4, uk-home-b 6e787c5 (plus API upload), us 6428063, eu 1de554d, staging 3e8cdf7 (plus API upload). `validate_theme` valid (CDN warnings only, existing); `./init.sh --full` READY, theme check 13 (baseline). Playwright 390/1440 on the B draft and then live UK: none of the flagged phrases on the page or FAQ page, no comparison, no badge, no voltage tick, review and Q&A items hidden (Questions tab checked), disclaimer shown, hscroll false, no page errors; meta description new.
- Next (for Letisha): terahertz spec from the manufacturer; whether the UK unit ships with a UK plug; the manual PDF link (404); the customer video under the buy box (not reviewed); FOOTCHARGE and the other CELLNERGY pages may need the same review; Europe has the same claims.
- Blockers: none.

## 2026-12-15 · header-001 · Hide-and-return header (D-158)
- Done (master, us, eu, uk, staging, uk-home-b, news): `initHeadroom` in `assets/lp-premium.js`, CSS in `assets/lp-premium.css`, `sections/header.liquid` (setting drives `data-lp-headroom`), `hide_on_scroll: true` in each header group; PDP columns (`main-product.liquid`), `lp-pdp-faq`, `lp-sci-chapters`, `lp-sci-studies` follow the header. News: `lpn-header.liquid` and `lpn-article.liquid`. Staging 193151959352 and B 190162272642 by API upload (8 files OK).
- Evidence: master 8db29d3 (live UK), us 72f9761, eu e81eea6, uk 3e91843, staging 6942448, uk-home-b d14d374, news c06e565. `validate_theme` valid; `./init.sh --full` READY, theme check 13 (baseline). Playwright 390 and 1440 on live UK (home, LAMININE), US draft, EU draft, staging, B draft (plus science page) and live News: hides after 800px down, holds on 4px up, returns on 10px up, stays on 10px down, hides again on 40px, shown at the top; Shift+Tab into the header shows it; PDP FAQ intro sticky top 138px to 32px when hidden; no horizontal scroll, no page errors.
- Next: whether the FDA line should stay under the comparison table where the benefits section also shows it.

## 2026-12-14 · pdp-compare-001 · Per-product comparison tables on every PDP (D-156)
- Done (every branch: master, us, eu, uk, staging, plus `uk-home-b`): `sections/lp-pdp-compare.liquid` (setup block, product picker, typical-brands tick, footnotes, certifications-fallback switch); 7 product templates merged per branch by `tools/store-audit/pdp_compare.py`. Staging theme 193151959352 and B theme 190162272642 by API upload (8 files OK).
- Evidence: master 971205d (live UK), us 21b6f8b, eu d79e83d, uk 3ea3db6, staging be1fa16, uk-home-b 6ea596c. `validate_theme` valid; `./init.sh --full` READY, theme check 13 (baseline). Playwright, live UK 390 and 1440: all 10 products show their own heading, column name, rows (7 to 10), footnotes; OMNIA and LAMIDERM APEX one grey tick each; CELLNERGY POWER CREAM no table; no horizontal scroll, no page errors. US draft (7 products), EU draft (IMMUNE+++, FOOTCHARGE) and staging (OMEGA+++, Extrim Shape) at 390 the same.
- Device guarantee row confirmed by the developer (D-157). Next: whether the FDA line should stay under the table where the benefits section also shows it.

## 2026-12-13 · home-b · Medium-length mechanism on homepage B (D-155)
- Vertical icon flow with one sentence per step. Uploaded to theme 190162272642, branch `uk-home-b`. Validate passed, `./init.sh --full` READY; 390 and 1440: no horizontal scroll, no JS errors.

## 2026-12-13 · home-b · Glanceable mechanism section on homepage B (D-154)
- `lp-home-mechanism` now renders step blocks as a three-step flow and a proof panel; `snippets/lp-line-icon.liquid` holds the line icons for it and `lp-home-benefits`. Uploaded to theme 190162272642, branch `uk-home-b`. Validate passed, `./init.sh --full` READY; 390 and 1440: 37 words of copy, no horizontal scroll, no JS errors, disclaimer on one line at 1440.

## 2026-12-13 · home-b · Customer videos revamp on homepage B (D-153)
- New `lp-home-voices` section with the Tolstoy app block; old rich-text and Apps sections removed from B's template only. Uploaded to theme 190162272642, branch `uk-home-b`. Validate passed, `./init.sh --full` READY. 390 and 1440: no horizontal scroll, no JS errors; tapping a video opens the Tolstoy player; Read All Reviews reaches `#stamped-main-widget`.
- Note for checks: Tolstoy renders nothing under the default headless user agent; use a normal Chrome or Safari UA in Playwright.

## 2026-12-13 · home-b · Benefits under the hero on homepage B (D-152)
- Order: hero, benefits, As Featured In, rest unchanged. Uploaded to theme 190162272642, branch `uk-home-b`; `./init.sh --full` READY; 390 and 1440: trust chips still in the first viewport, no horizontal scroll, no JS errors.

## 2026-12-13 · home-b · Clearer benefit icons on homepage B (D-151)
- Amber discs with dark Lucide icons per stage. Validate passed, `./init.sh --full` READY, uploaded to theme 190162272642, branch `uk-home-b`; 390 and 1440: no horizontal scroll, no JS errors.

## 2026-12-13 · home-b · Simpler benefits section on homepage B (D-150)
- Heading and four compact cards; 2×2 on mobile. Uploaded to theme 190162272642, branch `uk-home-b`. Validate passed, `./init.sh --full` READY; 1440 four cards 212px in one row; 390 two by two, 170px; no horizontal scroll, no JS errors.

## 2026-12-13 · home-b · Benefits over time on homepage B (D-149)
- New section `lp-home-benefits` (eyebrow, heading, lead, disclaimer; up to four stage blocks with a brand icon, when and benefit), placed after the mechanism on B only.
- Validate passed, `./init.sh --full` READY, uploaded to theme 190162272642, branch `uk-home-b`. 1440: three cards 277px wide, equal height; 390: cards scroll with the next cut; no horizontal page scroll, no JS errors.

## 2026-12-13 · home-b · Benefit lines and Shop Now on homepage B (D-148)
- Per-product benefit lines chosen from Google Trends UK and Google AI Overview, limited to claims each product page already makes; cards link to the product page with Shop Now; no price on the card.
- Rows stay level on every tab: square image box for portrait photos, invisible pill space for products without reviews (overrides the theme's `[hidden]` rule on this layout only).
- Uploaded to theme 190162272642, branch `uk-home-b`. Validate passed, `./init.sh --full` READY; 390 and 1440, three tabs: no horizontal scroll, no JS errors, media, pills and buttons at equal heights per row.

## 2026-12-13 · home-b · Floating product layout on homepage B (D-147)
- `lp-product-tabs` gained `style` (cards | float) and `plan_label`; the tab card shows the Subscribe & Save price when `plan_label` is set. Only B uses them; A unchanged.
- Uploaded to the B theme 190162272642; branch `uk-home-b`. Shopify validate passed, `./init.sh --full` READY. Preview 390 and 1440, all three tabs: no horizontal scroll, no JS errors, buttons aligned per row.

## 2026-12-12 · home-b · UK homepage B ready for the A/B test (D-146)
- Branch `uk-home-b` (2 commits); the live UK theme was duplicated by Admin API into the unpublished theme 190162272642 and the B files were uploaded there. Live (`master`) untouched.
- New sections `lp-home-mechanism` and `lp-home-routine`; `lp-home-hero` gained `[rating]`, `rating_below` and `price_suffix` (defaults keep A). Shopify validate passed; `./init.sh --full` READY.
- Preview checks, 390 and 1440: section order as planned, one CTA, "4.8 out of 5 · 980+ verified reviews", "£37.50 with Subscribe & Save", chips in the first view, no horizontal scroll, no JS errors. Add Both to Cart: LAMININE + OMEGA+++ 30 Count on 4 weeks, £75.00, drawer opens.
- Next: the developer sets up the A/B test app with A = live theme 189821452674 and B = 190162272642. If B wins, merge `uk-home-b` into `master` and port to the other stores.

## 2026-12-12 · launch · Redesign live on the UK and News (D-145)
- Rori approved; Letisha asked for the UK and News first. Read-only pre-flight (templates, app embeds and blocks, draft equals branch) passed; the owner published both themes in the admin.
- Live checks passed on both stores (see golive-001). UK live is connected to `master` and News to `news`: pushes now go live (TD-049, CLAUDE.md section 1 updated).
- Next: US and Europe when Letisha asks; a UK draft theme before the next UK change.

## 2026-12-12 · referral · Rori's review: IBO-link referrer is final (D-144)
- Drawer "Referred by" has no Change and /cart has no "Reset referral" when the referrer came from the IBO's link; other referrers keep both.
- Verified on the UK draft in a real Chrome (both states); every branch pushed, staging uploaded. US and EU carry the same files, not re-clicked.
- Developer asked to tell Letisha the review passed and ask whether to go live: message drafted, not sent; live deploy waits for her answer.

## 2026-12-12 · referral · UK lost Referral fixed in the theme, EU default no longer named (D-143)
- Developer asked why wait for Jake: the theme now repeats lpshopify's own cookie-to-cart write once the cart has items and before Checkout (only when `Referral` is empty, Sync Engine off). TD-048 closed.
- EU: the banner's "Company Account" counts as no referral when the app saved `CorpOrphan`, so the drawer row and `Referrer Name` stay empty.
- QA expectation corrected: a UK visit without `?ref=` has no `refId` cookie and no `Referral` (lpshopify, live too), not `retaildirect`.
- Verified in a real Chrome (UK A, UK B, EU B); every branch pushed, staging uploaded.
- Open for Teqnavi/Jake (no TD row yet, questions only): Sync Engine on the UK; does the connector read the old box's `refId` attribute.

## 2026-12-12 · referral · Claude in Chrome QA: UK first-visit race found (TD-048, L-098)
- Developer's Claude in Chrome QA (fresh state, real clicks) on the three drafts: US and EU A/B/C pass; UK B and C pass on behaviour, UK A fails (no `Referral` on the cart, no drawer row, dialog asks) and UK B has no `retaildirect`.
- Cause, reproduced twice in a real Chrome: on the first page view lpshopify's `setEnroller()` and Weglot write cart attributes at the same moment while no cart exists; one of the two is lost. Same on the live UK. Not caused by D-142, which only made it visible.
- Decision: fix at the source (developer, 2026-12-12). Theme unchanged. Message for Jake drafted, not sent.
- Lessons: L-098. Debt: TD-048.
- Blockers: Jake (lpshopify) or Teqnavi (Sync Engine on the UK)

## 2026-12-12 · referral · IBO link skips the checkout question; live flow compared (D-142)
- Done (every branch, files identical; staging by API upload): `assets/lp-premium.js` `initReferralCheckout` remembers the last `?ref=` and, when it equals the cart's real `Referral` and the app's saved referrer agrees, continues to checkout without the dialog; the cart's referrer wins over an older banner name; UK name from the app's `by-webalias` lookup.
- Live flow checked on all three stores and written to `docs/knowledge/integrations.md` (old /cart box, drawer bypass, US/EU box search leaving `Referral` unchanged, UK banner ignoring `?ref=`).
- Evidence: master cfbb19c; us 67adfe6, eu d132b49, uk fba22c7, staging cbbec00 + upload OK. Drafts, guest headless, 1440: with `?ref=jeans` no dialog and checkout reached from /cart and the drawer on UK, US, EU, drawer row "Referred by Jean Standard" on all three (UK included); without a referral the dialog asks and "No, Continue" reaches checkout; UK with an older saved referrer the dialog names Jean Standard (the cart's) and Continue reaches checkout. US at 390: same. No page errors from the theme (a `sequence` error comes from the checkout page).
- Next: owner decision on the old /cart box search on US/EU (still leaves `Referral` unchanged); Jake to confirm whether the connector reads `refId`.
- Lessons: none new. Decisions: D-142.
- Blockers: none

## 2026-12-11 · ugc-001 · Customer videos (Tolstoy) load again, brand finish (D-141)
- Done (every branch, files identical; staging by API upload): `assets/lp-premium.css` stories block keeps its place with a placeholder, heading hidden only when no stories block follows, Tolstoy tiles restyled; `assets/lp-premium.js` `watchUgc` reveals on the first tile, hides after 15s, comes back on a late render.
- Cause: our 2026-11-10 rule hid the block until Tolstoy rendered, and Tolstoy now waits for its element to be on screen, so no draft showed the videos (live has no such rule).
- Evidence: master 7209ff3, e2bb7e6 + late-render fix; us 979c8fc, eu 6b9fc58, uk dfcef5c, staging 8984723 + upload OK. Real Chrome: UK draft 7 tiles, EU draft 8 tiles (first tile 0.25s after on screen), US draft renders; Playwright with webdriver hidden: UK 390 and 1440, US LAMININE and OMEGA at 390, no horizontal scroll, play button opaque, no page errors.
- Next: in Tolstoy's dashboard (owner or Letisha access): portrait 9:16 tiles, public tile names if captions are wanted, then remove the hidden-name rule. TD-009 (Tolstoy Keep/Remove) answered: keep.
- Lessons: L-097. Decisions: D-141.
- Blockers: none

## 2026-12-11 · voltage-001 · Own voltage confirmation replaces Easify (D-140)
- Done (every branch: master, us, eu, uk, staging; staging theme by API upload): `snippets/lp-voltage-confirm.liquid` (new) in `snippets/buy-buttons.liquid`; `initVoltageConfirm` in `assets/lp-premium.js`; styles in `assets/lp-premium.css`; `lp.voltage.*` strings in `locales/en.default.json`; `snippets/lp-product-tab-card.liquid` links a voltage product to its page. US and staging: Easify block in `templates/product.one-time-purchase.json` and its app embed in `config/settings_data.json` disabled. `tools/store-audit/theme_upload.py` ignores app embeds of apps a store lacks when it compares `settings_data.json`. Staging also got the pending D-139 files (`templates/cart.json`, `snippets/lp-referral-nudge.liquid`).
- Evidence: master 9fbfa6d, 3 follow-ups; us 48d0408, eu 679d5ab, uk 0115999, staging eae8a4d; staging upload read back OK. `validate_theme` valid; `./init.sh --full` READY, theme check 13 (baseline). Guest headless Chromium: UK draft 1440 and 390 (opens on 110V, says the UK usually needs 220V, Add to Cart without the tick adds nothing and shows the message with focus on the tick, Switch selects 220V and focuses the tick, ticked adds `Voltage Confirmed: 220V - Rest of the World`); sticky bar at 390 held, card scrolled into view; LAMININE unaffected; home card "Choose Voltage"; US draft (United States, 110V match) and EU draft (Netherlands, 220V match) same flow; Easify gone from the US draft (0 requests); US referral dialog still asks and reaches checkout, with `?ref=jeans` names Jean Standard. No horizontal scroll, no page errors. Staging: the card renders in the HTML; in my market the product shows Sold out there, so no card (by design).
- Lessons: L-096. Decisions: D-140.
- Next: owner uninstalls Easify once the US redesign is live (TD-047); variant order on the UK and Europe stays TD-027.
- Blockers: none

## 2026-12-11 · referral · Rori's QA: dialog on the US, UK name, old /cart search (D-139)
- Done (every branch: master, us, eu, uk, staging; files identical): `assets/lp-premium.js` dialog catches the Checkout click in the capture phase (Easify Product Options skipped it on the US) and continues by clicking the same button; reads the cart's `Referral` when the banner shows no name (UK); store defaults count as no referral (Europe's "Company Account"); ticked "not referred" answers it and "No, Continue" ticks it. `snippets/lp-referral-nudge.liquid` carries the cart's referrer for the first paint. `templates/cart.json` old box hides its search with a referrer and fills "Your enroller is".
- Evidence: master 39d8f1d, c2a50a0, bbbe997, f8b5e35 (same on us/eu/uk/staging, file hashes equal). `validate_theme` valid; `./init.sh --full` READY, theme check 13 (baseline). Guest headless Chromium on the three drafts, 1440px: without a referral the dialog asks and "No, Continue" reaches checkout; with `?ref=jeans` it shows "Your Order Is Referred By Jean Standard" and Continue reaches checkout (US through Easify); old search and "not referred" hidden with a referrer; no page errors. 390px on the US: same results.
- Rori's three notes: (1) real, but `lp-refq` was on the page: Easify handled the click; (2) real: Teqnavi's UK banner cannot name `jeans` and the UK theme lacks the Sync Engine embed; (3) real, fixed.
- Lessons: L-095. Decisions: D-139.
- Next: upload `templates/cart.json`, `assets/lp-premium.js`, `snippets/lp-referral-nudge.liquid` to the staging theme (no `.env` here); ask Teqnavi whether the UK should get the Sync Engine and Enrollment Handler embeds; Jake on `refId`.
- Blockers: none

## 2026-12-11 · referral · Old /cart box keeps a saved Teqnavi referrer (D-138)
- Done: `custom_liquid_E3qpCr` in `templates/cart.json` on master, us, eu, uk and staging (identical block, one script `fix_cart_ref.py` applied to each): with a saved referrer (cart attribute `Referral`, or the Teqnavi banner, re-read from `/cart.js` after load) "I was not referred by anyone" is hidden, ticking it never writes `refId=retaildirect`, and the box's checkout guard lets the shopper through. `Referral=retaildirect` counts as none. Existing `refId` values are not cleared.
- Evidence: master f2f0eb0, us 810ea40, eu 94666ba, uk 228f470, staging c8371ac (same block hash on all five). `./init.sh --full` READY, 0 fail, 3 warn, theme check 13 (baseline 13); `validate_theme` on `templates/cart.json` passes (the block's old blocking Handlebars `<script>` is flagged, unchanged). UK draft as a guest (curl, cookie jar): no referrer and `retaildirect` render the box; `Referral=TestIBO` renders it hidden. Script run in a draft /cart tab with `fetch` stubbed: banner referrer (Mike Braden) → hidden, tick undone, 0 writes, checkout allowed; none → shown, blocked until ticked, writes `retaildirect`; `Referral` saved after render → hidden, 0 writes; `retaildirect` → shown.
- Decisions: D-138 (Rori approved; Exigo credits the new customer's enroller, which follows `Referral`). TD-045 updated.
- Next: see the D-139 entry above.
- Blockers: none

## 2026-12-11 · referral · Letisha: "not referred" keeps the IBO link (D-137)
- Done: decision recorded (D-137), TD-045 updated. No theme change: Teqnavi already keeps the referrer and our dialog does not ask when one is set.
- Evidence: Letisha's answer relayed by Rori in Teams; the old /cart box's script read in `templates/cart.json` (ticking writes `refId=retaildirect`, never touches `Referral`).
- Next: owner decides whether the old /cart box hides "I was not referred by anyone" (or skips the `refId` write) while Teqnavi holds a referrer; confirm which attribute Exigo credits.

## 2026-12-10 · collection-card-spacing · Product card text inside the frame (D-136)
- Done: card info padding restored on Impact's blends cards, phone grid 12/16px, titles balanced and capped at three lines, smaller Stamped stars on one line. All branches, staging uploaded.
- Evidence: /collections/all on all four stores at 390/1440; screenshots checked.
- Next: none.

## 2026-12-10 · pdp-certifications-all · One colour for every mark, official shapes 1:1 (D-135)
- Done: all certification marks recoloured to --lp-amber with shapes unchanged; NSF from the official artwork; CE and FCC as official marks without rings. All branches, staging uploaded (the old lp-cert-ce.png is still in the staging theme, unused).
- Evidence: UK 4 products at 390/1440, no broken images.
- Next: certifier files for HACCP, Non-GMO, ISO, Vegan, Cruelty-Free if LifePharm holds them.

## 2026-12-10 · pdp-certifications-all · Official logos, certifications only (D-134)
- Done: certification marks now use the brand's logo files (13 PNGs in assets); HACCP, Non-GMO, ISO, Vegan, Cruelty-Free and FCC drawn in the same ring; Gluten-Free, Made in USA, Clinically Studied, the free-from claims, 9S, Innovations in Medicine and American Society on Aging left out. All branches, staging uploaded.
- Evidence: UK 8 products, US 6, EU 5, staging 4 at 390/1440; no broken images, no JS errors.
- Next: certifier files for HACCP, Non-GMO, ISO, Vegan, Cruelty-Free if Letisha has them.

## 2026-12-10 · pdp-certifications-all · Certifications on every product (D-133); one section rhythm (D-132)
- Done: `lp-pdp-certs` now reads each product's own list (`custom.value_5`, POWER CREAM `value_4`) and draws 27 certifications from one icon set with explanations; added after the buy box on every product template, all branches, staging uploaded. PDP section rhythm 64px mobile to 96px desktop on every product template.
- Evidence: UK 11 products, US 6, EU 5, staging 4 checked at 390/1440; `./init.sh --full` 0 fail; no horizontal scroll.
- Decisions: D-132, D-133. Tech debt: TD-046 (Stamped error on UK draft LAMIDERM).
- Next: explanations for 9S Methodology, Innovations in Medicine and American Society on Aging if Letisha supplies them; official seal artwork (NSF, Clean Label, Non-GMO, Halal, Friend of the Sea, UL) if the certifiers' files are supplied.

## 2026-12-10 · pdp-certification-marks · FOOTCHARGE certification marks (D-131)
- Done: new section `lp-pdp-certs` on FOOTCHARGE: Patent Pending, CE, UL, ISO 9001, ISO 14001, PSE, RoHS, FCC as drawn SVG marks with an explanation popover each; replaces the single Patent Pending seal there. All branches, staging uploaded.
- Evidence: UK draft 390/1440 screenshots; US, EU, staging render 8 marks, popover works, no errors.
- Next: offer the same set for WELLNESS (CE, UL, ISO 9001, ISO 14001) if Letisha wants it.

## 2026-12-10 · pdp-cellnergy-content · FOOTCHARGE benefits and CELLNERGY studies back on the drafts (D-130)
- Done: FOOTCHARGE Benefits dropdown lists the six modes; Scientific Studies dropdown on FOOTCHARGE, WELLNESS, Power Cream; WELLNESS specs complete. All branches, staging uploaded.
- Evidence: audit of all metafield dropdowns and a live-vs-draft content check; UK draft 390/1440 verified; US, EU, staging render the fix.
- Found: broken characters (U+FFFD) only in the live themes (US 19 templates, EU 1 page), none in drafts or metafields; a Stamped review on WELLNESS has broken emoji in Stamped's data. Live fix waits for the owner's approval.
- Lessons: L-094 (richtext settings refuse <small>; GitHub sync drops the file silently).

## 2026-12-10 · pdp-awards · LAMIDERM APEX patented; CELLNERGY patent pending (D-129)
- Done: `patented` seal type (number in the centre), single-seal row layout in `sections/lp-pdp-awards.liquid`; LAMIDERM APEX seal switched to Patented No. 10,786,442; Patent Pending section after the buy box on `product.cellnergy-footcharge` and `product.one-time-purchase` (CELLNERGY WELLNESS only). All branches, staging uploaded.
- Evidence: ./init.sh --full 0 fail (theme check 13 = baseline); validate_theme OK; UK draft 390/1440 screenshots, no horizontal scroll, no JS errors.
- Decisions: D-129.
- Next: Letisha's look. Parked: Rori's QA item 4 (legacy custom-liquid referral block on /cart conflicts with the referral dialog), findings reported, decision pending.

## 2026-12-10 · pdp-plan-confirm · Subscribe & Save confirmation at Add to Cart (D-128)
- Done: `snippets/lp-plan-confirm.liquid` (dialog, two option cards with live prices, "Don't ask me again"), `initPlanConfirm` in `assets/lp-premium.js`, rendered from `sections/main-product.liquid`, strings under `lp.plan_confirm`. On master, us, eu, uk, staging (theme uploaded).
- Evidence: ./init.sh --full 0 fail (theme check 13 = baseline); validate_theme OK; Playwright 390/1440 on the UK draft and staging (both choices add the right plan, opt-out remembered, no horizontal scroll, no JS errors).
- Decisions: D-128.
- Evidence (cont.): US and EU drafts 390/1440 pass; staging: Escape closes without adding, choosing in the picker first skips the dialog.
- Next: Letisha's look.

## 2026-12-10 · pdp-awards · LAMIDERM APEX: seals section (D-127)
- Done: `sections/lp-pdp-awards.liquid` (monochrome seals on sand stages, colour option, Patent Pending as SVG), `assets/lp-seal-*.webp`, section after the buy box on `product.lamiderm-apex` on master, us, eu, uk, staging. New `tools/store-audit/theme_upload.py` (themeFilesUpsert with read-back; refuses live themes except staging).
- Evidence: ./init.sh --full 0 fail (theme check 13 = baseline); validate_theme OK; Playwright 390/1440 on all four previews, no horizontal scroll, no JS errors.
- Decisions: D-127.
- Next: Letisha's review. Open question for her: UK description says "patented", the seal says "Patent Pending".

## 2026-12-09 · news-data · News: product and article cards anywhere in a post (D-126)
- Done: the editor types `[product]` or `[article]` on its own line in Shopify's editor; the card appears there. Without a name the marker takes the next card from Featured Products or the new Featured Articles field; with a name (`[product omega]`, `[article <post link>]`) it places any card. Cards not placed show after the text. Card library filled with all 22 published US products (`news_blog_product_library.py`); short descriptions left for Letisha. Keep Reading skips posts already shown as cards.
- Evidence: news 40c293f, f427deb, 15a4f00; preview checks at 390 and 1440 with temporary test markers (reverted) and test field values (removed); see feature_list `news-data`.
- Decisions: D-126. Lessons: L-092 (`article.handle` includes the blog on this store).
- Next: show Letisha the pilot and the marker guide; card short descriptions are hers to write.

## 2026-12-09 · news-data · News: Bloggle-format template from post fields (D-125)
- Done: Letisha uses Bloggle for "the faqs, related posts, and videos". The `news` theme's article section now renders the post fields in the Bloggle order: shop buttons, YouTube video (loads on play), Summary of the Main Points, FAQ (+ FAQPage data), featured products, sources, author box; Keep Reading from `related_articles`. Fields revised: `summary` (rich text) replaced `key_takeaways`, new `buttons` and `video`, pin order = post order, storefront access PUBLIC_READ (L-091). `tools/store-audit/news_bloggle_to_fields.py` copies a Bloggle post's blocks into its fields word for word; pilot on health/shop-our-holiday-gift-guide. One product card (LAMININE) created.
- Evidence: news 7844470, 61a6801, QA round 2c55647, f6a458a, 8027cf1 (sharp video poster, single product as a wide card, aligned cards, phone rail, reading bar to the end); validator passes; preview checks at 390 and 1440 (see feature_list `news-data`); live page unchanged (live theme reads no article metafields).
- Decisions: D-125. Lessons: L-091.
- Next: show Letisha the pilot on the preview; move other posts only with her go-ahead; owner approval to publish the news theme.

## 2026-12-08 · news-data · News blog: metafield and metaobject definitions (D-124)
- Done: on the News store, metaobjects `blog_product`, `blog_faq`, `blog_author` and seven pinned article metafields (`custom.key_takeaways`, `featured_products`, `faq`, `sources`, `related_articles`, `author`, `reviewed_by`), by `tools/store-audit/news_blog_definitions.py --apply`. Definitions only: the live blog shows nothing new. Best-practice map and scan of the 232 posts in `docs/exec-plans/active/news_blog_custom_data.md`.
- Evidence: no userErrors; round trip write, read and reject tests pass; test data deleted and re-read empty. Shopify dev MCP not connected: mutations checked against the live 2026-04 schema by introspection and Context7 docs.
- Decisions: D-124.
- Next: product cards and authors (step 2), then theme rendering on the unpublished `news` theme and a pilot post with Letisha.

## 2026-12-05 · white-bg · White site background; press strip and studies button

- Done (D-120): page, header and every full-width section ground white (`--lp-ivory` renamed `--lp-page` = white; sand bands, the before/after band and the Recharge portal background white). Footer and small surfaces stay sand. Developer: "it still looks beige".
- Done (D-121): "As Featured In" on a sand band; homepage science "View Published Studies" is a primary orange button. Done (D-122): press strip on phones is a centred 3 x 2 grid, one centred row from 700px.
- Evidence: master 21fd7be, c87abae, 67ba04d, 6107d25; us 06549f3..e559e97, eu 9da45a1..8e2879a, uk 0bad74c..8faf4bb, staging eae0c3a..4940d39 plus API uploads to 193151959352 (re-read equal); news e33f385 (white page only). `./init.sh --full` READY (theme check 13 = baseline). Playwright on UK, US, Europe drafts at 390 and 1440: body white, press sand, button orange, no horizontal scroll, no page errors. Shopify dev MCP validator not connected this session.
- Same day (D-123): "View All Products" under the homepage product tabs is an orange outline button that fills orange on hover (five solid orange buttons in one row had no clear first action). Letisha approved: "Yes that looks good thanks". master 68b4082; us 9f2c2f3, eu 2108f68, uk f49b712, staging 7497f89 plus API upload; checked on the three drafts at 390 and 1440 (rest and hover).
- Next: decide whether the footer stays sand.

---

## 2026-12-03 · geo-001, company-purpose · Every shopper on their own store; Company purpose in Letisha's words

- Done (D-118): plan `docs/exec-plans/active/workflow_region_routing.md` (track A one store = end state, track B built now). `tools/seo/store_map.py` writes `snippets/lp-store-map.liquid` from each store's markets and published handles; `snippets/lp-hreflang.liquid` (46 links per twin page, no x-default); `snippets/lp-region-prompt.liquid` + store suggestion in `assets/lp-premium.js` (Shopify GeoIP, never redirects, keeps ref and utm, phones wait for the first scroll); `snippets/lp-region-switcher.liquid` (footer Region row, sideways scroll on phones); theme setting "Suggest the shopper's own store"; `tools/qa/region_check.py`.
- Done (D-119): Company hero purpose in Letisha's new words, accents "Regenerate Their Health" and "Build Lasting Income".
- Evidence: master b386eb3 to 2e9803d; us 7b65eef, eu 854ff9d, uk 3ed87ff, staging e544581 plus API uploads to 193151959352 (checksums match). `./init.sh --full` READY (theme check 13 = baseline). Shopify `validate_theme` passes for every changed Liquid file. `region_check.py` PASS on the US, UK and Europe drafts at 1440 and 390. Screenshots of the card, footer row and Company hero checked at both widths. Work done in a clone outside iCloud (16 placeholders in the iCloud copy, L-059).
- Lessons: L-090 (Admin API lists past 250).
- Next: owner decides the publish (hreflang must go live on all three stores the same day); TD-044 (GA4 forwarding of the card event, B0 source split); track A discovery if the owner says go.
- Blockers: none in the theme.

---

## 2026-12-02 · pdp-reviews-link · Rating row is now a clear link to the reviews

- Done (D-116): `snippets/lp-rating-row.liquid` wraps faces, stars and count in one link; styles in `assets/lp-premium.css`, smooth scroll with a landing check in `assets/lp-premium.js`. From Letisha's message of 2026-12-01: a customer could not find the reviews and did not know the rating was clickable.
- Evidence: master 7d14b63, 31b4601; us 80fdd5c, eu 87ce9d9, uk c431312, staging a0dea7c plus API upload to 193151959352; news has no such files. `./init.sh --full` READY. UK draft: click lands with the heading at 122px (header 106 + 16), no hash, focus on the section; `pdp_rating_row_check.py` PASS at 1440 and 390 on UK and Europe, US 390 PASS, US 1440 only an app error (`reading 'sequence'`, not theme code).
- Same day (D-117): ratings shown as one decimal rounded down everywhere (badge said 4.9, widget 4.8, true average 4.85). master cd545a2; us 5e4e784, eu e524735, uk a7812f3, staging b88f2b9 plus API upload. UK draft: row 4.8 before and after the widget loads, widget 4.8, homepage LAMININE card 4.8.
- Next: Letisha to confirm the look.

## 2026-11-28 · chk-001 · Checkout trust block built (not deployed)

- Done (D-110): "Order with confidence" checkout UI extension in `~/Documents/lifepharm-checkout-referral/extensions/trust-block`, next to the referral block. Design record and rollout plan in that project's `docs/trust-block.md`.
- Evidence: strict TypeScript against `@shopify/ui-extensions` 2026.10.0, Shopify extension validator passed for `purchase.checkout.block.render` (API 2026-04 and 2026-07), production bundle builds (about 9 KB gzipped). Not seen in a real checkout yet.
- Next: a person links the app and deploys; preview on staging with a one-time and a subscription cart; set the support email per store; EU store first.
- Added the same day: linked and deployed with an app automation token the owner created (service account, app development on this app only). App version `developer-lifepharm-2` is released with both blocks ("Referred by", "Order with confidence"). Nothing shows in any checkout until a block is placed in the checkout editor.
- Added the same day (D-111): a short strip, "Rating and guarantee" (live Stamped rating, three real LAMININE reviewers, guarantee), app version `developer-lifepharm-3`. Reviewer photos uploaded to Files on all four stores. Open check: the rating needs checkout to read the `stamped` product metafields, which have no definition; confirm on staging.
- Added the same day (D-112): the developer saw no rating or photos in the US checkout editor. Cause: the editor's sample cart is Gut Defense System, which has 0 Stamped reviews on the US store (LAMININE: 4.85 from 980), so the line was rightly left out. Editor-only sample data added for the rating and the subscription line; released as `developer-lifepharm-4`. Still open: a real LAMININE checkout must confirm that checkout passes the `stamped` metafields (still no definition on the US store).
- Added the same day (D-113): orange stars, ringed photo stack and "Loved by 980 customers"; images uploaded to Files on the four stores (`files_upload.py` now sends PNGs as PNG); released as `developer-lifepharm-5`.
- Added the same day (D-114): the rating is now each store's total over all products (shop metafield written by `tools/store-audit/reviews_summary.py`), and the strip can sit below the header; released as `developer-lifepharm-7`. Re-run the summary daily (TD-043).
- Added the same day (D-115): reviewer photos removed (Letisha), "Trusted by {count} customers" from each store's buyers, editable; released as `developer-lifepharm-8`.
- Blockers: owner approval to place the block; staging first.

## 2026-11-26 · co-002 · Company page: new purpose and five core values

- Done (D-109): the hero title is the new purpose; one "How We Work" section with five numbered values replaces the credo and BIIG sections; `lp-about-credo.liquid` deleted. Letisha's request.
- Evidence: master 45831dc and 0b8cb91; us 40ffd2c, eu 1f081c9, uk 1b001a1, staging cc05817 plus theme upload. `./init.sh --full` READY. Checked on the UK, US and Europe drafts and on staging at 1440 and 390: five values, no credo or BIIG text, no sideways scroll. The only page error seen was Stamped's `e is not a function` on the US draft (L-033).
- Next: ask Letisha whether the homepage mission line ("make optimal well-being inclusive for all") should follow the new purpose.

## 2026-11-26 · qa-letisha · Staging clicked through as a shopper (390 and 1440)

- Journey: home, Shop Best Sellers, country switch to US, quick add, PDP sizes and plans, cart drawer (qty, Share), checkout referral dialog, enroller search, checkout page (not submitted), menu, Join Us, search, sign-in sheet.
- Fixed (D-106, L-088): page jump on size change; Share and referral dialogs swallowed the first tap and closed the drawer on touch; search count included hidden results. Re-verified by tapping on staging, and with a mouse at 1440. Pushed to master, us, eu, uk and staging.
- Seen, not changed: Stamped `getappkey` 404 on the staging store only; pre-ticked "Email me with news and offers" in Shopify's sign-in sheet (admin setting, matters for UK/EU); long country list without search; review count wraps under the stars on mobile cards; low-contrast orange text ("Added to your cart!", inactive search tab).

## 2026-11-26 · qa-letisha · Pre-launch list, UK products, Modern Web Guidance
- Done: D-091 (subscription strikes the reference price, quick add without buttons), D-092 (Letisha's list), D-093 (UK products), D-094 (modern web audit).
- Evidence: `pdp_price_consistency_check.py` PASS on US (LAMIDERM APEX, LAMININE) and UK (LAMIDERM APEX, Diffuser) drafts at 1440 and 390; quick add drawer checked on US and UK drafts at both widths; staging checked at both widths (home counts 980 everywhere, no negative counter, zero-price and packs out of listings, policies 200, unpublished pages 404, contact links clean, no JS errors, no sideways scroll); UK live Shop All lists 14 products; `./init.sh --full` 0 fail, theme check 13 = baseline; live themes unchanged (18 and 19 Nov).
- Not checked: Europe draft quick add at 1440 (429); Safari fallback for light dismiss (no WebKit here).
- Added the same day: D-095, checked as a guest on staging and the US draft at 1440 and 390 (five packs not found; LAMININE, starter kit and the two enrolment pages fine). A signed-in IBO was not tested (needs a real IBO login).
- Added the same day: D-096 (apps as on live; every app host seen on live home, LAMININE and cart pages is seen on the draft: US 16, Europe 14, UK 8; no JS errors, no sideways scroll at 1440 and 390), D-097, filter button script error fixed, Europe price check PASS, Europe quick add checked at 390 only (429 at 1440).
- Added the same day: D-098, live data clean-up, checked on the three storefronts (zero-price products and 18 or so pages 404, Join Us 200, enrol page 200, Contact and FAQs 200).
- Added the same day: D-102 Selleasy off on the drafts (checked US and Europe at 1440 and 390: no widget, no Selleasy request, product pages and cart fine). Publish is on hold at the developer's request.
- Next: publish when the developer says so; Letisha on IBO packs, Gut Defense UK price and SKU, TD-042.

## 2026-11-25 · perf-001 · Widgets after the first view; the late paint is not ours alone
- Done: D-090; TD-039 controls (Horizon 16 of 16, app embeds off 6 of 21, settings restored and compared equal); four experiment files deleted from the staging theme after the developer's yes.
- Evidence: in feature_list perf-001; `./init.sh --full` passes; live UK, US and EU themes unchanged.
- Decisions: D-090. Lessons: L-080. Debt: TD-039 rewritten.
- Next: app decisions (TD-036, TD-041) are what is left for the product page score.

## 2026-11-25 · perf-001 · PageSpeed API key: how often the late first paint happens, and where
- Done: `psi_run.py --api --brief` (reads `GOOGLE_CONSOLE_API` or `PSI_API_KEY` from `.env`; unique address per run, because the API returns cached results). Controls and four elimination tests on staging: results in TD-039.
- Correction: the product page is also slow without the stall. Its four prompt API runs scored 76 to 86 (median 83.5, LCP 4.1 to 4.8 s); the earlier note that the 60 was only the stall, and the local 87 and 89, were too kind. "Mobile only" rests on five desktop runs.
- Note: the `content-visibility` experiment was briefly in the published staging stylesheet; it was taken out and read back identical to master.
- Next: product page weight; app embeds and a stock Impact copy as the next TD-039 tests; delete the experiment files on staging after a yes.

## 2026-11-25 · perf-001 · Product page 60 on PageSpeed mobile: the same lab stall, plus real image fixes
- Done: read both reports the developer saved (product page 60, homepage 91). The 60 is TD-039 again: first paint 2.12 s after the last render-blocking file, constant to 2 ms across three slow runs, mobile only (desktop 0 of 5). Product page: first gallery image preloaded from `<head>`, packshot and timeline `sizes` corrected (D-089). `hero_requests.py` takes a selector and a drawn share.
- Evidence: `./init.sh --full` passes; `hero_requests.py` on the staging product page passes on eight set-ups; local Lighthouse mobile on the product page 87 and 89 with a reused profile.
- Decisions: D-088 (Letisha: past referral orders are not re-credited), D-089. Debt: TD-039 rewritten with the new facts.
- Next: PageSpeed API key, then compare staging with the live US store and with theme copies (TD-039).
- Blockers: as before.

## 2026-11-25 · perf-001 · The developer's third PageSpeed run fell back to 69: same late first paint as the first report
- Done: read the report (FCP 2.5 s, LCP 6.8 s, TBT 0; observed first paint 2.4 s). It is the pattern of the first report, so not caused by D-085/D-086. Tried to reproduce it on software rendering, a slowed and saturated machine, and a GitHub runner (`.github/workflows/lighthouse-lab.yml`, new): never seen. `psi_run.py --api` added for a PageSpeed API key.
- Evidence: three PageSpeed reports saved in `tools/perf/reports/`; runner medians on staging: new headless 89.5 (eight runs), old headless shell 80.5 (ten runs). The laptop median of 98 is not what a datacentre machine gives; the honest range for the page as it is now is high 80s to about 90 when the lab paints on time.
- Also: Teqnavi's connector fix is live (their message via Letisha); `docs/knowledge/integrations.md` updated. D-055 can be relaxed after a test order confirms it.
- Next: a PageSpeed API key in `.env` (TD-039), then the elimination runs. Test order for the Teqnavi fix.
- Blockers: no way to run PageSpeed from here without the key.

## 2026-11-25 · perf-001 · Why PageSpeed mobile said 68, and the first-view fixes
- Done: (1) read the developer's PageSpeed report from its raw data: mobile 68 is LCP 7.4 s (1 of 25 points), FCP 2.5 s, SI 5.6 s; TBT and CLS are full marks. (2) Layout: viewport first in `<head>`, no preload for the unused settings fonts, `custom.css` inline, Design Packs styles only where used. (3) Homepage hero: phone photo announced in the Link header with device-based sizes, three-step `<picture>`. (4) Country options wait in a template. (5) `tools/perf/`: `lh_run.py`, `psi_run.py`, `hero_requests.py`. Plan picker label "One-Time Purchase" in title case on all stores (0e7ae18).
- Evidence: `./init.sh --full` passes (theme check 13 = baseline); staging homepage Lighthouse 13.6 mobile, medians of five: LCP 3415 to 3032 ms, score 91 and 90 (no real change); `hero_requests.py` passes on staging and on the US draft (one file per device on eight set-ups); the UK, US and EU drafts hold the four new files (read back through the API); the Design Packs condition is not exercised, since no published page or active product uses those sections; DOM 2323 to 1600; country switch works at 390 and 1440, no JS errors, no horizontal scroll.
- Second pass, after the developer's new PageSpeed run (mobile 90): hero preload moved from the Link header to two `<link>` tags in `<head>` with `fetchpriority` and `media` (D-085); the referral app's section moved to the footer group because its stylesheet held the hero paint (D-086); homepage meta description fallback for SEO 100 (D-087).
- Evidence, second pass: staging homepage Lighthouse medians of five: score 90 to 98, LCP 3032 to 1963 ms, hero in the first paint; Lighthouse SEO 100; `hero_requests.py` passes; referral dialog opens from the phone menu and at 1440; drafts read back through the API.
- Decisions: D-083 to D-087. Lessons: L-077 to L-079. Debt: TD-039 to TD-041, TD-037 updated.
- Next: the developer runs PageSpeed once more on staging to confirm the second pass there (it refuses this network); read it with `psi_run.py --report`. Then product pages and the three drafts on screen (TD-037).
- Blockers: PageSpeed quota on this network; the late first paint in the first report is unexplained (TD-039).

## 2026-11-24 · seo-001, perf-001 · SEO check and fixes, lighter images, first Lighthouse batch
- Done: (1) `tools/seo/seo_check.py`, an end-to-end SEO check for a draft or live theme (categories and weights from the claude-seo skill); theme fixes for titles, descriptions, canonical of Our Studies, product rating in JSON-LD and missing alt attributes. (2) Images: 3x screens ask for 2x pixels, finer width lists, one hero picture, no hover photos on touch screens, right-sized icons, Shopify's own country flags; `tools/qa/image_weight_check.py`. (3) First Lighthouse batch: price sync throttled, pinch zoom allowed, crawlable share links, country button label. Project skills added under `.claude/skills/`: `baoyu-compress-image`, `pagespeed-enhancer`.
- Evidence: SEO score on the drafts US 91 to 97, UK 91 to 95, Europe 91 to 97; images on the US draft phone 9.5 MB to 6.1 MB and desktop 9.4 MB to 7.7 MB over eight pages; Lighthouse mobile before the last batch: performance 39 / 49, accessibility 89, best practices 75, SEO 85 / 92; ./init.sh --full READY (13 = baseline) after each batch.
- Decisions: D-080 to D-082. Lessons: L-073 to L-075. Debt: TD-035 to TD-038.
- Not verified: the last batch (master 1d1aaac; us d2ba73e, eu 13f7fcd, uk 01dc14d) was pushed after `./init.sh --full` but not checked on the drafts, because the storefronts stopped answering the test machine. Staging carries the same build (origin/staging 07033b3, theme 193151959352 updated).
- Next: run the five checks and Lighthouse again (TD-037), then the app decisions that hold most of the speed (TD-036).

---

## 2026-11-24 · nav-003, ms-004 · Promo ticket in the mobile menu, team photo controls, staging store set up
- Done: (1) Mobile menu promo redrawn as a guarantee ticket with the brand's 60-day badge (third version; the developer rejected the dark panel and a plain sand row). (2) Team section: per-person Photo zoom and Mirror the photo; Daniel West mirrored and at 120%. (3) Wellness Stand "Compatible with" links to CELLNERGY WELLNESS. (4) Store data, live at once: US refund policy typo fixed; Gut Defense System added to the `all` collection on the US and Europe. (5) Staging: branch `staging` from `us`, unpublished theme uploaded by API, header menu created, 66 Files copied from the US.
- Evidence: master 3d5ba02 (promo), 5e79705 (team data), d16306c (stand link), 21fdc05 (store tools); us 895d453, eu a397c7f, uk 315910e; origin/staging d45edb6; ./init.sh --full READY (13 = baseline); draft checks at 390x844 and 1440x900 for the promo, the team grid, the stand link (200 on each store) and Shop All (Gut Defense System listed on the US and Europe, 15 products); staging audit: images, videos, menus, collections and pages all resolve.
- Decisions: D-075 to D-078. Lessons: L-071, L-072. Debt: TD-032 to TD-034.
- Next: developer connects GitHub branch `staging` on the staging store (TD-032); owner items TD-023 to TD-031.
- Blockers: the staging storefront is password-protected, so nothing there was checked on screen.
- Later the same day: the developer asked for the theme to be published on staging; done through the Admin API (D-079). The UK, US and Europe stores are unchanged and unpublished.

---

## 2026-11-24 · qa-001 · Storefront QA fixes on the US, UK and Europe drafts
- Done: three QA reports (one per store) were traced to their sources and the theme-side defects fixed on every store. (1) The buy-box delivery tile is built from the store's currency and free delivery threshold; the US and Europe had shown "Free UK Delivery Over £150". (2) Fully NSF Tested, Made in the USA and Clinically Studied show only on products tagged Nutritionals. (3) A product priced at zero reads Not Sold Separately, with no Add to Cart, dynamic checkout, sticky bar or quick add, and is noindex. (4) Homepage review numbers come from the live LAMININE count through `[reviews]` (980+ US, 970+ UK, 910+ Europe; the typed 978+ is gone). (5) Size cards show the price per unit for the selected plan, the same number as the sticky bar. (6) Stamped's hidden review thumbnails point at the store's own product image. (7) One h1 on the homepage; Join Us, Contact and FAQs now have one. (8) Removed the typed OMNIA "PREORDER SHIPS APRIL 2026" notice. (9) "1 review" on product tab cards; long mobile menu label wraps; share dialog links and the box dialog picture have valid addresses. No product data, menu or app setting was changed.
- Evidence: master cd51c38, 7ce8b4a; us 54d04d9, 7afcfe0; eu 69bfe99, ae401d7; uk c094b7e, 6ce37c9; ./init.sh --full READY (13 = baseline); `tools/qa/store_claims_check.py us uk eu` passes at 1440x900 and 390x844; `tools/qa/broken_images_check.py us uk eu` 54 of 54 pages (23 failed before).
- Decisions: D-069 to D-074 (D-071 supersedes the typed 978+ in CLAUDE.md section 3). Lessons: L-068, L-069, L-070.
- Not defects (by design or third party): "1,100+ reviews across LifePharm products" and a pack's "Includes IMMUNE+++ (20 reviews)" (D-065); Our Studies equal to Science (sci-003, redirect at publish); filter counts above the total; Pandectes and Stamped console errors.
- Next: the owner and LifePharm items in TD-023 to TD-031, most urgent first: unpublish the 0.00 jade roller, put 220V first on the UK and Europe, fix the UK footer Join Us link.
- Blockers: the Chrome extension would not connect to Claude Code this session, so the checks ran with the Playwright scripts above.

---

## 2026-11-24 · pdp-001 · LAMININE Why It Works shows the same photo on every store
- Done: the section showed the bottle photo on Europe and the telomere illustration on the US and UK, because it fell back to each store's own benefits image. The LAMININE template now names the bottle photo (developer's pick). Checked every product on the three stores: only LAMININE differed; DIGESTIVE+++ and REFIVE use the same photo under different file names. The gallery still differs on Europe on purpose (different label and nutrition table). No product data was changed.
- Evidence: master 4aa28a9; us c8d5953, eu c3fde77, uk f96c1b2; ./init.sh --full READY (13 = baseline); `tools/qa/pdp_highlights_image_check.py` 6/6 on the US, UK and EU drafts at 1440x900 and 390x844.
- Decisions: D-068. Lessons: L-067.

## 2026-11-23 · pdp-010 · Offer and price agree on every product page
- Done: the Save badge on a size card, the struck price in Add to Cart and the struck price in the plan picker's One-time row now come from one reference price; the sticky bar reads sizes like the size card (Family Pack shows $1.52 / capsule, ml products show a price per ml, Cellnergy sizes show In stock); every price row reads struck original first, price to pay second; the plan picker's Save badge sits higher and its rows have more padding. No product data was changed.
- Evidence: master 9ed8db3, 72c5c4d, 127f229; us 4c64e2a, eu c8699da, uk 4192dc1; ./init.sh --full READY (13 = baseline); `tools/qa/pdp_price_consistency_check.py` US 28/28, UK 14/14, EU 10/10 at 1440x900 and 390x844.
- Decisions: D-067. Lessons: L-066. Debt: TD-022 (compare-at in the admin is the developer's and LifePharm's decision).

## 2026-11-23 · pdp-001 · Reviews widget: Questions tab no longer shows the reviews as well
- Done: pressing Questions in the Stamped widget left the review cards on screen with the questions below them, on every product page. Our forced two-column grid on the reviews list overrode Stamped's own hide. The hidden state is now forced too. Found by the developer.
- Evidence: master b27394e; us 04f7bf4, eu 420874c, uk 28413de; `tools/qa/pdp_reviews_tabs_check.py` at 1440x900 and 390x844: US CELLNERGY WELLNESS, LAMININE, OMEGA+++, FootCharge; UK and EU LAMININE and CELLNERGY WELLNESS; Reviews, Questions, back, Write a Review and Ask a Question each show only their own list.
- Lessons: L-065.

## 2026-11-23 · pdp-009 · Space above What to Expect on device pages
- Done: removing the large How to section (D-066) left the timeline directly under the sand cards band with no space above its heading, on every device page. The timeline now brings its own top gap after a tinted band, and a tinted cards band closes at 60% of the section gap. Pages where a plain section comes first (LAMININE and the other supplements) are unchanged.
- Evidence: master 67bc1a3; us c8bf15f, eu 5607662, uk 087d2d2; ./init.sh --full READY (13 = baseline); measured on the drafts at 1440x900 and 390x844: space above the heading 115px / 64px, band bottom 69px / 38px (US Diffuser, Hydration System, FootCharge, Wellness; UK FootCharge; EU Wellness); LAMININE still 0 on US and UK.

## 2026-11-23 · pdp-002 · Pairs Well With no longer disappears after quick add is closed
- Done: the rule that hides the customer-stories heading until the stories load also hid the whole "Pairs Well With" block once its quick-add drawer had been opened (the drawer nests another product's buy box inside the block). The rule now names its own block types. Found by the developer on a phone.
- Evidence: master cad4852; us e1a2fba, eu 369fd43, uk f60e073; `tools/qa/pdp_quick_add_check.py` at 1440x900 and 390x844: US LAMININE, OMEGA+++, Wellness Stand; UK and EU LAMININE: every product opened and closed, block still shown, cart unchanged.
- Lessons: L-064.

## 2026-11-23 · pdp-008, pdp-009 · No empty stars; one set of buy-box dropdowns
- Done: (1) Rating row: a product with no reviews shows "Includes LAMININE (980 reviews)" with stars on packs, or "1,100+ reviews across LifePharm products" elsewhere, never empty stars. (2) Every product template has the same dropdowns after the buy buttons; the "LifePharm Guarantee" card, the large How to Use / How to Replace sections and the What's in the Box section are gone. What's in the Box is a new `lp_box` block with a photo per item and a viewer. Dropdown lists are indented; "return policy" links to the refund policy. Tool `tools/store-audit/pdp_dropdowns.py`; checks `tools/qa/pdp_rating_row_check.py` and `tools/qa/pdp_dropdowns_check.py`.
- Evidence: master 7aaa372 to e2b32fc; us 832268a, eu f3ca7cd, uk 920bcad; ./init.sh --full READY (13 = baseline); rating row US 24/24, UK 8/8, EU 8/8; dropdowns US 18/18, UK 10/10, EU 10/10 at 1440x900 and 390x844. Live themes not touched.
- Decisions: D-065, D-066. Lessons: L-060 to L-063. Debt: TD-019 to TD-021.
- Next: Letisha: Stamped review requests for the zero-review products (TD-019); Truemed product list (TD-016).

## 2026-11-23 · pdp-007 · HSA/FSA payment note: one line from one setting
- Done: the US product pages showed "Pay with HSA/FSA" from hand-written blocks in 6 of 20 product templates (twice on the Diffuser and Hydration System, missing on LAMININE, OMEGA+++, IMMUNE+++, DIGESTIVE+++). Now `snippets/lp-hsa-fsa.liquid` renders one line under the trust tiles, and Theme settings > Payment notes decides which products show it. 11 template blocks removed on `us`. US draft: same ten products as before. UK and EU: hidden. `sync_branch.py` keeps `lp_hsa_*` per store and takes `--root`. New check `tools/qa/pdp_payment_note_check.py`.
- Evidence: master f2e73a5; us 57fc9c8, eu 9d3d5b3, uk 98e1f71; ./init.sh --full READY (13 = baseline); theme check us 88, unchanged; US draft 18/18, UK 4/4, EU 2/2 at 1440x900 and 390x844. Live US theme not touched.
- Decisions: D-064. Lessons: L-058, L-059. Debt: TD-016 to TD-018.
- Next: Letisha to say which products Truemed accepts (TD-016), then set the list. US trust tile still says "Free UK Delivery Over £150" (TD-017).
- Blockers: none for the build. The session ran from a clone outside iCloud; the copy in `~/Documents` is behind origin until iCloud delivers its files (TD-018).

## 2026-11-22 · coll-002, nav-002 · Collection filters redesigned; shopping links open what their label says
- Done: (1) Link audit of the UK draft, then fixes on all three stores: both "Shop best sellers" buttons open all products sorted by best selling (they opened Nutritionals); Shop menu category links ignore a tag filter saved on the menu item (UK "Nutritionals" listed one product); the product FAQ button stays on the shopper's store (it opened the US store from UK); collections page card renamed Frequency Regeneration and its "View all products" link is no longer an absolute UK address. (2) Collection filters: the drawer is replaced by chips that apply at once. Desktop shows labelled rows; phones show a Filter button, a rail of quick chips and a sheet with every choice ("Show N products"). Sort list added (Featured, Best Sellers, price). A first version (white card with two rails) was rejected by the developer the same day and replaced. Files: `snippets/lp-collection-filters.liquid` (new), `sections/main-collection.liquid`, `assets/lp-premium.js`, `locales/en.default.json`, `snippets/mega-menu-horizontal.liquid`, `snippets/lp-mobile-menu.liquid`, `sections/lp-pdp-faq.liquid`, collection, index and list-collections templates per store.
- Evidence: master 0d7410b, 08305e5, 2ba0a3a, 2b84462, a749c9e; store branches pushed (uk, us, eu); ./init.sh --full READY (13 = baseline); theme check on us 88 and eu 23 errors, unchanged; `tools/qa/collection_filters_check.py` on the UK, US and EU drafts at 1440x900 and 390x844.
- Decisions: D-048, D-049. Lessons: L-056, L-057. Debt: TD-011 to TD-015.
- Next: owner or Letisha to fix in admin: the UK "Nutritionals" menu item (TD-011, visible on the live site today), CELLNERGY FOOTCHARGE missing from UK Shop All (TD-012), US collection naming (TD-013).

## 2026-11-22 · pdp-003 · Sticky Add to Cart: one-row layout with a short Add button
- Done: bar reads thumbnail (now on mobile too), size name with one quiet line under it (price per capsule, or "In stock"), price on the right, button "Add" (accessible name still "Add to Cart"). Guarantee chip removed from the bar. A long size name wraps to two lines instead of being cut off. Files: `sections/main-product.liquid`, `assets/lp-premium.css`, `assets/lp-premium.js`.
- Evidence: ce869f3, 78d3434; ./init.sh --full READY; UK draft at 390x844 and 1440x900 on LAMININE, Cellnergy Wellness, OMNIA, Lamiderm Apex: one row on one axis, no cut-off text, no h-scroll, price and size follow the picker, no new JS errors.
- Decisions: D-047.
- Lessons: L-055 (repo folder in iCloud: evicted files make git and the checks hang).
- Next: none for this feature.

## 2026-11-21 · pdp-006 · One compact buy box on every PDP: price in Add to Cart, Ideal For everywhere, floating sticky bar
- Done: price moved into the Add to Cart button (per variant, Skio plan aware; `snippets/buy-buttons.liquid`, `syncPrice` in lp-premium.js); price row, quantity stepper, separator and Stamped badge disabled on every product template (`tools/normalize_buybox.py`). Ideal For shows on every product: theme defaults per handle when custom.value_1 is empty or holds other content, five new brand icons (circulation, foot, handsfree, travel, face). Variant cards: saving as a top-edge badge, no Free Bottle badge. Skio: legend hidden, one-line subscription note, rounded saving badge. Sticky Add to Cart rebuilt as `lp-sticky-atc`: visible whenever the main button is off screen, hidden at the footer and under drawers, inert when hidden; floating card, no product name, large price. Pack and IBO templates take the standard lower sections (`tools/sync_pdp_layout.py`); empty sections hide themselves.
- Evidence: ./init.sh --full READY; drafts at 1440x900 and 390x844: Add to Cart bottom 893 (LAMININE), 907 (Omega, Digestive), 658 (Wellness), 781 (REFIVE EU); price changes with variant on Wellness, Hydration, Power Cream; no h-scroll, no new JS errors.
- Next: Power Cream template suffix on UK/US and UK footer Join Us link still await owner approval (admin data, live-facing).

## 2026-11-21 · pdp-005 · Cellnergy buy box follows LAMININE; white product area; visible gallery borders
- Done: every Cellnergy template (FootCharge, Wellness, Stand, Power Cream, Hydration, Diffuser) now runs title, rating, summary + Ideal For, big price with hairline, IBO price, variant cards (lp_card), then the rest (`tools/normalize_cellnergy_buybox.py`). Theme price, separator and Stamped badge blocks disabled; Clinicians' Choice moved under the buy buttons. Cellnergy cards show the pack price, not "per capsule". Main product section background is #ffffff on every product template, all branches. Gallery image and thumbnails get a 1px stone outline (drawn above full-bleed photos), rounded corners, white thumbnail fill.
- Evidence: ./init.sh --full READY; draft checks 1440/390 on US Wellness, Hydration, Diffuser, LAMININE, EU Power Cream, UK LAMININE: white bg, cards and Save chips correct, no h-scroll, no new JS errors.
- Next: Power Cream template suffix on UK/US and UK footer Join Us link still await owner approval.

## 2026-11-21 · qa-001 · Full-coverage QA on UK, US, EU drafts + Cellnergy PDP family

- Done: `tools/qa/site_qa.py` (every published product, collection, page, blog, article; 390 and 1440; rate-limit aware), `tools/qa/e2e_flows.py` (menu, language, search, quick add, PDP add/qty/remove, cart, referral question, Shopify checkout; never places an order), `tools/qa/data_qa.py` (Admin API data completeness), `tools/qa/fix_mojibake.py`. Fixed: sideways scroll from long rich-text URLs (main clips overflow), duplicate `dpProductBadge` declaration, US Get Started featured a deleted product, EU Diffuser PDP had no price, dead Contact/Science links (EU, UK), U+FFFD "?" symbols in copied US/EU content, orange `.h2` override on 6 product templates, empty-cart copy, Winston/Wickson titles. All Cellnergy PDPs (Wellness, Power Cream, Hydration, Diffuser, FootCharge, Stand) share the FootCharge layout via `tools/build_cellnergy_pdp.py`; LP sections take images from metafields (comma fallbacks) or product media.
- Evidence: crawl US 463 checks / EU 346 / UK 180, 0 bad links after fixes; E2E 10/10 at 1440 and 390 on UK, US, EU (EU cart API needs pacing).
- Open (owner): Power Cream UK/US still on the default template (needs templateSuffix switch); UK footer menu Join Us points at a deleted page; merchant data gaps in `tools/qa/reports/data-latest.json` (alt text, SEO descriptions, FootCharge short summary).
- Lessons: L-054 shared theme code must not reference store-only Files; L-055 storefront QA must be paced (one tab, delays) or Cloudflare blocks the IP for ~30 min, and the cart API rate-limits separately.

---

## 2026-11-21 · review · Letisha fixes: Ideal For icons, PDP gallery, home steps, FootCharge photos

- Done: Ideal For icons moved from UK-only Files into theme assets (US/EU were blank and uneven); PDP gallery panel white, PNG packshots smaller (sand + multiply read as a grey/beige cast); How It Works centred with larger, darker type, step 1 shows the full range (`lp-home-step-choose-range.jpg`) and drops "Start with LAMININE"; FootCharge How to Use and 1-month phase use seated photos (`lp-pdp-footcharge-seated*.jpg`, cut from product image 05 with the baked text removed). All stores.
- Evidence: init.sh --full READY; Playwright US/EU 390 and 1440: 4/4 icons on one row, panel rgb(255,255,255), no horizontal scroll, no page errors; seated images load on US/EU.
- Lessons: store-specific Files referenced from shared theme code break other stores; shared icons belong in assets.

---

## 2026-11-21 · pdp-004 · Cellnergy device PDPs rebuilt on all stores

- Done: replaced the legacy Impact sections under the buy box (spec table, text walls, guarantee marquee, slider timeline) on `product.cellnergy-footcharge` and `product.cellnergy-wellness-stand` with new reusable sections `lp-pdp-overview` (image, stats, chips), `lp-pdp-cards` (image / numbered / icon cards, mobile side-scroll) and `lp-pdp-split` (image with steps, notes, detail rows); `lp-pdp-timeline` now accepts Phase blocks (Laminine still uses metafields). Copy cleaned of em dashes and softened ("helps maintain muscle tone", not "prevent atrophy"). Same templates on master, uk, us, eu.
- Evidence: `./init.sh --full` READY; Playwright on UK/US/EU drafts, both products, 390 and 1440: no broken images, no horizontal scroll, no page errors.
- Next: Letisha review of the two pages.

---

## 2026-11-20 · harness-001 · Harness adopted

- Done: added `init.sh`, `tools/harness/check_theme.py` (JSON validity, 25-section limit, range/select/checkbox vs schema, em dash and amber-deep warnings, secret scan) and `theme_check_ratchet.py` (13 accepted vendor errors). Wrote PROJECT_HISTORY, LESSONS, DECISIONS, feature_list, QUALITY_SCORE, tech-debt and `docs/knowledge/`. Moved `claudedocs/` plans into `docs/exec-plans/`. Rescued `sync_branch.py`, `port_templates.py`, `files_upload.py`, `replace_file.py` from old scratchpads into `tools/store-audit/`.
- Evidence: `./init.sh --full` READY; guard FAILs on an injected `input_border_radius: 99` in a scratch copy (the 2026-11-10 incident).
- Decisions: D-006.
- Lessons: L-045 (scripts in scratchpads), L-046 (public repo).
- Next: owner decision on the public CSVs (tech debt TD-001).

## 2026-11-20 · ms-001 · Teqnavi embeds on US/EU branches

- Done: copied Sync Engine and Enrollment Handler app embeds into `config/settings_data.json` on `us` and `eu` with live settings; draft cart attributes now match live plus `Referrer Name`.
- Lessons: L-008.

## 2026-11-19 · ref-001 · Referral prompt skipped for existing Exigo customers

- Done: dialog and mobile-menu entry not rendered when `customer.metafields.Exigo.CustomerId` is set (842b6b2). Company page team edits; PDP gallery cursor restored.
- Evidence: Exigo credit check CSV (228 orders).
