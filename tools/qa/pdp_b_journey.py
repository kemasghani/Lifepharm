#!/usr/bin/env python3
"""Shopper journeys on PDP B (D-220), unpublished US theme 194831057205, at 1440x900 and 390x844 (iPhone UA, touch).

Each journey runs in a fresh browser, clicks only what a shopper sees, and stops when Shopify's checkout page has
loaded: no order is placed. It checks what the Exigo connector reads from the order (cart attribute `Referral`, our
`Referrer Name`) and the line Skio bills (variant, selling plan) right before checkout, then reads the checkout page.

  1 link      IBO link (?ref=Jeans) -> 120 Count, One-Time -> main button -> drawer shows the locked referrer ->
              Checkout goes straight on (no question, D-142/D-175) -> checkout
  2 pick      no link (store default) -> Subscribe & Save, 8 weeks -> sticky bar -> Checkout -> referral question ->
              Add My Referrer -> the app's search "Jean Standard" -> pick -> drawer shows the name -> Checkout -> checkout
  3 skip      no link -> 30 Count, One-Time -> Checkout -> question -> "No, Continue to Checkout" -> checkout, store default

    uv run --with playwright python tools/qa/pdp_b_journey.py [--widths 1440,390] [--only link,pick,skip]
"""
import argparse, asyncio, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = 'https://shop.lifepharm.com'
THEME = '194831057205'
IBO_ALIAS, IBO_NAME = 'Jeans', 'Jean Standard'  # a public IBO web alias, already used in docs/knowledge/integrations.md
DEFAULTS = {'retaildirect', 'corporphan', 'corporateshopifyretail'}
IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1'
NOISE = re.compile(r'klaviyo|stamped|tolstoy|clarity|weglot|gorgias|9gtb|ResizeObserver|Script error|intelligems|unload|Permissions-Policy|ERR_FAILED|401|403|favicon', re.I)

PICKER = """() => { const p = document.querySelector('.shopify-section--main-product skio-plan-picker'); const r = p && p.shadowRoot;
  return { plan: p && p.selectedSellingPlan ? p.selectedSellingPlan.name : null,
    first: r ? ([...r.querySelectorAll('.group-container')].sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top)[0]?.querySelector('.group-title')?.textContent || '').replace(/\\s+/g, ' ').trim() : null,
    points: r ? [...r.querySelectorAll('.group-content-additional li')].map(l => l.textContent.replace(/\\s+/g, ' ').trim()) : [],
    atc: (document.querySelector('.product-info__buy-buttons button[type=submit]') || {}).textContent?.replace(/\\s+/g, ' ').trim() } }"""
CART = """() => fetch('/cart.js').then(r => r.json()).then(c => ({ count: c.item_count, total: c.total_price / 100,
  lines: c.items.map(i => ({ title: i.product_title, variant: i.variant_title, qty: i.quantity, price: i.final_line_price / 100, plan: i.selling_plan_allocation ? i.selling_plan_allocation.selling_plan.name : null })),
  attrs: Object.fromEntries(Object.entries(c.attributes).filter(([k]) => /refer/i.test(k))) }))"""
DRAWER = """() => { const d = document.getElementById('cart-drawer'); const row = d && d.querySelector('[data-lp-ref-row]');
  return { open: !!d && d.hasAttribute('open'), lines: d ? d.querySelectorAll('.lp-cline, line-item').length : 0,
    refShown: !!row && !row.hidden, refName: row ? (row.querySelector('[data-lp-ref-row-name]') || {}).textContent : null,
    changeDisabled: row ? !!(row.querySelector('[data-lp-ref-row-change]') || {}).disabled : null,
    locked: document.documentElement.hasAttribute('data-lp-ref-locked') } }"""


