"""Structured blog data for the News store (D-124): metaobject and article metafield definitions.

Replaces the blocks that Bloggle posts type by hand into the article body (FAQ, product cards, related
readings, sources) with fields the editor fills in and the theme lays out. Definitions only: nothing
renders until the `news` theme reads `article.metafields.custom.*` (plan: docs/exec-plans/active/news_blog_custom_data.md).

Merchant-owned (namespace `custom`, types without `$app:`): the content belongs to the store, is edited in
the admin and read by the theme, and must not disappear with the LifePharm custom app.

Usage: python3 tools/store-audit/news_blog_definitions.py [--apply] [store]   (store defaults to news)
Without --apply it only prints what is missing. Re-running is safe: existing definitions are left alone.
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shopify import gql

IMAGE = {'name': 'file_type_options', 'value': json.dumps(['Image'])}


def domains(*names):
    return {'name': 'allowed_domains', 'value': json.dumps(list(names))}


def mx(n):
    return {'name': 'max', 'value': str(n)}


def lmax(n):
    return {'name': 'list.max', 'value': str(n)}


METAOBJECTS = [
    {
        'type': 'blog_product', 'name': 'Blog Product Card', 'displayNameKey': 'name',
        'description': 'A LifePharm product shown in blog posts. Made once, picked in any post. Prices are not stored: they live on the shop.',
        'capabilities': {'publishable': {'enabled': True}, 'translatable': {'enabled': True}},
        'fieldDefinitions': [
            {'key': 'name', 'name': 'Product Name', 'type': 'single_line_text_field', 'required': True, 'validations': [mx(60)],
             'description': 'As the brand writes it, for example LAMININE or OMEGA+++.'},
            {'key': 'image', 'name': 'Image', 'type': 'file_reference', 'required': True, 'validations': [IMAGE],
             'description': 'Product photo on a light background, at least 800px wide.'},
            {'key': 'summary', 'name': 'Short Description', 'type': 'multi_line_text_field', 'validations': [mx(160)],
             'description': 'One or two lines. Soft, compliant wording: supports, helps.'},
            {'key': 'url_us', 'name': 'US Shop Link', 'type': 'url', 'required': True, 'validations': [domains('shop.lifepharm.com')]},
            {'key': 'url_uk', 'name': 'UK Shop Link', 'type': 'url', 'validations': [domains('uk.lifepharm.com')]},
            {'key': 'url_eu', 'name': 'Europe Shop Link', 'type': 'url', 'validations': [domains('europe.lifepharm.com')]},
        ],
    },
    {
        'type': 'blog_faq', 'name': 'Blog FAQ', 'displayNameKey': 'question',
        'description': 'One question and answer for the FAQ at the end of a blog post.',
        'capabilities': {'translatable': {'enabled': True}},
        'fieldDefinitions': [
            {'key': 'question', 'name': 'Question', 'type': 'single_line_text_field', 'required': True, 'validations': [mx(160)]},
            {'key': 'answer', 'name': 'Answer', 'type': 'rich_text_field', 'required': True,
             'description': 'A short, plain answer. Links and bold text are allowed.'},
        ],
    },
    {
        'type': 'blog_author', 'name': 'Blog Author', 'displayNameKey': 'name',
        'description': 'A writer or medical reviewer, shown with their credentials on the posts they wrote or reviewed.',
        'capabilities': {'publishable': {'enabled': True}, 'translatable': {'enabled': True}},
        'fieldDefinitions': [
            {'key': 'name', 'name': 'Name', 'type': 'single_line_text_field', 'required': True, 'validations': [mx(80)]},
            {'key': 'credentials', 'name': 'Credentials', 'type': 'single_line_text_field', 'validations': [mx(80)],
             'description': 'Real qualifications only, for example MD, PhD.'},
            {'key': 'bio', 'name': 'Short Bio', 'type': 'multi_line_text_field', 'validations': [mx(400)]},
            {'key': 'photo', 'name': 'Photo', 'type': 'file_reference', 'validations': [IMAGE]},
            {'key': 'profile_url', 'name': 'Profile Link', 'type': 'url',
             'description': 'Optional public profile, for example a clinic or LinkedIn page.'},
        ],
    },
]

# Article metafields, in the order they appear in the post editor. `ref` names the metaobject type a reference points to.
ARTICLE_FIELDS = [
    {'key': 'key_takeaways', 'name': 'Key Takeaways', 'type': 'list.single_line_text_field', 'validations': [mx(160), lmax(5)],
     'description': 'Up to five short points shown at the top of the post.'},
    {'key': 'featured_products', 'name': 'Featured Products', 'type': 'list.metaobject_reference', 'ref': 'blog_product',
     'validations': [lmax(6)], 'description': 'Products this post talks about. Shown as cards with a link to the shop.'},
    {'key': 'faq', 'name': 'FAQ', 'type': 'list.metaobject_reference', 'ref': 'blog_faq',
     'validations': [lmax(10)], 'description': 'Questions and answers shown at the end of the post.'},
    {'key': 'sources', 'name': 'Sources', 'type': 'list.link', 'validations': [lmax(30)],
     'description': 'Studies and references cited in the post: citation as the text, the study page as the link.'},
    {'key': 'related_articles', 'name': 'Related Articles', 'type': 'list.article_reference', 'validations': [lmax(3)],
     'description': 'Up to three posts to read next. Left empty, the theme picks posts from the same blog.'},
    {'key': 'author', 'name': 'Author', 'type': 'metaobject_reference', 'ref': 'blog_author', 'validations': [],
     'description': 'Who wrote the post.'},
    {'key': 'reviewed_by', 'name': 'Reviewed By', 'type': 'metaobject_reference', 'ref': 'blog_author', 'validations': [],
     'description': 'A qualified reviewer, only if the post was really reviewed.'},
]

READ = '''{ metaobjectDefinitions(first:100){ nodes{ id type } }
  metafieldDefinitions(first:100, ownerType:ARTICLE, namespace:"custom"){ nodes{ key } } }'''
MO_CREATE = '''mutation($d: MetaobjectDefinitionCreateInput!){ metaobjectDefinitionCreate(definition:$d){
  metaobjectDefinition{ id type } userErrors{ field message code } } }'''
MF_CREATE = '''mutation($d: MetafieldDefinitionInput!){ metafieldDefinitionCreate(definition:$d){
  createdDefinition{ id key } userErrors{ field message code } } }'''


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    store, apply = (args[0] if args else 'news'), '--apply' in sys.argv
    state = gql(store, READ)['data']
    types = {n['type']: n['id'] for n in state['metaobjectDefinitions']['nodes']}
    keys = {n['key'] for n in state['metafieldDefinitions']['nodes']}

    for mo in METAOBJECTS:
        if mo['type'] in types:
            print('exists   metaobject', mo['type'])
            continue
        if not apply:
            print('missing  metaobject', mo['type'])
            continue
        r = gql(store, MO_CREATE, {'d': mo})['data']['metaobjectDefinitionCreate']
        print('created  metaobject', mo['type'], r['userErrors'] or '')
        if r['metaobjectDefinition']:
            types[mo['type']] = r['metaobjectDefinition']['id']

    for f in ARTICLE_FIELDS:
        if f['key'] in keys:
            print('exists   article metafield custom.' + f['key'])
            continue
        if not apply:
            print('missing  article metafield custom.' + f['key'])
            continue
        validations = list(f['validations'])
        if 'ref' in f:
            if f['ref'] not in types:
                print('skipped  custom.' + f['key'], '(metaobject', f['ref'], 'missing)')
                continue
            validations.append({'name': 'metaobject_definition_id', 'value': types[f['ref']]})
        d = {'ownerType': 'ARTICLE', 'namespace': 'custom', 'key': f['key'], 'name': f['name'],
             'description': f['description'], 'type': f['type'], 'validations': validations, 'pin': True}
        r = gql(store, MF_CREATE, {'d': d})['data']['metafieldDefinitionCreate']
        print('created  article metafield custom.' + f['key'], r['userErrors'] or '')


if __name__ == '__main__':
    main()
