"""Copy the blocks of a Bloggle post on the News store into its structured fields (D-125).

Reads the post body and fills, word for word, the article metafields that `news_blog_definitions.py` created:
buttons, video, summary, faq (blog_faq entries), related_articles, sources, author (blog_author entry).
The body is never edited: the `news` theme hides a Bloggle block once the same field is filled, so a post
can be moved one at a time and moved back by clearing its fields (--clear).

Usage: python3 tools/store-audit/news_bloggle_to_fields.py <article-handle> [--apply | --clear]
Without a flag it prints what it would write. Moving posts is a content change: only with Letisha's go-ahead.
"""
import sys, os, re, json, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shopify import gql

STORE = 'news'
ARTICLE = '''query($q:String!){ articles(first:1, query:$q){ nodes{ id handle title body blog{ handle } } } }'''
FIND = '''query($q:String!){ articles(first:5, query:$q){ nodes{ id handle blog{ handle } } } }'''
UPSERT = '''mutation($h:MetaobjectHandleInput!,$m:MetaobjectUpsertInput!){ metaobjectUpsert(handle:$h, metaobject:$m){
  metaobject{ id } userErrors{ field message } } }'''
SET = '''mutation($m:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$m){ metafields{ key } userErrors{ field message } } }'''
DELETE = '''mutation($m:[MetafieldIdentifierInput!]!){ metafieldsDelete(metafields:$m){ deletedMetafields{ key } userErrors{ message } } }'''
FILE = '''query($q:String!){ files(first:1, query:$q){ nodes{ id } } }'''
KEYS = ['buttons', 'video', 'summary', 'faq', 'featured_products', 'sources', 'related_articles', 'author', 'reviewed_by']


def text(fragment):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', fragment))).strip()


def block(body, cls):
    """HTML of the first element whose class list holds `cls`, up to the next Bloggle block."""
    m = re.search(r'<(\w+)[^>]*class="[^"]*\b' + re.escape(cls) + r'\b[^"]*"', body)
    if not m:
        return ''
    nxt = re.search(r'<\w+[^>]*class="[^"]*\bbggle--block\b', body[m.end():])
    return body[m.start(): m.end() + (nxt.start() if nxt else 6000)]


def rich(paragraphs):
    return json.dumps({'type': 'root', 'children': paragraphs})


def para(value):
    return {'type': 'paragraph', 'children': [{'type': 'text', 'value': value}]}