class Journey:
    def __init__(self, browser, name, width):
        self.browser, self.name, self.width = browser, name, width
        self.mobile = width < 500
        self.steps, self.errors = [], []

    async def open(self):
        self.ctx = await self.browser.new_context(
            viewport={'width': self.width, 'height': 844 if self.mobile else 900}, device_scale_factor=2 if self.mobile else 1,
            is_mobile=self.mobile, has_touch=self.mobile, user_agent=IPHONE if self.mobile else None)
        await self.ctx.route(lambda u: 'klaviyo' in u, lambda r: r.abort())  # its sign-up popup is a test-only overlay here
        # Pictures and fonts change nothing in these flows, and the storefront answers 429 after a few full page loads
        await self.ctx.route('**/*', lambda r: r.abort() if r.request.resource_type in ('image', 'media', 'font') else r.continue_())
        self.page = await self.ctx.new_page()
        self.page.on('pageerror', lambda e: None if NOISE.search(str(e)) else self.errors.append(str(e)[:160]))
        self.page.on('dialog', lambda d: asyncio.ensure_future(d.dismiss()))

    def log(self, step, ok, detail=None):
        self.steps.append({'step': step, 'ok': bool(ok), 'detail': detail})

    async def goto(self, query=''):
        sep = '&' if query else ''
        r = await self.page.goto(f'{BASE}/products/laminine?{query}{sep}preview_theme_id={THEME}', wait_until='domcontentloaded', timeout=90000)
        await self.page.wait_for_function("() => { const p = document.querySelector('skio-plan-picker'); return p && p.shadowRoot && p.shadowRoot.querySelector('.group-container'); }", timeout=60000)
        await self.page.wait_for_function("() => !!document.querySelector('.referral-banner__name--clickable')", timeout=30000)
        await self.page.wait_for_timeout(2500)
        await self.page.evaluate("() => document.getElementById('PBarNextFrameWrapper')?.remove()")  # Shopify's preview bar
        theme = await self.page.evaluate('() => Shopify.theme.id')
        self.log('landing', r.status == 200 and str(theme) == THEME, f'status {r.status}, theme {theme}, url {self.page.url.split("?")[1] if "?" in self.page.url else ""}')
        st = await self.page.evaluate(PICKER)
        self.log('opens on One-Time', st['plan'] is None and st['first'].startswith('One-Time'), f"first option '{st['first']}', plan {st['plan']}, button '{st['atc']}'")

    async def tap(self, locator):
        await locator.scroll_into_view_if_needed()
        if self.mobile:
            await locator.tap()
        else:
            await locator.click()

    async def size(self, count):
        card = self.page.locator('.lp-vcard').filter(has_text=re.compile(rf'\b{count}\b')).first
        await self.tap(card)
        await self.page.wait_for_timeout(1500)
        st = await self.page.evaluate(PICKER)
        chosen = await self.page.evaluate("""() => [...document.querySelectorAll('.product-info .lp-vcard')].filter(c => c.classList.contains('is-selected') || (c.htmlFor && document.getElementById(c.htmlFor)?.checked) || c.previousElementSibling?.checked).map(c => (c.querySelector('.lp-vcard__name') || c).textContent.trim())""")
        self.log(f'choose {count} Count', any(str(count) in x for x in chosen), f"chosen {chosen}, button '{st['atc']}', points {st['points'][:1]}")

    async def subscribe(self, weeks):
        await self.tap(self.page.locator('.shopify-section--main-product skio-plan-picker').locator('label[for^="group-0"] .group-title').first)
        await self.page.wait_for_timeout(1200)
        change = self.page.locator('.shopify-section--main-product skio-plan-picker').locator('.lp-freq__change').first
        await self.tap(change)
        await self.page.wait_for_timeout(600)
        sel = self.page.locator('.shopify-section--main-product skio-plan-picker').locator('.lp-freq__select select').first
        opts = await sel.evaluate('s => [...s.options].map(o => [o.value, o.textContent.trim()])')
        pick = next((v for v, t in opts if str(weeks) in t), None)
        if pick:
            await sel.select_option(pick)
        await self.page.wait_for_timeout(1200)
        st = await self.page.evaluate(PICKER)
        self.log(f'Subscribe & Save, every {weeks} weeks', st['plan'] and str(weeks) in st['plan'], f"plan '{st['plan']}', button '{st['atc']}'")

    async def add(self, sticky=False):
        if sticky:
            await self.page.evaluate("() => window.scrollTo(0, document.querySelector('.product-info__buy-buttons').getBoundingClientRect().bottom + scrollY + 300)")
            await self.page.wait_for_timeout(1200)
            bar = self.page.locator('lp-sticky-atc.is-visible button[type=submit], lp-sticky-atc.is-visible button').first
            visible = await bar.count() > 0
            plan = await self.page.evaluate("() => (document.querySelector('[data-lp-sticky-plan]') || {}).textContent")
            self.log('sticky bar after scrolling past the button', visible, f'plan label {plan!r}')
            await self.tap(bar)
        else:
            await self.tap(self.page.locator('.product-info__buy-buttons button[type=submit]').first)
        await self.page.wait_for_timeout(4000)
        planq = await self.page.evaluate("() => { const d = document.querySelector('[data-lp-planq]'); return !!(d && d.open); }")
        d = await self.page.evaluate(DRAWER)
        c = await self.page.evaluate(CART)
        self.log('add to cart -> drawer', c['count'] == 1 and d['open'] and not planq, f"drawer open {d['open']}, purchase dialog {planq}, line {c['lines']}")
        return c

    async def checkout(self, expect_question, answer=None):
        """Press Checkout in the drawer. answer: None (no question expected), 'skip' or 'pick'."""
        btn = self.page.locator('#cart-drawer button[name="checkout"]:visible').first
        await self.tap(btn)
        if not expect_question:
            await self.page.wait_for_url(re.compile(r'/checkouts?/'), timeout=45000)
            self.log('Checkout goes straight on (no referral question)', True, None)
            return
        await self.page.wait_for_function("() => { const d = document.querySelector('[data-lp-refq]'); return d && d.open; }", timeout=15000)
        txt = await self.page.evaluate("() => document.querySelector('[data-lp-refq]').innerText.replace(/\\s+/g, ' ').trim()")
        self.log('referral question at Checkout', True, txt[:120])
        if answer == 'skip':
            await self.tap(self.page.locator('[data-lp-refq] [data-lp-refq-skip]'))
            await self.page.wait_for_url(re.compile(r'/checkouts?/'), timeout=45000)
            return
        # Add My Referrer -> the app's own search
        await self.tap(self.page.locator('[data-lp-refq] [data-lp-refq-add]'))
        inp = self.page.locator('.referral-banner__modal .referral-banner__search-input:visible').first
        await inp.wait_for(timeout=15000)
        await inp.tap() if self.mobile else await inp.click()
        await inp.type(IBO_NAME, delay=60)
        res = self.page.locator('.referral-banner__result').filter(has_text=IBO_NAME).first
        await res.wait_for(timeout=20000)
        self.log('app search finds the IBO', True, (await res.text_content()).strip())
        async with self.page.expect_navigation(timeout=30000):
            await self.tap(res)  # the app saves the pick, then reloads with ?ref=<alias>
        await self.page.wait_for_function("() => { const d = document.getElementById('cart-drawer'); return d && d.hasAttribute('open'); }", timeout=20000)
        await self.page.wait_for_timeout(3000)
        d = await self.page.evaluate(DRAWER)
        self.log('after the pick the drawer reopens with the name', d['refShown'] and IBO_NAME in (d['refName'] or ''), d)
        await self.tap(self.page.locator('#cart-drawer button[name="checkout"]:visible').first)
        await self.page.wait_for_url(re.compile(r'/checkouts?/'), timeout=45000)

    async def on_checkout(self, want_lines):
        await self.page.wait_for_load_state('load')
        await self.page.wait_for_timeout(5000)
        # Mobile checkout folds the order summary behind a toggle: open it, as a shopper checking the order does
        toggle = self.page.get_by_role('button', name=re.compile('order summary', re.I)).first
        if self.mobile and await toggle.count():
            await toggle.tap()
            await self.page.wait_for_timeout(1500)
        body = re.sub(r'\s+', ' ', await self.page.evaluate('() => document.body.innerText'))
        found = [w for w in want_lines if w.lower() in body.lower()]
        money = re.findall(r'\$\d[\d,]*\.\d\d', body)
        self.log('Shopify checkout loaded (no order placed)', '/checkouts/' in self.page.url and len(found) == len(want_lines),
                 f'shows {found} of {want_lines}; amounts {money[:6]}')

    async def close(self):
        try:
            await self.page.goto(f'{BASE}/cart/clear', timeout=30000)
        except Exception:  # noqa: BLE001
            pass
        await self.ctx.close()


