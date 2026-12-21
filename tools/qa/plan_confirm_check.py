#!/usr/bin/env python3
"""Purchase-choice dialog (D-128) and its US test (D-218) on the live storefronts, at 1440px and 390px.

    uv run --with playwright python tools/qa/plan_confirm_check.py [--store us|eu|uk|all] [--product laminine]

Each case runs in a fresh browser context (its own cart), so no real cart is touched; nothing is ordered.
Checks, per case: whether the dialog opens, what lands in the cart (plan or one-time), the Clarity events sent
(read with a getter/setter spy, because Clarity swaps window.clarity on a URL change, L-122) and page errors.
US: ask and skip groups. EU and UK: the dialog shows for everyone, even with a stored skip.
"""
import argparse, asyncio, json, re, sys

STORES = {
    'us': ('https://shop.lifepharm.com', '193373995317'),
    'eu': ('https://europe.lifepharm.com', '168919728345'),
    'uk': ('https://uk.lifepharm.com', '189821452674'),
}
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
NOISE = re.compile(r'e is not a function|shouldShowBanner|stamped|tolstoy|klaviyo|ResizeObserver|Script error|weglot|clarity|intelligems', re.I)

SPY = """
if (window.top === window) {
window.__lp = [];
const wrap = (f) => { if (!f || f.__w) return f; const w = function (...a) { if (a[0] === 'event' || a[0] === 'set') window.__lp.push(a.join(':')); return f.apply(this, a); }; w.__w = 1; return w; };
let cur;
Object.defineProperty(window, 'clarity', { configurable: true, get() { return cur; }, set(v) { cur = wrap(v); } });
// Storage is set once per test, not on every reload, so "Don't ask me again" survives the reload
try { if (!sessionStorage.getItem('__lp_init')) { sessionStorage.setItem('__lp_init', '1'); __STORAGE__ } } catch (e) {}
}
"""

# name, stored group, how the shopper adds, what they pick in the dialog, expected: dialog?, plan in cart?
CASES_US = [
    ('ask, Subscribe', 'ask', 'main', 'subscription', True, True),
    ('ask, One-Time', 'ask', 'main', 'onetime', True, False),
    ('ask, Esc then Subscribe', 'ask', 'main', 'esc', True, True),
    ('ask, sticky bar', 'ask', 'sticky', 'subscription', True, True),
    ('skip', 'skip', 'main', None, False, True),
    ('skip, sticky bar', 'skip', 'sticky', None, False, True),
    ('picker touched first (One-Time)', 'ask', 'touch', None, False, False),
    ("don't ask again, then add again", 'ask', 'never', 'onetime', True, False),
]
CASES_OTHER = [
    ('stored skip is ignored', 'skip', 'main', 'subscription', True, True),
    ('One-Time', None, 'main', 'onetime', True, False),
    ('sticky bar', None, 'sticky', 'subscription', True, True),
    ('picker touched first (One-Time)', None, 'touch', None, False, False),
]


