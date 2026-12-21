# Related Work Outside This Repo

Pointers only, so a session in this repo knows these exist. Their own docs are the source of truth.

| Project | Where | Status | Notes |
|---|---|---|---|
| Exigo → Klaviyo service (lpsync) | Private repo `LifePharm/lifepharm-marketing`, folder `exigo-klaviyo-integration/` | In progress (`int-002`); Klaviyo flows are drafts only | Replaces the HubSpot IBO workflows (V5 doc is the reference spec, HubSpot is not running). Has its own harness there: `exigo-klaviyo-integration/CLAUDE.md`, `init.sh`, `docs/` (progress, decisions, lessons, history, original plan). Start there for any lpsync work. Never set flows live without LifePharm sign-off. |
| Checkout extensions (referral block, trust block) | `~/Documents/lifepharm-checkout-referral` | Deployed 2026-11-28 as app version `developer-lifepharm-2`; blocks not placed in any checkout yet (`ref-002`, `chk-001`) | Two checkout UI extensions for the "Developer Lifepharm" app: "Referred by" and "Order with confidence" (design record in its `docs/trust-block.md`) |
| Blood Sugar pack pricing (Discount Function) | `~/code/life-pharm-pack-pricing` | Live on the US since 2026-12-22 (D-219) | Own custom app "LifePharm Pack Pricing", US store only. Tests: `npx vitest run` in the extension; activation script in `scripts/` |
| Checkout extensions, rescued copy | `~/code/lifepharm-developer-app` | Source of live version `developer-lifepharm-8` | The original `~/Documents/lifepharm-checkout-referral` was found in the iCloud Trash on 2026-12-22 and copied here. Deploy only with all three extensions |
| HyperFrames films | `~/Documents/Lifepharm-*-film`, `~/Documents/Lifepharm-freedelivery-icon` | Done | Source for the play-once MP4s in `assets/` |
| Exigo API docs crawler | `docs/exigo-api/tools/` (in this repo) | Done | Refresh: see CLAUDE.md section 6 |

Private operational facts (credentials, hosts, IPs, account ids) live in the developer's private notes, never here (L-046).