def referral_ok(attrs, alias, name):
    ref = attrs.get('Referral', '')
    if alias is None:
        return ref.lower() in DEFAULTS and not attrs.get('Referrer Name')
    return ref.lower() == alias.lower() and attrs.get('Referrer Name', attrs.get('referrer_name', '')) == name


async def journey_link(j):
    await j.goto(f'ref={IBO_ALIAS}')
    await j.size(120)
    c = await j.add()
    line = c['lines'][0] if c['lines'] else {}
    j.log('line: 120 Count, no plan', '120' in (line.get('variant') or '') and line.get('plan') is None, line)
    await j.page.wait_for_timeout(2000)
    d = await j.page.evaluate(DRAWER)
    j.log('drawer: referrer from the link, locked (D-144)', d['refShown'] and IBO_NAME in (d['refName'] or '') and d['locked'], d)
    c = await j.page.evaluate(CART)
    j.log('cart attributes Exigo reads', referral_ok(c['attrs'], IBO_ALIAS, IBO_NAME), c['attrs'])
    await j.checkout(expect_question=False)
    await j.on_checkout(['LAMININE', '120'])


async def journey_pick(j):
    await j.goto()
    c = await j.page.evaluate(CART)
    j.log('no link: store default on the cart', c['attrs'].get('Referral', '').lower() in DEFAULTS, c['attrs'])
    await j.subscribe(8)
    c = await j.add(sticky=True)
    line = c['lines'][0] if c['lines'] else {}
    j.log('line carries the Skio plan', line.get('plan') and '8' in line['plan'], line)
    await j.checkout(expect_question=True, answer='pick')
    await j.on_checkout(['LAMININE', '8 week'])
    # the cart that checkout was built from (same browser session)
    c = await j.page.evaluate("() => fetch('/cart.js').then(r => r.json()).then(c => Object.fromEntries(Object.entries(c.attributes).filter(([k]) => /refer/i.test(k))))")
    j.log('cart attributes Exigo reads (after the pick)', referral_ok(c, IBO_ALIAS, IBO_NAME), c)


