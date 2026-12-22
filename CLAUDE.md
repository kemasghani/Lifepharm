# LifePharm UK theme: project rules (always follow)

Shopify **Impact 7.0.1** theme for uk.lifepharm.com. Every change in this file is a standing rule. If a request conflicts with a rule, point it out before acting.

## 0. Harness (start and end every session here)

The repo is the system of record; the map is `docs/README.md`. The GitHub repo is **public**: never commit secrets, IPs, account ids, personal emails, sales figures or customer data.

- **Start:** run `./init.sh`, read the snapshot and top entry of `docs/progress.md`, pick **one** feature in `docs/feature_list.json` and set it `in_progress`, then read the matching `docs/knowledge/` page and `docs/LESSONS.md` section.
- **During:** record decisions in `docs/DECISIONS.md` (append; reversals say "supersedes"), new pitfalls in `docs/LESSONS.md` (a lesson hit twice becomes a check in `tools/harness/check_theme.py`), deferred work in `docs/tech-debt.md`. Multi-session work gets a plan in `docs/exec-plans/active/`. A script used twice goes into `tools/`, never only a scratchpad.
- **Done means:** `./init.sh --full` passes, pushed, verified on the draft (390px and 1440px, no horizontal scroll, no new JS errors, title-case sweep), evidence written into `docs/feature_list.json`, new entry on top of `docs/progress.md`. Milestones also go into `docs/PROJECT_HISTORY.md`.

## 1. Workflow and safety

