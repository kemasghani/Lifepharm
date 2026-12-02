"""Builds snippets/lp-store-map.liquid: which LifePharm store serves which country, and which page has a twin on the other stores.

The three stores (US, UK, Europe) are separate Shopify shops. Google cannot tell that their near-identical English pages
belong together, and a shopper can land on a store that cannot ship to them. This map feeds:
  snippets/lp-hreflang.liquid        cross-store hreflang links in <head>
  snippets/lp-region-prompt.liquid   the "shopping from ...?" suggestion
  snippets/lp-region-switcher.liquid the region row in the footer

Read-only. Per store it reads through the Admin API: the countries of every active market, published product, collection
and page handles, and the shop currency; from each store branch on GitHub (origin/<branch>) the free delivery threshold.
Pages and collections whose handle differs between stores are matched with the remap table in tools/store-audit/stores.json
(UK handle -> store handle). A twin is listed only when the page is published on that store, so no hreflang points at a 404.

Usage: python3 tools/seo/store_map.py [--check]
       Writes snippets/lp-store-map.liquid. --check exits 1 when the file on disk differs from what the stores say now.
Re-run after a market, product, collection or page is added or removed, then copy the file to every store branch."""
import json, pathlib, re, subprocess, sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'tools' / 'store-audit'))
import shopify  # noqa: E402

OUT = REPO / 'snippets' / 'lp-store-map.liquid'
STORES = ['us', 'uk', 'eu']
SYMBOL = {'GBP': '£', 'EUR': '€', 'USD': '$'}
# hreflang language: every page on the three stores is English. 'en' (any other English reader) goes to the US store, which
# sells to the most countries. No x-default: German, Hungarian or Romanian readers match no English tag anyway, and an
# x-default would send them to the US store, which cannot ship to them (D-118).
CATCH_ALL = 'us'
SHOP = '''query S { shop { currencyCode primaryDomain { host } }
  markets(first: 50) { nodes { status conditions { regionsCondition { regions(first: 250) { nodes { ... on MarketRegionCountry { code } } } } } } } }'''
# Every list is read to the end: the Europe store holds more than 250 pages (old unpublished copies), and a first page of
# 250 silently left its published FAQ pages out of the map.
LISTS = {
    'product': ('''query P($after: String) { products(first: 250, after: $after, query: "status:active") { nodes { handle onlineStoreUrl } pageInfo { hasNextPage endCursor } } }''', 'products', lambda n: bool(n.get('onlineStoreUrl'))),
    'collection': ('''query C($after: String) { collections(first: 250, after: $after, query: "published_status:published") { nodes { handle } pageInfo { hasNextPage endCursor } } }''', 'collections', lambda n: True),
    'page': ('''query G($after: String) { pages(first: 250, after: $after, query: "published_status:published") { nodes { handle isPublished } pageInfo { hasNextPage endCursor } } }''', 'pages', lambda n: bool(n.get('isPublished'))),
}
PATHS = {'product': 'products', 'collection': 'collections', 'page': 'pages'}


def read_store(store):
    data = shopify.gql(store, SHOP)
    if data.get('errors'):
        sys.exit(f'{store}: {str(data["errors"])[:200]}')
    data = data['data']
    countries = set()
    for market in data['markets']['nodes']:
        if market['status'] != 'ACTIVE':
            continue
        regions = ((market.get('conditions') or {}).get('regionsCondition') or {}).get('regions') or {}
        countries.update(node['code'] for node in regions.get('nodes', []) if node and node.get('code'))
    result = {'host': data['shop']['primaryDomain']['host'], 'currency': data['shop']['currencyCode'], 'countries': sorted(countries)}
    for kind, (query, key, keep) in LISTS.items():
        nodes, error = shopify.paged(store, query, [key])
        if error:
            sys.exit(f'{store} {kind}: {error}')
        result[kind] = {n['handle'] for n in nodes if keep(n)}
    return result


def threshold(store):
    branch = shopify.CONFIG['stores'][store]['branch']
    raw = subprocess.run(['git', '-C', str(REPO), 'show', f'origin/{branch}:config/settings_data.json'],
                         capture_output=True, text=True, check=True).stdout
    current = json.loads(re.sub(r'^\s*/\*.*?\*/', '', raw, flags=re.S))['current']
    if not current.get('cart_show_free_shipping_threshold', True):
        return 0
    return int(float(current.get('cart_free_shipping_threshold') or 0))