async def run_case(browser, store, width, product, case):
    name, group, how, pick, want_dialog, want_plan = case
    base, _ = STORES[store]
    ctx = await browser.new_context(viewport={'width': width, 'height': 900 if width > 500 else 844}, user_agent=UA)
    storage = (f"localStorage.setItem('lp-planq-test', '{group}');" if group else "localStorage.removeItem('lp-planq-test');") \
        + "localStorage.removeItem('lp-plan-ask'); localStorage.removeItem('lp-plan-pref');"
    await ctx.add_init_script(SPY.replace('__STORAGE__', storage))
    page = await ctx.new_page()
    errors = []
    page.on('pageerror', lambda e: None if NOISE.search(str(e)) else errors.append(str(e)[:140]))
    out = {'store': store, 'width': width, 'case': name}
    try:
        await page.goto(f'{base}/products/{product}'  # the live theme itself: no preview bar over the sticky Add to Cart
                        , wait_until='load', timeout=90000)
        await page.wait_for_timeout(2500)
        await page.mouse.wheel(0, 400)  # first scroll starts Clarity (D-208)
        await page.wait_for_timeout(2500)
        dialog = page.locator('[data-lp-planq]')
        # The buy box's own form (Pairs Well With has product forms of its own in the same section)
        form_id = await dialog.get_attribute('data-form')
        main_btn = page.locator(f'form[id="{form_id}"] button[type="submit"]').first

        async def press():
            if how == 'sticky':
                await page.mouse.wheel(0, 3000)
                await page.wait_for_selector('lp-sticky-atc.is-visible', timeout=15000)
                await page.wait_for_timeout(2500)
                # Klaviyo's sign-up pop-up can open after a long scroll; a shopper closes it first
                popup = page.locator('[aria-label="POPUP Form"] button[aria-label*="lose"]')
                if await popup.count():
                    await popup.first.click(); await page.wait_for_timeout(800)
                await page.locator('lp-sticky-atc button[type="submit"]').first.click()
            else:
                await main_btn.scroll_into_view_if_needed()
                await main_btn.click()
            await page.wait_for_timeout(1500)
            return await dialog.evaluate('d => d.open')

        if how == 'touch':
            await page.locator('.shopify-section--main-product skio-plan-picker').get_by_text(re.compile('one-time', re.I)).first.click()
            await page.wait_for_timeout(1200)
        opened = await press()
        if opened and pick == 'esc':
            await page.keyboard.press('Escape'); await page.wait_for_timeout(800)
            out['after_esc_cart'] = await page.evaluate("fetch('/cart.js').then(r=>r.json()).then(c=>c.item_count)")
            opened = await press()
            pick_now = 'subscription'
        else:
            pick_now = pick
        if opened and pick_now:
            if how == 'never':
                await dialog.locator('[data-lp-planq-never]').check()
            await dialog.locator(f'[data-lp-planq-choice="{pick_now}"]').click()
        await page.wait_for_timeout(4000)
        if how == 'never':  # a second add must not ask again and keeps One-Time
            await page.evaluate("fetch('/cart/clear.js',{method:'POST'})"); await page.wait_for_timeout(800)
            await page.reload(wait_until='load'); await page.wait_for_timeout(3000)
            await page.mouse.wheel(0, 400); await page.wait_for_timeout(1500)
            out['second_dialog'] = await press()
            await page.wait_for_timeout(3500)
        cart = await page.evaluate("fetch('/cart.js').then(r=>r.json())")
        lines = [(i['product_title'], (i.get('selling_plan_allocation') or {}).get('selling_plan', {}).get('name', 'one-time')) for i in cart['items']]
        mine = [l for l in lines if l[0].lower().startswith(product.split('-')[0][:5])]
        has_plan = bool(mine) and mine[0][1] != 'one-time'
        out.update(dialog=opened if how != 'never' else True, cart=lines, events=await page.evaluate('window.__lp'), errors=errors)
        ok = bool(mine) and has_plan == want_plan and (out['dialog'] == want_dialog)
        if 'after_esc_cart' in out:
            ok = ok and out['after_esc_cart'] == 0
        if how == 'never':
            ok = ok and out['second_dialog'] is False
        out['ok'] = ok and not errors
    except Exception as e:  # noqa: BLE001
        out.update(ok=False, error=f'{type(e).__name__}: {str(e)[-700:]}', errors=errors)
    finally:
        await ctx.close()
    return out


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--store', default='all')
    ap.add_argument('--product', default='laminine')
    ap.add_argument('--widths', default='1440,390')
    a = ap.parse_args()
    from playwright.async_api import async_playwright
    stores = list(STORES) if a.store == 'all' else [a.store]
    results = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel='chrome')  # the installed Chrome, no download
        for store in stores:
            for width in [int(w) for w in a.widths.split(',')]:
                for case in (CASES_US if store == 'us' else CASES_OTHER):
                    r = await run_case(browser, store, width, a.product, case)
                    results.append(r)
                    print(('PASS' if r['ok'] else 'FAIL'), store, width, r['case'], '| dialog', r.get('dialog'), '| cart', r.get('cart'),
                          '| events', ','.join(e.replace('event:', '') for e in r.get('events') or []), r.get('error', ''), r.get('errors') or '', flush=True)
        await browser.close()
    bad = [r for r in results if not r['ok']]
    print(f'\n{len(results) - len(bad)}/{len(results)} passed')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
