"""Click-through check of PDP B (D-220) on the unpublished US theme "Lifepharm/us PDP B (A/B test)".

Fresh browser per width (1440x900, 390x844), Klaviyo's popup blocked and Shopify's preview bar removed (both test-only
overlays). Reads the plan picker, card badges, sticky bar, size shortcut, pay-later line, quote slider; adds LAMININE
through the sticky bar to the test browser's own cart (no order, the real cart is untouched). Prints a log per width.

    uv run --with playwright python tools/qa/pdp_b_check.py
"""
import asyncio, json, sys
from playwright.async_api import async_playwright
OUT = 'tools/qa/reports/pdp-b-'
URL = 'https://shop.lifepharm.com/products/laminine?preview_theme_id=194831057205'
IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1'

PICKER_STATE = """() => { const p = document.querySelector('.shopify-section--main-product skio-plan-picker'); const r = p && p.shadowRoot;
  return { plan: p && p.selectedSellingPlan ? p.selectedSellingPlan.name : null,
    badge: r ? (r.querySelector('.group-container--selected .savings, .savings') || {}).textContent?.trim() : null,
    points: r ? [...r.querySelectorAll('.group-content-additional li')].map(l => l.textContent.replace(/\\s+/g,' ').trim()) : [],
    selectHidden: r ? !!r.querySelector('.lp-freq__select[hidden]') : null,
    order: r ? [...r.querySelectorAll('.group-container')].sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top).map(g => (g.querySelector('.group-title')||{}).textContent.replace(/\s+/g,' ').trim() + (g.classList.contains('group-container--selected') ? ' [selected]' : '')) : [],
    termsShown: r ? [...r.querySelectorAll('.lp-group-content')].map(c => getComputedStyle(c).visibility + ':' + c.offsetHeight) : [],
    cards: [...document.querySelectorAll('.lp-vcard')].map(c => (c.querySelector('.lp-vcard__name')||{}).textContent + ' | ' + (([...c.querySelectorAll('.lp-vcard__badge')].map(b => b.textContent.trim()).join('')) || '-') + ' | ' + ((c.querySelector('[data-lp-vcard-unit]')||{}).textContent||'')),
    sticky: (document.querySelector('[data-lp-sticky-plan]')||{}).textContent, stickyVisible: !!document.querySelector('lp-sticky-atc.is-visible'),
    atc: (document.querySelector('.product-info__buy-buttons button[type=submit]')||{}).textContent?.replace(/\\s+/g,' ').trim() } }"""