- **Live since 2026-12-12 (D-145):** the UK live theme is **"Lifepharm/master" (ID 189821452674), connected to `master`: a push to `master` goes live on the UK at once.** The News live theme is "Lifepharm/news" (190930518311), connected to `news`: a push to `news` goes live on News. US (`us`, 193373995317) and EU (`eu`, 168919728345) are live too (seen on the storefront 2026-12-16): **a push to any of these branches goes live at once.** Verify a change on a draft theme before it reaches those branches (TD-049).
- **Never publish a theme or change which theme is live** without the owner's explicit approval in chat. Rollback themes (unpublished, keep them): UK "Updated copy of Skio Go live" (188195209602), News "Updates to homepage - Dawn" (190813503783).
- UK, US, EU and News: the storefront is the theme (no preview needed). Drafts: `?preview_theme_id=<id>`; for curl use a cookie jar (`-c/-b`), otherwise the live theme is served.
- JSON templates: **25 sections at most**, otherwise Shopify silently rejects the file. Validate JSON before pushing.
- In `config/settings_data.json`, edit only the `"current"` block, never the presets.
- `.env` holds an admin token for the **US** store. It is read-only for reference and never committed.
- Shopify work: use the `shopify-plugin:*` skills and validate against the live schema (see the global CLAUDE.md).
- After changes: run `./init.sh --full` (theme guard + theme-check ratchet), push, then verify on the draft preview at 390px and 1440px. Check for no horizontal scroll and no JS errors.
- **Every change goes to every branch, in the same session** (owner's rule, 2026-11-26): `master` (UK live), `us`, `eu`, `uk` and `staging` (the staging theme by API upload, then the `staging` branch merged from `us`). `news` is a separate theme: port only files that exist there. A change is not done until all of them carry it.
  - Before copying a file across, compare it with each branch (`git diff --stat origin/master origin/<branch> -- <file>`). Equal files are copied from master; files with store-specific content (`config/settings_data.json`, product and page templates, app snippets) get the same edit merged in, never overwritten.
  - An intended difference between stores is recorded in `docs/DECISIONS.md`. Data changes in the admin (menus, alt text, redirects) are applied to every store the change concerns, staging included.

## 2. Brand guideline (LifePharm Quick Style Guide 2024)

Source: Dropbox "Branding Resources" > `LifePharm-QuickStyleGuide-2024.pdf`. Fonts are in the `Fonts` folder.

### Typography
- **Metropolis** is the only web font. It is self-hosted in `assets/metropolis-*.woff2` and loaded in `layout/theme.liquid`.
  - Display headings (h1, h2): **Playfair Display, weight 400, title case** (first letter of each word). Never all caps. Product names stay as the brand writes them (LAMININE).
  - Small headings (h3) and UI: Metropolis SemiBold (600).
  - Body: Metropolis Regular (400). Buttons and labels: SemiBold (600).
  - Eyebrows and small labels: Metropolis **ExtraBold (800)**, UPPERCASE, `letter-spacing .1em`.
- Two families only: Playfair Display for display headings, Metropolis for everything else.
- **No italics** in headings and no decorative or "weird" type styles. Accents use colour only.
- Do not add Google Fonts or any other font family.

### Colour
| Token | Value | Use |
|---|---|---|
| `--lp-ink` | **#414042** (Black 90%) | text. **Not for large panels**: the client finds dark panels too heavy |
| Light grey (`--lp-sand`) | **#E2E3E4** (light tint of Pantone 423, the style guide's light grey) | every surface that used to be beige: footer, small surfaces, the PDP comparison panel (D-182, Letisha 2026-12-17: "change all the beige on the site to the light grey"; supersedes the sand footer of D-016). Faint tints (cream grounds) use its half tint #F1F1F2; **a chosen option (size card, purchase option) is white with an amber outline, never a grey fill** (D-189); lines #CFD1D2. Ink text on it |
| `--lp-amber` | **#FF8F00** (live-site orange, chosen by Letisha 2026-11-12; was Pantone 144 #F18A00) | brand accent, **all primary CTA buttons**, badges, icons |
| `--lp-amber-deep` | #A65A00 | focus outlines, shadows and gradient depth only. **Not for text or icons**: on 2026-11-17 the developer asked for every orange accent to use `--lp-amber`, because the deep tone reads as brown/yellow |
| Logo grey | #888B8D (Pantone 423) | logo and illustration only. Too dark as a panel background (tried and rejected) |
| `--lp-muted` | #5F5E60 | secondary text (darkened from #6B6A6C so it keeps AA on #E2E3E4, D-182) |
| `--lp-page` | #FFFFFF | page and section grounds are **white** (D-120). **No beige anywhere** (D-182): `tools/brand/beige_to_grey.py` maps any that comes back |

- **Primary buttons are #FF8F00 with #1F1E20 text** (7.3:1). Never use white text on #FF8F00 (2.3:1). Do not bring back dark or "pale black" buttons.
- Product colours, for product-specific accents only:
  - Laminine #FF8F00
  - Omega+++ #E1251B
  - Digestive+++ #3DAE2B
  - Immune+++ #F2CD00
  - Lamiderm Apex / Omnia #0033A1 + gold #A48A3D
  - Cellnergy #D2232A + #898B8E
- Keep text at WCAG AA (4.5:1) or better.

## 3. Copywriting

- Natural, warm, premium English. **Spelling follows the store (D-163):** British on the UK ("recognised", "fertilised", "ageing"); US spelling on the US and EU stores ("recognized", "fertilized", "aging"). Store-specific copy lives in that branch's templates and locale, never hard-coded in a shared snippet.
- **Never use em dashes (—)**. Use commas, colons or full stops. Metafield em dashes are normalised to commas at render time.
- No exclamation marks, no hype, no filler buzzwords. Clear beats clever. One idea per section.
- Health claims stay soft and compliant ("supports", "helps"). Never "cures", "treats", "lengthens".
- Use only real trust facts:
  - 60-day money-back guarantee
  - Made in the USA
  - Fully NSF tested
  - Clinically studied
  - Free UK delivery over £150
  - LAMININE review count: the live Stamped number through the `[reviews]` placeholder (`snippets/lp-review-count.liquid`), never typed (D-071)
- Never invent ratings, numbers or testimonials.
- Do not edit merchant product data (metafields). Adapt presentation in the theme instead.
- **Ingredient lists are the store's own product label, word for word** (US label on US, EU label on EU, UK follows EU; D-221, D-222). Any change starts from the label Letisha sends, goes into `tools/qa/labels/<store>.json` and the store's locale, and must pass `tools/qa/label_check.py` on the draft and again on live. Routine: `docs/knowledge/product-labels.md`.

## 4. Motion and UX

- **Scroll reveal: at most one per section, on a visual only** (image, card group). Never on headings, body text, prices, tables, FAQ or the buy box.
- Reveal timing: 600ms, 16px travel, ease-out `cubic-bezier(.16,1,.3,1)`, plays once.
- **No infinite decorative animation**: no spinning rings, floating or bobbing elements, drifting glows or hero films.
- Never hide above-the-fold or LCP content behind JS (opacity 0).
- Always respect `prefers-reduced-motion`.
- Animations are built with **HyperFrames**, rendered to small MP4 assets and played once. Runtime UI motion (slide-ins, accordions) is CSS.
  - HyperFrames source projects: `~/Documents/Lifepharm-pdp-film` and `~/Documents/Lifepharm-referral-film`.
- Touch targets are at least 44px. Focus states are visible. Layout has no horizontal scroll at 390px.
- The homepage hero must show the trust chips in the first viewport (1280×720 and up, and mobile).

## 5. Key components

- Referral UI: since 2026-11-18 (developer's request) it is a **checkout confirmation**, not a slide-in or floating tab. `snippets/lp-referral-nudge.liquid` holds a `<dialog>` that opens when Checkout is pressed, if the Teqnavi referral app is present, no referrer is set yet, and the shopper has not ticked "Don't show this again" (localStorage `lp-ref-optout`). "Add My Referrer" opens the app's enroller search; "No, Continue to Checkout" carries on. A shopper who came through an IBO link whose referrer is already the cart's `Referral` is not asked (D-142). JS: `initReferralCheckout` in `assets/lp-premium.js`. The animation is `assets/lp-referral-anim.mp4`. The mobile menu has no referral entry and no Search entry (owner, 2026-11-26, D-108). Keep attribution logic in the app.
  - **Not shown to existing Exigo customers** (logged in with customer metafield `Exigo.CustomerId`): the dialog is not rendered. Exigo credits every order to the customer's existing enroller and ignores the order's `Referral` for them (verified 2026-11-19, `docs/multi-store/exigo-referral-credit-check-2026-11-19.csv`). Teqnavi's own setting `allow_change_when_logged_in: false` matches this. Guests cannot be identified before checkout, so they still see the question.
- PDP sections: `sections/lp-pdp-*.liquid`. They are metafield-driven (`product.metafields.custom.*`).
- Size cards: `snippets/option-value.liquid` (`lp_card`). The grid is fixed at 3 columns.
- Design tokens and global overrides: `assets/lp-premium.css`.

## 6. Exigo integration knowledge

- `docs/exigo-api/` is the full crawl of the Exigo Web Services API docs (https://api.exigo.com/3.0/, version v2025.11.7.6). It covers all 294 operations, including 42 that are in the WSDL but not in the docs menu, plus 792 types, 43 enums and the company-specific lookup fields.
- **Always read it before writing Exigo integration code.** Start with `docs/exigo-api/README.md` for transports, auth and the index, then the category file in `operations/`, then `types.md` and `enums.md`. Do not guess field names, REST routes or enum values from memory.
- Company-specific values (warehouses, ship methods, price types, etc.) need LifePharm's Exigo API credentials (see `company-lists.md`).
- Refresh with `python3 docs/exigo-api/tools/crawl.py && python3 docs/exigo-api/tools/parse.py && python3 docs/exigo-api/tools/gen.py`.

## 7. Client design preferences (Letisha Suyanto, LifePharm)

Collected from her reviews on 2026-11-12. Treat these as the brief for every new design. If a new request conflicts, ask.

### Look
- **Light and bright.** No dark panels. The page is white (D-120); surfaces and the footer are the style guide's light grey #E2E3E4, never beige (D-182, 2026-12-17). Orange is the bright live-site orange #FF8F00.
- **Footer logo is all dark grey** (#414042, `LifePharm_logo_mono_ink.png`), not the two-tone logo (Letisha, 2026-11-17).
- **Titles in title case**, never full caps. That includes accordion titles ("How to Use", "60-Day Money-Back Guarantee"), ingredient names and menu headlines.
- **Menu headlines**: larger than the links, title case, orange (`--lp-amber`).
- **Use the brand's own orange circle icons** (Dropbox "ICONS 2024"; cut versions in Files as `lp-benefit-*.png`) wherever a list of benefits would otherwise be plain text that "gets lost".
- **Follow her Dropbox designs** when one exists for a page. Ask for the source image or video if only the mockup is available.
- **Orange is always #FF8F00 (`--lp-amber`)** for text, icons and ticks. Never the deep brown-orange (Letisha, 2026-11-17).
- **Product names in brand capitals everywhere**, including running copy: LAMININE, OMEGA+++, IMMUNE+++, DIGESTIVE+++. Quoted study titles stay as published.
- **Tab, filter and button labels in title case** ("Best Sellers").
- **Imagery is minimalist and premium**: light, neutral backgrounds, soft daylight, one subject, no baked-in text, no busy props or saturated orange backdrops.

### Layout
- **Image above its text.** Timelines and step content become columns of cards (image on top), not tabs beside a collage.
- **Charts and tables take the full width**, with the title above them, not beside.
- **Space repeated elements evenly** (for example icons around a product).
- **Every image needs a title or caption** so customers know what they are looking at.
- **Say it once.** Trust icons live in one place per page (the buy box on product pages); no second strip lower down. Remove sections that repeat another one.
- **Keep long content short on screen.** No "All" tab that lists everything; open on the first category. For long timelines show all the icons and reveal the text on click.
- **Related pages are merged** (Science + Our Studies are one page).
- **Disclaimers**: centred, one line on desktop.
- **Options update the visual.** Choosing a variant must change the main image.

### Developer's own standards (same project)
- Product pages are compact: tight gaps between buy-box elements.
- Mobile: a row that does not fit scrolls sideways, and the next item is cut in half so it is clear there is more.
- Things on one row are aligned on one axis; images are sharp on retina (serve 2x to 3x).
- The sticky add-to-cart never sits on top of an open menu or under page content.
- Real customer photos (from their own reviews) beside the rating; never invented.
