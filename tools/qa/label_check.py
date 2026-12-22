"""Fact check: the ingredient lists on a store match that store's product labels (D-221).

The labels are transcribed once into tools/qa/labels/<store>.json. Each store branch's locale
holds the same text in lp.ingredients.<key>_html (+ <key>_2_html past 1000 characters), and
snippets/lp-label-ingredients.liquid shows it on the product page. Run this after any change
to an ingredient list, a label file, a product template or the snippets that show the list.

  # 1. the branch's locale equals the label file (offline, no network)
  python3 tools/qa/label_check.py --store us --root /path/to/checkout-of-us

  # 2. the pages show the label text and none of the old wrong terms (draft or live)
  uv run --no-project --with playwright python tools/qa/label_check.py --store us --render [--theme 1234]

Exit code 1 when anything does not match. Rules: docs/knowledge/product-labels.md.
"""
import argparse, html, json, pathlib, re, sys, time

HERE = pathlib.Path(__file__).resolve().parent
LIMIT = 1000  # Shopify rejects a locale value over 1000 characters


def load_labels(store):
    return json.loads((HERE / "labels" / f"{store}.json").read_text())


def text_of(fragment):
    """Visible text of an HTML fragment, whitespace collapsed."""
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def paragraphs(fragment):
    return [p for p in (text_of(x) for x in re.split(r"</p>", fragment)) if p]


def check_locale(labels, root):
    raw = (pathlib.Path(root) / "locales" / "en.default.json").read_text()
    locale = json.loads(re.sub(r"^\s*/\*.*?\*/", "", raw, flags=re.S))
    found = locale.get("lp", {}).get("ingredients", {})
    fails = []
    for key, product in labels["products"].items():
        first, second = found.get(f"{key}_html"), found.get(f"{key}_2_html", "")
        if first is None:
            fails.append(f"{key}: lp.ingredients.{key}_html is missing from the locale")
            continue
        for name, value in ((f"{key}_html", first), (f"{key}_2_html", second)):
            if len(value) > LIMIT:
                fails.append(f"{key}: {name} is {len(value)} characters, Shopify allows {LIMIT}")
        if first + second != product["html"]:
            a, b = first + second, product["html"]
            at = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), min(len(a), len(b)))
            fails.append(f"{key}: locale differs from the label at character {at}: locale '...{a[max(0, at-30):at+40]}' label '...{b[max(0, at-30):at+40]}'")
        for term in product.get("must_not_contain", []):
            if term.lower() in (first + second).lower():
                fails.append(f"{key}: locale contains '{term}'")
    for key in found:
        base = key.removesuffix("_html").removesuffix("_2")
        if base not in labels["products"]:
            fails.append(f"locale has lp.ingredients.{key} but the label file has no '{base}'")
    return fails


def check_render(labels, theme):
    from playwright.sync_api import sync_playwright

    fails, checked = [], 0
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")  # installed Google Chrome: no separate browser download
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        for key, product in labels["products"].items():
            want = paragraphs(product["html"])
            for handle in product["handles"]:
                url = f"https://{labels['domain']}/products/{handle}"
                if theme:
                    url += f"?preview_theme_id={theme}"
                for attempt in range(3):
                    response = page.goto(url, wait_until="domcontentloaded", timeout=60000)
                    if response and response.status != 429:
                        break
                    time.sleep(5 * (attempt + 1))
                served = page.evaluate("() => window.Shopify && Shopify.theme ? String(Shopify.theme.id) : ''")
                if theme and served != str(theme):
                    fails.append(f"{handle}: served theme {served}, expected preview {theme}")
                body = re.sub(r"\s+", " ", page.evaluate("() => document.body.textContent")).strip()
                checked += 1
                missing = [w for w in want if w not in body]
                for w in missing:
                    fails.append(f"{handle}: label text not on the page: '{w[:90]}...'")
                for term in product.get("must_not_contain", []):
                    if term.lower() in body.lower():
                        fails.append(f"{handle}: page still shows '{term}'")
                print(f"{'OK  ' if not missing else 'FAIL'} {handle} (theme {served})")
                time.sleep(2)
        browser.close()
    return fails, checked


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--store", required=True, help="label file name in tools/qa/labels, e.g. us")
    ap.add_argument("--root", help="checkout of the store branch: compare its locale with the labels")
    ap.add_argument("--render", action="store_true", help="open the product pages and check what they show")
    ap.add_argument("--theme", help="preview theme id for --render (default: the live theme)")
    args = ap.parse_args()
    if not args.root and not args.render:
        ap.error("give --root, --render or both")
    labels = load_labels(args.store)
    fails = []
    if args.root:
        locale_fails = check_locale(labels, args.root)
        print(f"locale: {len(labels['products'])} products, {len(locale_fails)} problems")
        fails += locale_fails
    if args.render:
        render_fails, checked = check_render(labels, args.theme)
        print(f"render: {checked} pages, {len(render_fails)} problems")
        fails += render_fails
    for f in fails:
        print("FAIL", f)
    for key, note in labels.get("no_label_yet", {}).items():
        print(f"note  {key}: {note}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
