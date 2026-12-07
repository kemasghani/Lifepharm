# News blog: structured post data (D-124)

Status: **step 1 done** (definitions created on the News store, 2026-12-08). Nothing renders on the live blog yet.

## Problem

Posts are built in Bloggle, which types every block into the article body as HTML: FAQ, product cards, "Related readings", sources. The blocks have no data behind them, so they break without anyone noticing and are fixed post by post.

Scan of all 232 News articles (2026-12-08):

| Block typed into the body | Posts |
|---|---|
| Links to shop product pages (mostly shop.lifepharm.com: LAMININE 62, OMEGA+++ 50, DIGESTIVE+++ 37, IMMUNE+++ 31) | 163 |
| FAQ (77 also carry FAQPage JSON-LD in the body) | 82 |
| Health disclaimer copied into the body | 30 |
| References / sources list | 9 |
| Key takeaways | 4 |
| Bloggle template never filled in ("PRODUCT TITLE", "$10.0", "Blog post title 1", FAQ schema with empty answers) | 1 (lamiderm-collection) |

## Best-practice map (Shopify custom data)

| Practice | Applied here |
|---|---|
| Define before you write: every field has a definition with a type, so the admin shows a proper input and rejects bad values | 3 metaobject definitions, 7 article metafield definitions |
| Ownership follows who owns the data. App-owned (`$app`, TOML) is for an app's own data; content the merchant edits and the theme reads is merchant-owned | namespace `custom`, metaobject types without `$app:`. The LifePharm custom app only creates them; uninstalling it keeps the data |
| Repeated or shared content is a metaobject, referenced from many owners: one source of truth | a product card is made once and picked in any post; one author entry for every post they wrote |
| Typed references, not text or ids typed by hand | `metaobject_reference` limited to one definition (`metaobject_definition_id`), `article_reference` for related posts, `file_reference` limited to images |
| Validations at the definition | text `max`, `list.max`, shop links limited to their own domain (`allowed_domains`), required fields |
| Do not store what lives elsewhere | no price on the product card (prices live on the shop and change); no reading time or table of contents (the theme computes them) |
| Say it once | the health disclaimer is one theme setting, not a field on every post |
| Rich text where the editor needs links or bold, plain text everywhere else | FAQ answer is `rich_text_field`; takeaways and names are plain text |
| Capabilities only where they help | `publishable` on product cards and authors (retire one without deleting it); `translatable` on all three (the store is English only today, the theme has a language switch); no `onlineStore` pages (these are not pages) |
| Least exposure | storefront API access left at NONE: Liquid reads metafields and metaobjects regardless; open it only if a headless client needs it |
| Pinned in a fixed order so editors find them | pinned 1 to 7 in the order a post reads |
| Editor-facing names in title case, descriptions in plain British English | as created |
| Repeatable setup | `tools/store-audit/news_blog_definitions.py`: dry run by default, `--apply` creates only what is missing |
| Health content (YMYL): show who wrote and who reviewed it | `author`, `reviewed_by` with real credentials only |

## Schema

Metaobjects:

- **`blog_product`** (Blog Product Card; display name `name`; publishable, translatable): `name` text required max 60, `image` image file required, `summary` multi-line max 160, `url_us` URL required (shop.lifepharm.com), `url_uk` URL (uk.lifepharm.com), `url_eu` URL (europe.lifepharm.com).
- **`blog_faq`** (Blog FAQ; display name `question`; translatable): `question` text required max 160, `answer` rich text required.
- **`blog_author`** (Blog Author; display name `name`; publishable, translatable): `name` required max 80, `credentials` max 80, `bio` max 400, `photo` image file, `profile_url` URL.

Article metafields (`custom`, pinned in this order):

1. `key_takeaways`: list of text, max 160 each, max 5
2. `featured_products`: list of `blog_product`, max 6
3. `faq`: list of `blog_faq`, max 10
4. `sources`: list of links (citation text plus URL), max 30
5. `related_articles`: list of articles, max 3 (empty: theme picks from the same blog)
6. `author`: `blog_author`
7. `reviewed_by`: `blog_author`

Verified 2026-12-08: a FAQ entry written with `metaobjectUpsert`, attached with `metafieldsSet`, read back through `references`; a FAQ entry is refused in `author` (wrong definition); a non-LifePharm URL is refused in `url_us`; all test data deleted afterwards.

## Steps

1. ~~Create the definitions on the News store.~~ Done 2026-12-08.
2. Create the product cards once (about 15 products; images uploaded to the News store's Files), and the authors that are real (LifePharm Inc. plus the named writers).
3. Theme (`news` branch, unpublished theme only): render the fields in `lpn-article.liquid` when present, with FAQPage JSON-LD built from `custom.faq`; posts without the fields keep their body as it is. Check on the preview at 390 and 1440.
4. Pilot on one post (lamiderm-collection) with Letisha, then fill the Health posts that have FAQ or product links. Moving existing FAQ out of the body is a content edit: only with Letisha's go-ahead, post by post.
5. Publish the theme change with the owner's approval.

## Open questions

- Is a post's product link always the US shop, or should the theme pick the visitor's shop (UK, Europe) when the card has that link?
- Who are the real authors and reviewers to list, and may their credentials be shown?
