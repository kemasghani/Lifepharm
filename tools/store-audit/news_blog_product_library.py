"""Fill the News store's product card library (blog_product metaobjects) from the US shop (D-126).

One card per active, published US product that has no card yet: name (brand capitals, + instead of
superscript plus), photo (copied into News Files), US link, and the UK and Europe links when that shop
sells the same handle. The short description is left empty: it is copy for Letisha to write, never
taken from product pages. Existing cards are never changed.

Usage: python3 tools/store-audit/news_blog_product_library.py [--apply]
Without --apply it prints what it would create.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shopify import gql

PRODUCTS = '''{ products(first:250, query:"status:active"){ nodes{ handle title onlineStoreUrl
  featuredMedia{ preview{ image{ url altText } } } } } }'''
CARDS = '''{ metaobjects(type:"blog_product", first:250){ nodes{ handle } } }'''
FILE_CREATE = '''mutation($f:[FileCreateInput!]!){ fileCreate(files:$f){ files{ id } userErrors{ field message } } }'''
UPSERT = '''mutation($h:MetaobjectHandleInput!,$m:MetaobjectUpsertInput!){ metaobjectUpsert(handle:$h, metaobject:$m){
  metaobject{ id } userErrors{ field message } } }'''
SHOPS = {'url_uk': ('uk', 'https://uk.lifepharm.com/products/'), 'url_eu': ('eu', 'https://europe.lifepharm.com/products/')}


def published(store):
    return {p['handle'] for p in gql(store, PRODUCTS)['data']['products']['nodes'] if p['onlineStoreUrl']}


def main():
    apply = '--apply' in sys.argv
    have = {n['handle'] for n in gql('news', CARDS)['data']['metaobjects']['nodes']}
    other = {key: published(store) for key, (store, _) in SHOPS.items()}
    for p in gql('us', PRODUCTS)['data']['products']['nodes']:
        if not p['onlineStoreUrl'] or p['handle'] in have:
            continue
        image = ((p['featuredMedia'] or {}).get('preview') or {}).get('image')
        if not image:
            print('skipped ', p['handle'], '(no photo)')
            continue
        name = p['title'].replace('⁺', '+')[:60]
        fields = [{'key': 'name', 'value': name}, {'key': 'url_us', 'value': f"https://shop.lifepharm.com/products/{p['handle']}"}]
        fields += [{'key': key, 'value': base + p['handle']} for key, (_, base) in SHOPS.items() if p['handle'] in other[key]]
        if not apply:
            print('create  ', p['handle'], '|', name, '|', ', '.join(f['key'] for f in fields[1:]))
            continue
        made = gql('news', FILE_CREATE, {'f': [{'originalSource': image['url'].split('?')[0], 'contentType': 'IMAGE',
                                               'alt': name, 'filename': f"blog-product-{p['handle']}." + image['url'].split('?')[0].rsplit('.', 1)[-1]}]})['data']['fileCreate']
        if made['userErrors'] or not made['files']:
            print('failed  ', p['handle'], made['userErrors'])
            continue
        fields.append({'key': 'image', 'value': made['files'][0]['id']})
        r = gql('news', UPSERT, {'h': {'type': 'blog_product', 'handle': p['handle']},
                                 'm': {'fields': fields, 'capabilities': {'publishable': {'status': 'ACTIVE'}}}})['data']['metaobjectUpsert']
        print('created ', p['handle'], '|', name, r['userErrors'] or '')


if __name__ == '__main__':
    main()