def extract(body):
    out = {}
    buttons = re.findall(r'class="bggle_button[^"]*"[^>]*>\s*<a href="(https?://[^"]+)"[^>]*>([^<]+)<', body)
    if buttons:
        out['buttons'] = [{'text': html.unescape(t).strip(), 'url': u} for u, t in buttons[:3]]

    video = re.search(r'<iframe[^>]+src="https?://(?:www\.)?youtube(?:-nocookie)?\.com/embed/([\w-]{11})', block(body, 'bggle_video') or body)
    if video:
        out['video'] = f'https://www.youtube.com/watch?v={video.group(1)}'

    items = []
    for one in re.findall(r'<div class="text-summary[^"]*">(.*?)</div>\s*</div>', block(body, 'bggle_summary'), re.S):
        label = re.search(r'<strong>(.*?)</strong>', one, re.S)
        lab = text(label.group(1)) if label else ''
        rest = text(one[label.end():] if label else one)
        children = ([{'type': 'text', 'value': lab + ' ', 'bold': True}] if lab else []) + [{'type': 'text', 'value': rest}]
        items.append({'type': 'list-item', 'children': children})
    if items:
        out['summary'] = rich([{'type': 'list', 'listType': 'unordered', 'children': items}])

    faq = []
    for ld in re.findall(r'<script type="application/ld\+json">(.*?)</script>', body, re.S):
        if 'FAQPage' not in ld:
            continue
        try:
            data = json.loads(ld)
        except ValueError:
            continue
        for q in data.get('mainEntity', []):
            question = (q.get('name') or '').strip()
            answer = ((q.get('acceptedAnswer') or {}).get('text') or '').strip()
            if question and answer:
                faq.append((question, answer))
    if faq:
        out['faq'] = faq

    related = re.findall(r'class="bggle_blog-post-url" href="(?:https?://news\.lifepharm\.com)?/blogs/([\w-]+)/([\w-]+)"', block(body, 'bggle_reco_blog_posts'))
    if related:
        out['related_articles'] = related[:3]

    sources = re.search(r'<h[23][^>]*>\s*(?:References|Sources)\s*</h[23]>(.*?)(?=<h[1-3][\s>]|$)', body, re.S | re.I)
    if sources:
        links = [(u, text(t)) for u, t in re.findall(r'<a[^>]+href="(https?://[^"]+)"[^>]*>(.*?)</a>', sources.group(1), re.S)]
        if links:
            out['sources'] = [{'text': t[:255], 'url': u} for u, t in links[:30] if t]

    author = block(body, 'bggle_author')
    if author:
        name = re.search(r'<p[^>]*>(.*?)</p>', author, re.S)
        img = re.search(r'data-src="[^"]*/files/([^"?/]+?)(?:_\d+x)?\.(png|jpe?g|webp)', author)
        if name and text(name.group(1)):
            out['author'] = {'name': text(name.group(1)), 'photo': (img.group(1) + '.' + img.group(2)) if img else None}
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        sys.exit(__doc__)
    nodes = gql(STORE, ARTICLE, {'q': f'handle:{args[0]}'})['data']['articles']['nodes']
    if not nodes:
        sys.exit('no article ' + args[0])
    art = nodes[0]
    if '--clear' in sys.argv:
        r = gql(STORE, DELETE, {'m': [{'ownerId': art['id'], 'namespace': 'custom', 'key': k} for k in KEYS]})['data']['metafieldsDelete']
        print('cleared', [d['key'] for d in r['deletedMetafields'] if d], r['userErrors'] or '')
        return
    found = extract(art['body'])
    print(art['title'], f"({art['blog']['handle']}/{art['handle']})")
    for k, v in found.items():
        print(' ', k, json.dumps(v, ensure_ascii=False)[:300])
    if '--apply' not in sys.argv:
        print('dry run: nothing written')
        return

    fields = []
    for k in ('buttons', 'video', 'summary', 'sources'):
        if k in found:
            fields.append({'key': k, 'value': found[k] if isinstance(found[k], str) else json.dumps(found[k], ensure_ascii=False)})
    if 'faq' in found:
        ids = []
        for i, (q, a) in enumerate(found['faq'], 1):
            r = gql(STORE, UPSERT, {'h': {'type': 'blog_faq', 'handle': f"{art['handle'][:80]}-faq-{i}"},
                                    'm': {'fields': [{'key': 'question', 'value': q[:160]}, {'key': 'answer', 'value': rich([para(a)])}]}})['data']['metaobjectUpsert']
            if r['userErrors']:
                print('  faq', i, r['userErrors'])
            else:
                ids.append(r['metaobject']['id'])
        if ids:
            fields.append({'key': 'faq', 'value': json.dumps(ids[:10])})
    if 'related_articles' in found:
        ids = []
        for blog, handle in found['related_articles']:
            for n in gql(STORE, FIND, {'q': f'handle:{handle}'})['data']['articles']['nodes']:
                if n['blog']['handle'] == blog and n['handle'] == handle:
                    ids.append(n['id'])
        if ids:
            fields.append({'key': 'related_articles', 'value': json.dumps(ids)})
    if 'author' in found:
        a = found['author']
        mo_fields = [{'key': 'name', 'value': a['name']}]
        if a['photo']:
            f = gql(STORE, FILE, {'q': f"filename:{a['photo']}"})['data']['files']['nodes']
            if f:
                mo_fields.append({'key': 'photo', 'value': f[0]['id']})
        handle = re.sub(r'[^a-z0-9]+', '-', a['name'].lower()).strip('-')
        r = gql(STORE, UPSERT, {'h': {'type': 'blog_author', 'handle': handle},
                                'm': {'fields': mo_fields, 'capabilities': {'publishable': {'status': 'ACTIVE'}}}})['data']['metaobjectUpsert']
        if r['userErrors']:
            print('  author', r['userErrors'])
        else:
            fields.append({'key': 'author', 'value': r['metaobject']['id']})
    r = gql(STORE, SET, {'m': [{'ownerId': art['id'], 'namespace': 'custom', **f} for f in fields]})['data']['metafieldsSet']
    print('written', [m['key'] for m in r['metafields'] or []], r['userErrors'] or '')


if __name__ == '__main__':
    main()
