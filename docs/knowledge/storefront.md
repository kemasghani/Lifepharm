# Storefront: Pages and Components

Where each part of the redesign lives and what it depends on. Rules for look and copy are in CLAUDE.md; reasons are in [../DECISIONS.md](../DECISIONS.md).

## Homepage (`templates/index.json`)

- Order: `lp-home-hero` (three benefits, one button, trust chips in the first viewport) · `lp-press` · `lp-home-steps` (How It Works, play-once clips `lp-home-step-*.mp4`) · `lp-product-tabs` (Best Sellers hand-picked via the `products` setting: LAMININE, CELLNERGY WELLNESS, IMMUNE+++, CELLNERGY FOOTCHARGE; then Skin Health, Frequency) · `lp-science` · `lp-home-life` (six brand photos) · reviews · `lp-home-cats` (`lp-cat-*.jpg`) · `lp-home-promos` · `lp-home-faq` · `lp-guarantee`.
- Disabled but kept: `lp-home-offer`, `lp-home-pairs`, `lp-home-cta`.
- The developer reviews on a phone: promo cards stack, buttons and tags never wrap, no offer repeated in two blocks, tight section gaps.

## Navigation

- Mega menu and mobile menu (Figma build). Headlines larger than links, title case, `--lp-amber`.
- Language selector `snippets/lp-lang-switch.liquid` drives Weglot's JS API (same URL, translated in place). Weglot's own switcher is hidden by CSS.
- Footer: sand `#F3EFE7` (`footer_background` in settings_data), logo `LifePharm_logo_mono_ink.png`, orange headings. Footer icon strip hidden on product pages.

## Product page (`templates/product*.json`)

- Story sections `sections/lp-pdp-*.liquid` read `product.metafields.custom.*` (text_benefits, phase_1..3, text_ingredients, value_1..5, header_*). Merchant metafield em dashes are rendered as commas. Never edit the metafields.
- Buy box: `snippets/lp-pdp-summary.liquid` (Ideal-for icons `lp-benefit-*.png`), size cards in `snippets/option-value.liquid` (`lp_card`, fixed 3 columns, savings chip vs single-bottle unit price), Skio plan picker, trust tiles, then the payment note `snippets/lp-hsa-fsa.liquid` (HSA/FSA line; shown per store from Theme settings > Payment notes, never from a template block; D-064), How to Use accordion.
- Variant changes the main image: script in `snippets/product-gallery.liquid` (L-011).
- Rating row (`snippets/lp-rating-row.liquid`): real reviewer faces on LAMININE only (from their Stamped photos); other PDPs show stars and count. With no reviews it never shows empty stars: packs show "Includes <product> (N reviews)", other products the store-wide count (D-065). Counts come from `product.metafields.stamped.reviews_count` and `collections['all']`.
- Buy-box dropdowns (D-066): Benefits, Ingredients, How to Use, What's in the Box (`lp_box` block, `snippets/lp-box-list.liquid`, photo viewer in `assets/lp-premium.js`), Specifications, 60-Day Money-Back Guarantee. Device pages keep their how-to steps and specs in the dropdown content (template JSON), not in a section. `tools/store-audit/pdp_dropdowns.py` applies the layout to a branch's product templates.
- Product templates use 20 to 23 of 25 sections (TD-007).

## Content pages

