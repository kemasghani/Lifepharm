#!/usr/bin/env python3
"""Port the GLOWGIFT promo (D-181/D-183) from the `us` branch to another store's checkout.

Usage: python3 tools/brand/port_glowgift.py <theme root> <us root> [--enable <buy variant id> <ends_at ISO> <ends note>]
Always: adds sections/lp-promo-bar.liquid and the lp.promo_bar locale keys (code only, nothing shown).
With --enable: promo bar before the announcement bar (which is switched off for the promo), GLOWGIFT slide first
on the homepage (LP hero switched off), and the gift offer on in settings_data "current". Store-specific values only.
"""
import json, re, sys, shutil, os

root, us = sys.argv[1], sys.argv[2]
enable = '--enable' in sys.argv
if enable:
    i = sys.argv.index('--enable'); variant, ends_at, note = sys.argv[i + 1:i + 4]

def load(p):
    s = open(p, encoding='utf-8').read()
    m = re.match(r'\s*/\*.*?\*/\s*', s, re.S)
    return (m.group(0) if m else ''), json.loads(s[m.end():] if m else s)

def save(p, head, d):
    open(p, 'w', encoding='utf-8').write(head + json.dumps(d, indent=2, ensure_ascii=False) + '\n')

shutil.copy(os.path.join(us, 'sections/lp-promo-bar.liquid'), os.path.join(root, 'sections/lp-promo-bar.liquid'))

loc = os.path.join(root, 'locales/en.default.json'); s = open(loc, encoding='utf-8').read()
if '"promo_bar"' not in s:
    anchor = '    "gift": {\n      "eyebrow": "Free Gift"'
    assert s.count(anchor) == 1, 'locale anchor'
    block = '    "promo_bar": {\n      "ends": "Offer ends {{ date }}",\n      "days": "d",\n      "hours": "h",\n      "minutes": "m",\n      "seconds": "s"\n    },\n'
    s = s.replace(anchor, block + anchor); open(loc, 'w', encoding='utf-8').write(s)

if enable:
    link = f'/products/lamiderm-apex-smart-serum?variant={variant}&offer=glowgift'
    _, ush = load(os.path.join(us, 'sections/header-group.json'))
    hp = os.path.join(root, 'sections/header-group.json'); head, h = load(hp)
    bar = json.loads(json.dumps(ush['sections']['lp_promo_bar']))
    bar['settings'].update(link=link, ends_at=ends_at, ends_note=note)
    h['sections']['lp_promo_bar'] = bar
    if 'lp_promo_bar' not in h['order']:
        h['order'].insert(h['order'].index('announcement-bar'), 'lp_promo_bar')
    h['sections']['announcement-bar']['disabled'] = True
    save(hp, head, h)

    _, usi = load(os.path.join(us, 'templates/index.json'))
    ip = os.path.join(root, 'templates/index.json'); head, x = load(ip)
    slide = json.loads(json.dumps(usi['sections']['slideshow_promo']))
    slide['blocks'] = {'image_YABtjT': slide['blocks']['image_YABtjT']}
    slide['block_order'] = ['image_YABtjT']
    slide['blocks']['image_YABtjT']['settings']['button_link'] = link
    x['sections']['slideshow_promo'] = slide
    if 'slideshow_promo' not in x['order']:
        x['order'].insert(0, 'slideshow_promo')
    x['sections']['lp_home_hero']['disabled'] = True
    assert len(x['sections']) <= 25, len(x['sections'])
    save(ip, head, x)

    sp = os.path.join(root, 'config/settings_data.json'); head, sd = load(sp)
    sd['current'].update(lp_offer_enable=True, lp_offer_code='GLOWGIFT', lp_offer_buy_variant=variant,
                         lp_offer_buy_label='LAMIDERM 50 mL', lp_offer_gift='omnia', lp_offer_ends_at=ends_at)
    save(sp, head, sd)
print('done', root)