def groups(stores):
    """Pages that exist on two stores or more, keyed by the UK handle (the source store of the remap table)."""
    remap = {s: shopify.CONFIG['stores'][s].get('remap', {}) for s in STORES}
    result = []
    for kind in PATHS:
        keys = set()
        for s in STORES:
            back = {v: k for k, v in remap[s].get(kind, {}).items()}
            keys.update(back.get(h, h) for h in stores[s][kind])
        for key in sorted(keys):
            members = {}
            for s in STORES:
                handle = remap[s].get(kind, {}).get(key, key)
                if handle in stores[s][kind]:
                    members[s] = handle
            if len(members) >= 2:
                result.append((kind, members))
    return result


def liquid(stores, twins):
    by_host = {stores[s]['host']: s for s in STORES}
    countries = {c: s for s in STORES for c in stores[s]['countries']}
    overlap = sorted(c for c in countries if sum(c in stores[s]['countries'] for s in STORES) > 1)
    if overlap:
        sys.exit(f'Countries sold by more than one store: {overlap}. Decide which store serves them before building the map.')
    data = {
        'countries': dict(sorted(countries.items())),
        'stores': {s: {'host': stores[s]['host'], 'currency': stores[s]['currency'],
                       'free': f"{SYMBOL.get(stores[s]['currency'], '')}{stores[s]['threshold']}" if stores[s]['threshold'] else '',
                       'home': 'GB' if s == 'uk' else ('US' if s == 'us' else '')} for s in STORES},
    }
    langs = {s: ([] if s != CATCH_ALL else ['en']) + [f'en-{c}' for c in stores[s]['countries']] for s in STORES}
    lines = [
        '{%- doc -%}',
        '  GENERATED by tools/seo/store_map.py. Do not edit by hand: run the tool and copy the file to every store branch.',
        '  Prints one part of the LifePharm store map, with no markup of its own.',
        '  @param {string} part - store | twins | homes | langs | json',
        '  @param {string} [store] - for part langs: us, uk or eu',
        '  @example',
        "  {% capture lp_twins %}{% render 'lp-store-map', part: 'twins' %}{% endcapture %}",
        '{%- enddoc -%}',
        '{%- liquid',
        '  case shop.domain',
    ]
    for host, s in sorted(by_host.items()):
        lines.append(f"    when '{host}'")
        lines.append(f"      assign lp_here = '{s}'")
    lines += ['  endcase', '', '  case part', "    when 'store'", '      echo lp_here', "    when 'langs'", '      case store']
    for s in STORES:
        lines.append(f"        when '{s}'")
        lines.append(f"          echo '{' '.join(langs[s])}'")
    homes = ' '.join(f"{s}>https://{stores[s]['host']}/" for s in STORES)
    lines += ['      endcase', "    when 'json'", f"      echo '{json.dumps(data, separators=(',', ':'))}'",
              "    when 'homes'", f"      echo '{homes}'",
              "    when 'twins'", "      if lp_here == blank", "        echo ''",
              "      elsif request.page_type == 'index'"]
    lines.append(f"        echo '{homes}'")
    lines += ['      else', '        case request.page_type']
    for kind in PATHS:
        lines.append(f"          when '{kind}'")
        lines.append(f'            assign lp_key = lp_here | append: "/{kind}/" | append: {kind}.handle')
    lines += ['        endcase', '        case lp_key']
    for kind, members in twins:
        whens = ', '.join(f"'{s}/{kind}/{h}'" for s, h in members.items())
        urls = ' '.join(f"{s}>https://{stores[s]['host']}/{PATHS[kind]}/{h}" for s, h in members.items())
        lines.append(f'          when {whens}')
        lines.append(f"            echo '{urls}'")
    lines += ['        endcase', '      endif', '  endcase', '-%}', '']
    return '\n'.join(lines)


def main():
    stores = {}
    for s in STORES:
        stores[s] = read_store(s)
        stores[s]['threshold'] = threshold(s)
    twins = groups(stores)
    text = liquid(stores, twins)
    count = {k: sum(1 for kind, _ in twins if kind == k) for k in PATHS}
    summary = ', '.join(f'{s} {len(stores[s]["countries"])} countries' for s in STORES)
    if '--check' in sys.argv:
        same = OUT.exists() and OUT.read_text() == text
        print(('up to date' if same else 'STALE: run tools/seo/store_map.py') + f' ({summary}; twins {count})')
        sys.exit(0 if same else 1)
    OUT.write_text(text)
    print(f'Wrote {OUT.relative_to(REPO)}: {summary}; twins {count}')


if __name__ == '__main__':
    main()