- **Science** (`page.science.json` and `page.our-studies.json`, same stack): `lp-sci-hero`, `lp-sci-intro`, `lp-sci-chapters` (#how-it-works), `lp-sci-studies` (#studies, product filter chips, first product open), `lp-sci-standard`. Add a study as a `study` block in **both** templates; its products field must match a filter name.
- **Company / About Us** (`/pages/company`, `page.company.json`; `/pages/about` is unused): `lp-about-*` sections (hero facts, founder story, credo, values, team with bio dialog, logos) plus `lp-history` (milestone `event` blocks: image, date, text).
- **Join Us** (`page.join-us.json`): identical on all branches. US and EU render it on page handle `join-us-1724800657`; UK on `join-us`.
- **Collection**: banner `lp-collection-all-products.jpg` (+ `-mobile-v3.jpg`, 390x480 box). Product-card hover photo from Files `lp-hover-<handle>.jpg` (`snippets/product-card.liquid`), else the second media. Filters: `snippets/lp-collection-filters.liquid` (layout "Filter bar" in `main-collection`; D-048): chip links built from `collection.filters`, a Filter sheet (`<dialog>`) under 1000px, a short sort list; state is kept across the section refresh by `initFilterBar` in `assets/lp-premium.js`. Filter names and values come from Search & Discovery; a filter that cannot narrow the list is not shown. Check with `tools/qa/collection_filters_check.py`.

## Cart drawer

- `sections/cart-drawer.liquid` + `snippets/lp-cart-line.liquid`; JS in `assets/lp-premium.js`; CSS in the "Cart drawer (premium revamp)" block of `assets/lp-premium.css`.
- Gift offer (D-178, theme settings > Gift offer, off by default): buy box card `snippets/lp-gift-offer.liquid`, config JSON `snippets/lp-gift-offer-config.liquid` (layout), `initGiftOffer` in `assets/lp-premium.js` keeps gift line (`_lp_gift`) and code in step with the one-time qualifying item; the gift line in `lp-cart-line` has a Free Gift label and no stepper. Buy X Get Y codes skip subscription lines (L-107).
- One action: Checkout (overlay-group `show_view_cart_button: false`). Discounts as chips plus a Savings row.
- Free delivery: one `.lp-ship` card for both states; Liquid computes `lp_fd_reached` with the same rule as the free-shipping bar; JS rechecks with `Shopify.currency.rate`, fills to 100%, then plays `assets/lp-free-delivery.mp4` once per session (sessionStorage `lp-fd-played`). Row `[data-lp-ship-row]` shows "Delivery: Free". UK rule: free standard delivery at £150 or more, otherwise £7.95.
- No cart page (D-172): `snippets/lp-cart-redirect.liquid` sends /cart to the last page (from checkout) or the home page, with the drawer open and the query string kept.
- Share Your Cart: `snippets/lp-share-cart.liquid`, calls the external lpshopify shared-cart API under the cart's `Referral` or the store default (D-193, L-111); delegated events (L-013). `snippets/lp-ref-guard.liquid` drops a default `?ref=` when a referrer is already saved.

## Referral dialog (checkout confirmation)

- Markup and CSS `snippets/lp-referral-nudge.liquid` (`<dialog data-lp-refq>`); JS `initReferralCheckout` in `assets/lp-premium.js`; animation `assets/lp-referral-anim.mp4`.
- Trigger: capture-phase `submit` on forms whose submitter is `name="checkout"` (drawer).
- Shows only if: Teqnavi button `.referral-banner__name--clickable` exists, no referrer yet (with one, Checkout goes straight on, D-175), no removal this session (sessionStorage `lp-ref-removed`), localStorage `lp-ref-optout` is not `1`, and the customer has no `Exigo.CustomerId` metafield (not rendered at all for them).
- "Add My Referrer" closes the drawer and clicks the app button. The app sets cart attribute `Referral` and cookie `refId`, then reloads to `?ref=<webalias>`; the intent survives in sessionStorage `lp-refq-resume`, so the drawer reopens with the name (no confirmed dialog since D-175). The theme writes cart attribute `Referrer Name`.
- "No, Continue to Checkout" re-submits with `requestSubmit` (after a reload: `/checkout`).
- Drawer row `[data-lp-ref-row]` in `sections/cart-drawer.liquid` (styles in the dialog snippet): name chip with pencil = change (opens the app search), bin = remove after an inline confirm (`Referral` = store default, reload with `?ref=<default>`). No referrer after a removal this session (sessionStorage `lp-ref-removed`; never shown to a shopper who never set one, the checkout question asks them): `[data-lp-ref-add-row]` "Referred by someone? + Add Referrer" opens the app search. Locked (D-144, `html[data-lp-ref-locked]`): plain name, no pencil, no bin; JS refuses too (D-175).
- Depends on the Teqnavi app block in `sections/header-group.json`; the app's own bar is collapsed by CSS.
- Mobile menu keeps "Were you referred by someone?" (`.lp-menu__ref`), also hidden for Exigo customers.
