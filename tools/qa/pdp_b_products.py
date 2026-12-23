#!/usr/bin/env python3
"""Shopper journey on every kind of product page in PDP B (D-220), theme 194831057205, through the preview link.

One browser per width, like one shopper browsing: for each product it opens the page, reads the buy box, picks another
size, tries Subscribe & Save and its Change link and goes back to One-Time, scrolls past the button for the sticky bar,
adds to cart, raises and lowers the quantity in the drawer, removes the line. No checkout (pdp_b_journey.py covers
checkout and the referral question). Findings print as FAIL (broken) or WARN (friction); JSON in reports/.

    uv run --with playwright python tools/qa/pdp_b_products.py [--widths 390,1440] [--only laminine,omega]
"""
import argparse, asyncio, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
BASE, THEME = 'https://shop.lifepharm.com', '194831057205'
IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1'
NOISE = re.compile(r'shouldShowBanner|[et] is not a function|klaviyo|stamped|tolstoy|clarity|weglot|gorgias|9gtb|ResizeObserver|Script error|intelligems|unload|Permissions-Policy', re.I)
# One product per template in use on the US store (2026-12-23), plus the handles with review quotes
PRODUCTS = ['laminine', 'omega', 'digestive', 'immune', 'extrim-shape', 'refive', 'lamiderm-apex-smart-serum', 'omnia',
            'cellnergy-power-cream', 'cellnergy-hydration-system', 'cellnergy-diffuser-replacement', 'cellnergy-wellness',
            'cellnergy-footcharge', 'cellnergy-wellness-stand', 'gut-defense-system', 'enrollment-kit']

STATE = """() => { const q = s => document.querySelector(s); const p = q('.shopify-section--main-product skio-plan-picker'); const r = p && p.shadowRoot;
  const groups = r ? [...r.querySelectorAll('.group-container')] : [];
  const vis = e => !!e && e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden';
  const atc = q('.shopify-section--main-product .product-info__buy-buttons button[type=submit]');
  return { theme: String(Shopify.theme.id), title: q('h1')?.textContent.trim(), benefit: q('.lp-pdp-benefit')?.textContent.trim() || null,
    quotes: document.querySelectorAll('.lp-quotes__slide').length, chips: document.querySelectorAll('.lp-ideal__list li').length,
    cards: [...document.querySelectorAll('.shopify-section--main-product .lp-vcard')].map(c => (c.querySelector('.lp-vcard__name') || c).textContent.trim()),
    chosen: [...document.querySelectorAll('.shopify-section--main-product .lp-vcard')].filter(c => c.classList.contains('is-selected') || (c.htmlFor && document.getElementById(c.htmlFor)?.checked)).map(c => (c.querySelector('.lp-vcard__name') || c).textContent.trim()),
    picker: !!p && groups.length > 0, options: groups.map(g => (g.querySelector('.group-title')?.textContent || '').replace(/\\s+/g, ' ').trim()),
    plan: p && p.selectedSellingPlan ? p.selectedSellingPlan.name : null, points: r ? [...r.querySelectorAll('.lp-group-content li')].map(l => l.textContent.replace(/\\s+/g, ' ').trim()) : [],
    atc: atc ? atc.innerText.replace(/\\s+/g, ' ').trim() : null, atcDisabled: atc ? atc.disabled : null,
    guarantee: vis(q('.lp-buy-guarantee')), payLine: vis(q('.lp-paylater')), planq: !!q('[data-lp-planq]'),
    hscroll: document.documentElement.scrollWidth - innerWidth } }"""
CART = """() => fetch('/cart.js').then(r => r.json()).then(c => ({ count: c.item_count, total: c.total_price / 100,
  lines: c.items.map(i => ({ variant: i.variant_title, qty: i.quantity, price: i.final_line_price / 100, plan: i.selling_plan_allocation ? i.selling_plan_allocation.selling_plan.name : null })) }))"""
PRICE = re.compile(r'\$\d[\d,]*(?:\.\d\d)?')