async def run(width, height, mobile):
    tag = 'm' if mobile else 'd'
    log = []
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome')
        ctx = await b.new_context(viewport={'width': width, 'height': height}, device_scale_factor=2 if mobile else 1, is_mobile=mobile, has_touch=mobile, user_agent=IPHONE if mobile else None)
        page = await ctx.new_page()
        errors = []
        page.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)[:200]))
        page.on('console', lambda m: errors.append('console: ' + m.text[:200]) if m.type == 'error' else None)
        await ctx.route(lambda u: 'klaviyo' in u, lambda route: route.abort())
        r = await page.goto(URL, wait_until='domcontentloaded', timeout=90000)
        log.append(f'status {r.status}')
        await page.wait_for_function("() => { const p = document.querySelector('skio-plan-picker'); return p && p.shadowRoot && p.shadowRoot.querySelector('.group-container'); }", timeout=45000)
        await page.wait_for_timeout(2500)
        await page.evaluate("() => document.getElementById('PBarNextFrameWrapper')?.remove()")
        theme = await page.evaluate("() => window.Shopify && Shopify.theme ? Shopify.theme.id : null")
        log.append(f'theme {theme}')
        info = await page.evaluate("""() => ({
          benefit: (document.querySelector('.lp-pdp-benefit')||{}).textContent,
          tagline: !!document.querySelector('.lp-pdp-summary__lead'),
          chips: [...document.querySelectorAll('.lp-ideal--chips .lp-ideal__item')].map(e => e.textContent.trim()),
          quotes: [...document.querySelectorAll('.lp-quotes__slide')].length,
          sizeNote: (document.querySelector('.lp-size-note')||{}).textContent?.replace(/\\s+/g,' ').trim(),
          guarantee: (document.querySelector('.lp-buy-guarantee')||{}).textContent?.replace(/\\s+/g,' ').trim(),
          trust: [...document.querySelectorAll('.lp-trust-row--icons .lp-trust-row__item')].map(e => e.textContent.trim()),
          pay: (document.querySelector('[data-lp-paylater-toggle]')||{}).textContent?.replace(/\\s+/g,' ').trim(),
          trustRule: getComputedStyle(document.querySelector('.lp-trust-row--icons')).borderTopWidth,
          guarH: document.querySelector('.lp-buy-guarantee').offsetHeight,
          chipRowH: document.querySelector('.lp-ideal--chips .lp-ideal__list').offsetHeight,
          payPanelsShown: [...document.querySelectorAll('[data-lp-paylater-panel]')].map(e => getComputedStyle(e).display),
          dialog: !!document.querySelector('[data-lp-planq]'),
          hscroll: document.documentElement.scrollWidth > innerWidth,
          atcTop: Math.round(document.querySelector('.product-info__buy-buttons').getBoundingClientRect().top + scrollY) })""")
        log.append('page ' + json.dumps(info))
        log.append('state0 ' + json.dumps(await page.evaluate(PICKER_STATE)))
        await page.screenshot(path=OUT + f'{tag}-1-top.png')
        # buy box screenshot
        await page.evaluate("() => document.querySelector('.lp-vcard').scrollIntoView({block:'start'})")
        await page.evaluate("() => scrollBy(0, -140)")
        await page.wait_for_timeout(800)
        await page.screenshot(path=OUT + f'{tag}-2-buybox.png')
        log.append('sticky after scroll to cards: ' + str(await page.evaluate("() => !!document.querySelector('lp-sticky-atc.is-visible')")))
        # Change link
        picker = page.locator('skio-plan-picker')
        # One-Time is the default in B: choose Subscribe & Save first, then open the interval
        await picker.locator('label[for^="group-0"] .group-title').click()
        await page.wait_for_timeout(600)
        log.append('subscribe ' + json.dumps(await page.evaluate(PICKER_STATE)))
        await picker.locator('.lp-freq__change').click()
        await page.wait_for_timeout(300)
        sel = picker.locator('.lp-freq__select select')
        await sel.select_option(index=1)
        await page.wait_for_timeout(600)
        log.append('after 8 weeks ' + json.dumps(await page.evaluate(PICKER_STATE)))
        await page.screenshot(path=OUT + f'{tag}-3-change.png')
        # One-time
        await picker.locator('label[for^="one-time"]').click()
        await page.wait_for_timeout(800)
        log.append('one-time ' + json.dumps(await page.evaluate(PICKER_STATE)))
        # back to subscription
        await picker.locator('label[for^="group-0"] .group-title').click()
        await page.wait_for_timeout(800)
        # size note shortcut
        await page.locator('[data-lp-pick-option]').click()
        await page.wait_for_timeout(2500)
        log.append('after choose 120 ' + json.dumps(await page.evaluate(PICKER_STATE)))
        log.append('size note link left: ' + str(await page.locator('[data-lp-pick-option]').count()))
        # pay later
        await page.locator('[data-lp-paylater-toggle]').click()
        await page.wait_for_timeout(600)
        log.append('pay open ' + json.dumps(await page.evaluate("() => ({exp: document.querySelector('[data-lp-paylater-toggle]').getAttribute('aria-expanded'), panels: [...document.querySelectorAll('[data-lp-paylater-panel]')].map(e => getComputedStyle(e).display + ':' + e.offsetHeight)})")))
        await page.locator('[data-lp-paylater-toggle]').scroll_into_view_if_needed()
        await page.screenshot(path=OUT + f'{tag}-4-pay.png')
        # scroll past the button: sticky shows
        await page.evaluate("() => { const b = document.querySelector('.product-info__buy-buttons'); scrollTo(0, b.getBoundingClientRect().bottom + scrollY + 300); }")
        await page.wait_for_timeout(1200)
        log.append('past button ' + json.dumps(await page.evaluate(PICKER_STATE)))
        await page.screenshot(path=OUT + f'{tag}-5-sticky.png')
        # quotes autoplay
        await page.evaluate("() => document.querySelector('.lp-quotes').scrollIntoView({block:'center'})")
        await page.mouse.move(1, 1)  # the test's mouse, parked where the quotes are not (a phone has no pointer resting on them)
        cur = await page.evaluate("() => [...document.querySelectorAll('.lp-quotes__dot')].findIndex(d => d.getAttribute('aria-current')==='true')")
        for t in range(3):
            await page.wait_for_timeout(4000)
            log.append('q ' + json.dumps(await page.evaluate("() => { const tr = document.querySelector('[data-lp-quotes-track]'); const r = document.querySelector('.lp-quotes').getBoundingClientRect(); return {left: tr.scrollLeft, top: Math.round(r.top), bottom: Math.round(r.bottom), vh: innerHeight, active: document.activeElement && document.activeElement.className} }")))
        nxt = await page.evaluate("() => [...document.querySelectorAll('.lp-quotes__dot')].findIndex(d => d.getAttribute('aria-current')==='true')")
        log.append(f'quotes dot {cur} -> {nxt}')
        await page.screenshot(path=OUT + f'{tag}-6-quotes.png')
        # add to cart through the sticky bar: straight to cart, no dialog
        await page.evaluate("() => { const b = document.querySelector('.product-info__buy-buttons'); scrollTo(0, b.getBoundingClientRect().bottom + scrollY + 300); }")
        await page.wait_for_timeout(1200)
        await page.evaluate("() => document.getElementById('PBarNextFrameWrapper')?.remove()")
        await page.locator('lp-sticky-atc.is-visible button[type=submit]').click()
        await page.wait_for_timeout(4000)
        cart = await page.evaluate("async () => { const c = await fetch('/cart.js').then(r => r.json()); return c.items.map(i => i.title + ' x' + i.quantity + ' plan=' + (i.selling_plan_allocation ? i.selling_plan_allocation.selling_plan.name : 'none') + ' ' + (i.final_line_price/100)); }")
        log.append('cart ' + json.dumps(cart) + ' dialogOpen=' + str(await page.evaluate("() => !!document.querySelector('dialog[open]')")))
        await page.screenshot(path=OUT + f'{tag}-7-cart.png')
        log.append('hscroll end ' + str(await page.evaluate("() => document.documentElement.scrollWidth > innerWidth")))
        log.append('errors ' + json.dumps(errors[:12]))
        await b.close()
    print(f'===== {tag} {width}x{height}'); print('\n'.join(log))

async def main():
    await run(1440, 900, False)
    await run(390, 844, True)
asyncio.run(main())