async def journey_skip(j):
    await j.goto()
    await j.size(30)
    c = await j.add()
    line = c['lines'][0] if c['lines'] else {}
    j.log('line: 30 Count, no plan', '30' in (line.get('variant') or '') and line.get('plan') is None, line)
    await j.checkout(expect_question=True, answer='skip')
    await j.on_checkout(['LAMININE', '30'])
    c = await j.page.evaluate("() => fetch('/cart.js').then(r => r.json()).then(c => Object.fromEntries(Object.entries(c.attributes).filter(([k]) => /refer/i.test(k))))")
    j.log('cart attributes Exigo reads (store default)', referral_ok(c, None, None), c)


JOURNEYS = {'link': journey_link, 'pick': journey_pick, 'skip': journey_skip}


async def main_async(widths, only):
    from playwright.async_api import async_playwright
    out = []
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(channel='chrome')
        for w in widths:
            for n, name in enumerate(only):
                if out:
                    await asyncio.sleep(150)  # the storefront answers 429 to a fast run of fresh sessions
                j = Journey(browser, name, w)
                await j.open()
                try:
                    await JOURNEYS[name](j)
                except Exception as e:  # noqa: BLE001
                    j.log('stopped', False, f'{type(e).__name__}: {str(e)[:200]} at {j.page.url[:120]}')
                    try:
                        await j.page.screenshot(path=os.path.join(HERE, 'reports', f'journey-{name}-{w}-fail.png'))
                    except Exception:  # noqa: BLE001
                        pass
                await j.close()
                out.append({'journey': name, 'width': w, 'steps': j.steps, 'errors': j.errors})
                print(f'\n[{name} {w}]')
                for s in j.steps:
                    print(f"  {'PASS' if s['ok'] else 'FAIL'}  {s['step']}: {s['detail']}")
                if j.errors:
                    print('  JS errors:', j.errors[:4])
        await browser.close()
    json.dump(out, open(os.path.join(HERE, 'reports', 'pdp-b-journey-latest.json'), 'w'), indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--widths', default='1440,390')
    ap.add_argument('--only', default='link,pick,skip')
    a = ap.parse_args()
    os.makedirs(os.path.join(HERE, 'reports'), exist_ok=True)
    asyncio.run(main_async([int(x) for x in a.widths.split(',')], a.only.split(',')))


if __name__ == '__main__':
    main()