class Shopper:
    def __init__(self, browser, width):
        self.browser, self.width, self.mobile = browser, width, width < 500
        self.results = []

    async def open(self):
        self.ctx = await self.browser.new_context(
            viewport={'width': self.width, 'height': 844 if self.mobile else 900}, device_scale_factor=2 if self.mobile else 1,
            is_mobile=self.mobile, has_touch=self.mobile, user_agent=IPHONE if self.mobile else None)
        await self.ctx.route(lambda u: 'klaviyo' in u, lambda r: r.abort())
        await self.ctx.route('**/*', lambda r: r.abort() if r.request.resource_type in ('image', 'media', 'font') else r.continue_())
        self.page = await self.ctx.new_page()
        self.page.on('dialog', lambda d: asyncio.ensure_future(d.dismiss()))

    async def tap(self, loc):
        # The store's 10% sign-up popup (an app, on A and B alike) can open mid-flow: a shopper closes it with "No Thanks"
        # (mobile: "No Thanks"; desktop: a "SIGN ME UP" form closed with its X)
        for text in ('No Thanks', 'SIGN ME UP'):
            hit = self.page.get_by_text(text, exact=True)
            if not (await hit.count() and await hit.first.is_visible()):
                continue
            self.popups = getattr(self, 'popups', 0) + 1
            if text == 'No Thanks':
                await hit.first.click()
            else:
                await self.page.keyboard.press('Escape')
                await self.page.wait_for_timeout(400)
                if await hit.first.is_visible():
                    await self.page.locator('[aria-label*="Close" i]:visible').last.click()
            await self.page.wait_for_timeout(600)
        await loc.scroll_into_view_if_needed()
        await (loc.tap() if self.mobile else loc.click())

    async def state(self):
        return await self.page.evaluate(STATE)

    async def run(self, handle):
        res = {'product': handle, 'width': self.width, 'fail': [], 'warn': [], 'info': {}, 'errors': []}
        fail, warn, info = res['fail'].append, res['warn'].append, res['info']
        onerr = lambda e: None if NOISE.search(str(e)) else res['errors'].append(str(e)[:160])
        self.page.on('pageerror', onerr)
        try:
            await self.page.evaluate("() => fetch('/cart/clear.js', {method: 'POST'})") if self.page.url.startswith(BASE) else None
            r = await self.page.goto(f'{BASE}/products/{handle}?preview_theme_id={THEME}', wait_until='domcontentloaded', timeout=90000)
            if r.status != 200:
                fail(f'page status {r.status}')
                return res
            try:
                await self.page.wait_for_function("() => { const p = document.querySelector('.shopify-section--main-product skio-plan-picker'); return !p || (p.shadowRoot && p.shadowRoot.querySelector('.group-container')); }", timeout=12000)
            except Exception:  # noqa: BLE001
                pass
            await self.page.wait_for_timeout(2500)
            await self.page.evaluate("() => document.getElementById('PBarNextFrameWrapper')?.remove()")
            s = await self.state()
            info['open'] = {k: s[k] for k in ('title', 'benefit', 'quotes', 'chips', 'cards', 'chosen', 'options', 'plan', 'points', 'atc')}
            if s['theme'] != THEME:
                fail(f"served theme {s['theme']}")
            if s['hscroll'] > 1:
                fail(f"horizontal scroll {s['hscroll']}px")
            if s['planq']:
                fail('purchase-choice dialog present in B')
            if not s['atc']:
                fail('no Add to Cart button')
                return res
            if s['atcDisabled']:
                warn(f"Add to Cart disabled on open: '{s['atc']}'")
            if not s['benefit']:
                warn('no benefit line under the title')
            if s['quotes'] == 0:
                warn('no review quotes')
            if not s['guarantee']:
                warn('no guarantee line under the button')
            if s['picker']:
                if not s['options'] or not s['options'][0].startswith('One-Time'):
                    fail(f"first option is {s['options'][:1]}")
                if s['plan']:
                    fail(f"opens on a subscription: {s['plan']}")
                if not any('Extra saving of $' in p for p in s['points']):
                    fail(f"subscription checklist missing the saving: {s['points']}")
                if any(re.search(r'\$0\b', p) for p in s['points']):
                    fail(f"saving reads $0: {s['points']}")
            # another size
            if len(s['cards']) > 1:
                other = next(c for c in s['cards'] if c not in s['chosen']) if s['chosen'] else s['cards'][1]
                atc_before = s['atc']
                await self.tap(self.page.locator('.shopify-section--main-product .lp-vcard').filter(has_text=other).first)
                await self.page.wait_for_timeout(2500)
                s2 = await self.state()
                info['other size'] = {'chose': other, 'chosen': s2['chosen'], 'atc': s2['atc']}
                if other not in ' '.join(s2['chosen']):
                    fail(f"size card '{other}' did not become chosen ({s2['chosen']})")
                if s2['atc'] == atc_before:
                    warn(f"button price unchanged after choosing {other}: '{s2['atc']}'")
                if bool(s2['benefit']) != bool(s['benefit']) or s2['quotes'] != s['quotes']:
                    fail('benefit line or quotes lost after changing size')
                if s['picker'] and s2['plan']:
                    fail(f'changing size switched to a subscription: {s2["plan"]}')
            # subscription and back
            if s['picker'] and len(s['options']) > 1:
                pk = self.page.locator('.shopify-section--main-product skio-plan-picker')
                before = (await self.state())['atc']
                await self.tap(pk.locator('label[for^="group-0"] .group-title').first)
                await self.page.wait_for_timeout(1500)
                s3 = await self.state()
                info['subscribe'] = {'plan': s3['plan'], 'atc': s3['atc']}
                if not s3['plan']:
                    fail('tapping Subscribe & Save did not select a plan')
                elif s3['atc'] == before:
                    warn(f"button price unchanged on Subscribe: '{s3['atc']}'")
                ch = pk.locator('.lp-freq__change').first
                if await ch.count():
                    await self.tap(ch)
                    await self.page.wait_for_timeout(800)
                    sel = pk.locator('.lp-freq__select select').first
                    if not await sel.is_visible():
                        fail('Change did not open the frequency select')
                    else:
                        opts = await sel.evaluate('s => [...s.options].map(o => o.value)')
                        if len(opts) > 1:
                            await sel.select_option(opts[-1])
                            await self.page.wait_for_timeout(1500)
                            s4 = await self.state()
                            info['frequency'] = s4['plan']
                            if s4['plan'] == s3['plan']:
                                fail('choosing another interval did not change the plan')
                await self.tap(pk.locator('.group-title').filter(has_text='One-Time').first)
                await self.page.wait_for_timeout(1500)
                s5 = await self.state()
                if s5['plan']:
                    fail(f"could not go back to One-Time (plan {s5['plan']})")
            # sticky bar
            await self.page.evaluate("() => { const b = document.querySelector('.shopify-section--main-product .product-info__buy-buttons'); window.scrollTo(0, b.getBoundingClientRect().bottom + scrollY + 400); }")
            await self.page.wait_for_timeout(1500)
            sticky = await self.page.evaluate("() => { const s = document.querySelector('lp-sticky-atc'); const l = document.querySelector('[data-lp-sticky-plan]'); return { shown: !!s && s.classList.contains('is-visible'), label: l && !l.hidden ? l.textContent.trim() : null }; }")
            info['sticky'] = sticky
            if not sticky['shown']:
                warn('sticky bar not shown after scrolling past the button')
            elif s['picker'] and sticky['label'] != 'One-Time Purchase':
                warn(f"sticky label '{sticky['label']}' while One-Time is chosen")
            await self.page.evaluate('() => window.scrollTo(0, 0)')
            await self.page.wait_for_timeout(600)
            # add to cart
            st = await self.state()
            await self.tap(self.page.locator('.shopify-section--main-product .product-info__buy-buttons button[type=submit]').first)
            await self.page.wait_for_timeout(4500)
            c = await self.page.evaluate(CART)
            drawer = await self.page.evaluate("() => { const d = document.getElementById('cart-drawer'); return { open: !!d && d.hasAttribute('open'), lines: d ? d.querySelectorAll('.lp-cline').length : 0, planq: !!document.querySelector('[data-lp-planq][open]') }; }")
            info['cart'] = c
            if c['count'] < 1:
                fail('Add to Cart put nothing in the cart')
                return res
            if not drawer['open']:
                fail('cart drawer did not open after Add to Cart')
            if drawer['planq']:
                fail('purchase-choice dialog opened in B')
            if s['picker'] and c['lines'][0]['plan']:
                fail(f"One-Time chosen but the line has plan {c['lines'][0]['plan']}")
            btn_prices = PRICE.findall(st['atc'] or '')
            if btn_prices and f"${c['lines'][0]['price']:.2f}" not in [p if '.' in p else p + '.00' for p in btn_prices]:
                warn(f"button showed {btn_prices}, line costs ${c['lines'][0]['price']:.2f}")
            # quantity + and -
            if drawer['open']:
                plus = self.page.locator('#cart-drawer .lp-cline .lp-qty__btn--plus').first
                if await plus.count():
                    await self.tap(plus)
                    await self.page.wait_for_timeout(3000)
                    q2 = (await self.page.evaluate(CART))['lines'][0]['qty']
                    if q2 != c['lines'][0]['qty'] + 1:
                        fail(f'quantity + gave {q2}')
                    minus = self.page.locator('#cart-drawer .lp-cline .lp-qty__btn--minus').first
                    await self.tap(minus)
                    await self.page.wait_for_timeout(3000)
                    q3 = (await self.page.evaluate(CART))['lines'][0]['qty']
                    if q3 != c['lines'][0]['qty']:
                        fail(f'quantity - gave {q3}')
                rm = self.page.locator('#cart-drawer .lp-cline__remove').first
                if await rm.count():
                    await self.tap(rm)
                    go = self.page.locator('[data-lp-rmv][open] [data-lp-rmv-go]')
                    await go.wait_for(timeout=8000)
                    await self.tap(go)
                    await self.page.wait_for_timeout(3500)
                    if (await self.page.evaluate(CART))['count'] != 0:
                        fail('remove left items in the cart')
                await self.page.keyboard.press('Escape')
        except Exception as e:  # noqa: BLE001
            fail(f'stopped: {type(e).__name__}: {str(e)[:160]}')
            try:
                await self.page.screenshot(path=os.path.join(HERE, 'reports', f'products-{handle}-{self.width}-fail.png'))
            except Exception:  # noqa: BLE001
                pass
        finally:
            self.page.remove_listener('pageerror', onerr)
            try:
                await self.page.evaluate("() => fetch('/cart/clear.js', {method: 'POST'})")
            except Exception:  # noqa: BLE001
                pass
        if res['errors']:
            fail(f"JS errors: {res['errors'][:3]}")
        return res


async def main_async(widths, products):
    from playwright.async_api import async_playwright
    out = []
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(channel='chrome')
        for w in widths:
            sh = Shopper(browser, w)
            await sh.open()
            for n, h in enumerate(products):
                if n:
                    await asyncio.sleep(90)  # the storefront answers 429 to a fast run of page loads
                res = await sh.run(h)
                out.append(res)
                tag = 'FAIL' if res['fail'] else 'WARN' if res['warn'] else 'PASS'
                print(f"[{tag}] {h} @{w}", flush=True)
                for f in res['fail']:
                    print('   FAIL', f, flush=True)
                for f in res['warn']:
                    print('   WARN', f, flush=True)
            await sh.ctx.close()
        await browser.close()
    json.dump(out, open(os.path.join(HERE, 'reports', 'pdp-b-products-latest.json'), 'w'), indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--widths', default='390,1440')
    ap.add_argument('--only', default=','.join(PRODUCTS))
    a = ap.parse_args()
    os.makedirs(os.path.join(HERE, 'reports'), exist_ok=True)
    asyncio.run(main_async([int(x) for x in a.widths.split(',')], a.only.split(',')))


if __name__ == '__main__':
    main()
