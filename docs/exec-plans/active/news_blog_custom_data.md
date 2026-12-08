# News blog: structured post data, Bloggle replacement (D-124, D-125)

Status: **steps 1 to 3 done** (2026-12-09): definitions on the News store, the `news` theme renders them, one pilot post filled. Nothing changes on the live blog: the live theme reads no article metafields. Goal (D-125): once the redesign is live, posts are written in Shopify's own editor and Bloggle is no longer needed.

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
| Do not store what lives elsewhere | no price on the product card (prices live on the shop and change); no reading time or table of contents (the theme computes them); the video is a link, the player comes from YouTube |
| Say it once | the health disclaimer is one theme setting, not a field on every post |
| Rich text where the editor needs links or bold, plain text everywhere else | summary and FAQ answer are `rich_text_field` (bold labels, links); names and questions are plain text |
| Capabilities only where they help | `publishable` on product cards and authors (retire one without deleting it); `translatable` on all three (the store is English only today, the theme has a language switch); no `onlineStore` pages (these are not pages) |
| Readable where it is shown | storefront access PUBLIC_READ on every definition: with NONE the theme's Liquid gets blank values (L-091). The content is public blog content anyway |
| Pinned in a fixed order so editors find them | pinned 1 to 10 in the order the blocks appear on the post |
| Editor-facing names in title case, descriptions in plain British English | as created |
| Repeatable setup | `tools/store-audit/news_blog_definitions.py`: dry run by default, `--apply` creates only what is missing |
| Health content (YMYL): show who wrote and who reviewed it | `author`, `reviewed_by` with real credentials only |

## Schema

Metaobjects:

- **`blog_product`** (Blog Product Card; display name `name`; publishable, translatable): `name` text required max 60, `image` image file required, `summary` multi-line max 160, `url_us` URL required (shop.lifepharm.com), `url_uk` URL (uk.lifepharm.com), `url_eu` URL (europe.lifepharm.com).
- **`blog_faq`** (Blog FAQ; display name `question`; translatable): `question` text required max 160, `answer` rich text required.
- **`blog_author`** (Blog Author; display name `name`; publishable, translatable): `name` required max 80, `credentials` max 80, `bio` max 400, `photo` image file, `profile_url` URL.

Article metafields (`custom`, pinned in this order, which is also the order on the post):

1. `buttons`: list of links (text plus URL), max 3. Shop buttons after the text
2. `video`: URL limited to YouTube. Shown after the buttons; the player loads only when pressed (youtube-nocookie)
3. `summary`: rich text, "Summary of the Main Points" (a bulleted list, each point starting with a bold label)
4. `faq`: list of `blog_faq`, max 10. Also output as FAQPage structured data
5. `featured_products`: list of `blog_product`, max 6. Placed in the text with `[product]`; the rest show after the text
6. `featured_articles`: list of articles, max 6. Placed in the text with `[article]`; the rest show at the end of the text (D-126)
7. `sources`: list of links (citation text plus URL), max 30
8. `related_articles`: list of articles, max 3. Feeds Keep Reading (empty, or all already shown as cards: the theme picks from the same blog)
9. `author`: `blog_author`. Author box at the end, and the byline under the title
10. `reviewed_by`: `blog_author`

Replaced: `key_takeaways` (list of text) became `summary` on 2026-12-09, because Bloggle's summary points carry a bold label.

## Cards inside the text (D-126)

Shopify's article editor has no custom blocks, so a card is placed with a marker typed on its own line:

| Typed in the text | Shows |
|---|---|
| `[product]` | the next card from Featured Products |
| `[product omega]` | that product card (its handle, or the product name: `[product OMEGA+++]`) |
| `[article]` | the next post from Featured Articles |
| `[article https://news.lifepharm.com/blogs/health/...]` | that post (a link, `blog/handle` or just the handle) |

A marker that names nothing known disappears; other text in brackets (`[1]`) stays. The card library holds all published US products (`tools/store-audit/news_blog_product_library.py`, re-run to add new ones); short descriptions are empty until Letisha writes them.

## Bloggle format and how it maps

The 65 to 78 posts in the full Bloggle format all follow one order: table of contents, text sections, shop button, video, "Summary of the Main Points", FAQ, related posts, author box. Letisha uses "the faqs, related posts, and videos" (2026-12-09).

| Bloggle block | Posts | New place |
|---|---|---|
| Table of contents | 78 | automatic, from the headings (already in the redesign) |
| Shop button | 76 | `buttons` |
| Video | 77 (one each) | `video`; a video inside the text still works with the editor's video button |
| Summary of the Main Points | 76 | `summary` |
| FAQ | 77 | `faq` |
| Related posts | 78 | `related_articles` |
| Author box | 78 | `author` |
| Product blocks | 1 | `featured_products`, or `[product]` anywhere in the text |

`tools/store-audit/news_bloggle_to_fields.py <handle>` copies these blocks from a Bloggle post into its fields, word for word, and never edits the body; `--clear` undoes it. A dry run over all Bloggle posts finds the blocks in 73 to 76 posts each; one post's summary count differs and needs a look by hand.

Verified 2026-12-08: a FAQ entry written with `metaobjectUpsert`, attached with `metafieldsSet`, read back through `references`; a FAQ entry is refused in `author` (wrong definition); a non-LifePharm URL is refused in `url_us`; all test data deleted afterwards.

## Steps

1. ~~Create the definitions on the News store.~~ Done 2026-12-08, revised 2026-12-09.
2. ~~Theme (`news` branch, unpublished theme only): render the fields in `lpn-article.liquid`.~~ Done 2026-12-09 (snippets `lpn-video`, `lpn-faq`, `lpn-product-card`, `lpn-author-box`). A Bloggle post with a field filled hides its own copy of that block.
3. ~~Pilot~~ on "Shop Our Holiday Gift Guide" (health): fields copied from its Bloggle blocks, checked on the preview at 390 and 1440. One product card exists (LAMININE); the other products follow when posts need them.
4. Show Letisha the pilot on the preview and how to write a post with the fields. With her go-ahead, move the other Bloggle posts with the tool (content change, so not before).
5. Publish the `news` theme with the owner's approval. After that, new posts are written without Bloggle; the app can be removed once no post depends on its scripts.

## Open questions

- Is a post's product link always the US shop, or should the theme pick the visitor's shop (UK, Europe) when the card has that link?
- Who are the real authors and reviewers to list, and may their credentials be shown?
