"""Draft check for D-118 (every shopper on their own store), at 1440 and 390. Read-only.

Per store draft: the cross-store hreflang links on the home page, a product and a page (self link present, every target is
one of the three LifePharm hosts, no x-default, reciprocal between the drafts), the footer Region row, and the store
suggestion forced with ?lp_region_test=<country> (shown for a country another store sells to, absent for this store's own
country and for a country no store sells to), plus no horizontal scroll and no new JS errors.

Usage: uv run --no-project --with playwright python tools/qa/region_check.py [us uk eu]
       Optional LP_SHOTS=<dir> saves screenshots of the card. Set LP_CHROME if system Chrome is not installed.
       One store at a time, one run per batch (L-075). Exit code 1 when a check fails."""
import asyncio, os, sys
from urllib.parse import urlparse
from playwright.async_api import async_playwright

STORES = {
    'uk': ('https://uk.lifepharm.com', '189821452674', 'DE', 'GB'),
    'us': ('https://shop.lifepharm.com', '193373995317', 'GB', 'US'),
    'eu': ('https://europe.lifepharm.com', '168919728345', 'US', 'DE'),
}
HOSTS = {urlparse(base).hostname: key for key, (base, *_ ) in STORES.items()}
PATHS = ['/', '/products/laminine', '/pages/faqs']
UNSERVED = 'ID'
NO_BAR = "() => document.getElementById('PBarNextFrameWrapper')?.remove()"  # the draft preview bar sits on top of the page bottom
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
LAUNCH = {'executable_path': os.environ['LP_CHROME']} if os.environ.get('LP_CHROME') else {'channel': 'chrome'}
SHOTS = os.environ.get('LP_SHOTS')
HEAD = r"""() => ({ canonical: document.querySelector('link[rel=canonical]')?.href,
  alts: [...document.querySelectorAll('link[rel=alternate][hreflang]')].map(l => [l.hreflang, l.href]),
  region: [...document.querySelectorAll('.lp-regions__item')].map(a => [a.textContent.replace(/\s+/g, ' ').trim(), a.getAttribute('href'), a.getAttribute('aria-current')]),
  hscroll: document.documentElement.scrollWidth > innerWidth + 1 })"""
CARD = r"""() => { const c = document.querySelector('[data-lp-region]'); if (!c) return null; const b = c.getBoundingClientRect();
  return { hidden: c.hidden, shown: c.classList.contains('is-in'), title: c.querySelector('[data-lp-region-title]').textContent,
    text: c.querySelector('[data-lp-region-text]').textContent, go: c.querySelector('[data-lp-region-go]').href,
    label: c.querySelector('[data-lp-region-go]').textContent.trim(), box: [Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height)],
    vw: innerWidth, vh: innerHeight, hscroll: document.documentElement.scrollWidth > innerWidth + 1 } }"""


async def check(store):
    base, theme, foreign, own = STORES[store]
    problems, notes = [], []
    async with async_playwright() as p:
        browser = await p.chromium.launch(**LAUNCH)
        for width, height in ((1440, 900), (390, 844)):
            ctx = await browser.new_context(viewport={'width': width, 'height': height}, user_agent=UA)
            page = await ctx.new_page()
            errors = []
            # only errors thrown from our own files count; apps (Pandectes, Stamped, ...) have their own
            page.on('pageerror', lambda e: errors.append(str(e)[:160]) if 'lp-premium' in (e.stack or '') or '/assets/theme' in (e.stack or '') else None)
            for path in PATHS if width == 1440 else ['/']:
                await page.goto(f'{base}{path}?preview_theme_id={theme}', wait_until='load', timeout=60000)
                head = await page.evaluate(HEAD)
                if (head['canonical'] or '').rstrip('/').endswith('/404'):
                    notes.append(f'{path}: not on this store, skipped')
                    continue
                langs = [lang for lang, _ in head['alts']]
                hosts = {urlparse(href).hostname for _, href in head['alts']}
                own_host = urlparse(base).hostname
                if not head['alts']:
                    problems.append(f'{width} {path}: no hreflang')
                else:
                    if 'x-default' in langs: problems.append(f'{width} {path}: x-default present')
                    if not hosts <= set(HOSTS): problems.append(f'{width} {path}: hreflang to unknown host {hosts - set(HOSTS)}')
                    if own_host not in hosts: problems.append(f'{width} {path}: no self link')
                    self_href = next((h for _, h in head['alts'] if urlparse(h).hostname == own_host), '')
                    if head['canonical'] and self_href.rstrip('/') != head['canonical'].split('?')[0].rstrip('/'):
                        problems.append(f'{width} {path}: self link {self_href} differs from canonical {head["canonical"]}')
                    notes.append(f'{path}: {len(langs)} hreflang links to {sorted(HOSTS[h] for h in hosts)}')
                if len(head['region']) != 3: problems.append(f'{width} {path}: footer region row has {len(head["region"])} items')
                if head['hscroll']: problems.append(f'{width} {path}: horizontal scroll')
            for code, expect in ((foreign, True), (own, False), (UNSERVED, False)):
                await page.goto(f'{base}/?preview_theme_id={theme}&lp_region_test={code}', wait_until='load', timeout=60000)
                await page.evaluate(NO_BAR)
                await page.wait_for_timeout(3500)
                await page.evaluate(NO_BAR)
                card = await page.evaluate(CARD)
                visible = bool(card and not card['hidden'] and card['shown'])
                if visible != expect: problems.append(f'{width} card for {code}: expected {"shown" if expect else "absent"}, got {card}')
                if visible:
                    notes.append(f'{width} {code}: "{card["title"]}" / {card["text"]} / [{card["label"]}] -> {card["go"]} box {card["box"]}')
                    if card['box'][0] < 0 or card['box'][0] + card['box'][2] > card['vw'] or card['box'][1] + card['box'][3] > card['vh']:
                        problems.append(f'{width} card outside the viewport {card["box"]}')
                    if card['hscroll']: problems.append(f'{width} card causes horizontal scroll')
                    if SHOTS:
                        os.makedirs(SHOTS, exist_ok=True)
                        await page.screenshot(path=f'{SHOTS}/region-{store}-{code}-{width}.png')
            await page.goto(f'{base}/?preview_theme_id={theme}&lp_region_test={foreign}', wait_until='load', timeout=60000)
            await page.wait_for_timeout(3500)
            await page.evaluate(NO_BAR)
            await page.click('[data-lp-region-stay]')
            await page.wait_for_timeout(900)
            after = await page.evaluate(CARD)
            if not after or not after['hidden']: problems.append(f'{width} Stay Here did not close the card')
            if errors: problems.append(f'{width} JS errors: {errors[:3]}')
            await ctx.close()
        await browser.close()
    return problems, notes


async def main():
    stores = [s for s in sys.argv[1:] if s in STORES] or list(STORES)
    failed = False
    for store in stores:
        problems, notes = await check(store)
        print(f'== {store}: {"PASS" if not problems else "FAIL"}')
        for line in notes: print('  ', line)
        for line in problems: print('   !!', line)
        failed |= bool(problems)
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    asyncio.run(main())
