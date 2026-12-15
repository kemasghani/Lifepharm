"""Check that "Pairs Well With" follows the cart (D-160): a product taken out of the cart drawer comes back without a reload.
Two cases per viewport: one product of the list in the cart, then every product of the list in the cart (the block is gone).
Uses a fresh anonymous cart and never goes to checkout.

Usage: uv run --no-project --with playwright python tools/qa/pdp_pairs_cart_check.py <outdir> <base_url> <handle> [--local] [--theme <id>]
       --local serves this checkout's assets/lp-premium.js in place of the store's copy, to test a change before any push.
       Set LP_CHROME if system Chrome is not installed."""
import asyncio, json, os, sys
from playwright.async_api import async_playwright

args = sys.argv[1:]; LOCAL = '--local' in args
if LOCAL: args.remove('--local')
THEME = None
if '--theme' in args: i = args.index('--theme'); THEME = args[i + 1]; del args[i:i + 2]
OUT, BASE, HANDLE = args; TAG = BASE.split('//')[1].split('.')[0]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
LAUNCH = {'executable_path': os.environ['LP_CHROME']} if os.environ.get('LP_CHROME') else {'channel': 'chrome'}
NOISE = ['e is not a function', 'shouldShowBanner', 'stamped', 'tolstoy', 'klaviyo', 'ResizeObserver loop', 'Script error', 'weglot', 'clarity',
         'intelligems', 'triplewhale', 'pandectes', 'skio', 'gorgias', 'Failed to load resource', 'unload is not allowed', 'shop.app', 'Failed to fetch']
ROWS = """() => [...document.querySelectorAll('.shopify-section--main-product [data-block-type="associated-products"] .horizontal-product-list > .horizontal-product')].map(r => r.dataset.productHandle)"""
# Height of the block on every frame, to prove that it grows in steps and does not jump.
RECORD = """() => { const b = document.querySelector('.shopify-section--main-product [data-block-type="associated-products"]'); window.__h = []; window.__on = true;
  const f = () => { __h.push(Math.round(b.getBoundingClientRect().height)); if (window.__on) requestAnimationFrame(f); }; f(); }"""

async def main():
    os.makedirs(OUT, exist_ok=True); ok = True
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, **LAUNCH)
        for name, vp in (('390', {'width': 390, 'height': 844}), ('1440', {'width': 1440, 'height': 900})):
            for case in ('one', 'all'):
                ctx = await browser.new_context(viewport=vp, user_agent=UA, device_scale_factor=2); page = await ctx.new_page(); errors = []; served = []
                page.on('pageerror', lambda e: errors.append(str(e)))
                if LOCAL:
                    async def swap(route): served.append(1); await route.fulfill(path=os.path.join(ROOT, 'assets/lp-premium.js'), content_type='application/javascript')
                    await page.route('**/assets/lp-premium.js*', swap)
                if THEME: await page.goto(f'{BASE}/?preview_theme_id={THEME}', wait_until='domcontentloaded')
                url = f'{BASE}/products/{HANDLE}'
                await page.goto(url, wait_until='domcontentloaded'); await page.wait_for_timeout(4000)
                full = await page.evaluate(ROWS)
                if not full: ok = False; print('FAIL', name, case, 'no products in the block (none set up, or the store answered 429: wait a few minutes)'); await ctx.close(); continue
                take = full[-1:] if case == 'one' else full
                await page.evaluate("""async (hs) => { for (const h of hs) { const p = await (await fetch(`/products/${h}.js`)).json(); const v = p.variants.find(v => v.available); await new Promise(r => setTimeout(r, 1500));
                    await fetch('/cart/add.js', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ items: [{ id: v.id, quantity: 1 }] }) }); } }""", take)
                await page.goto(url, wait_until='domcontentloaded'); await page.wait_for_timeout(4000)
                hidden = await page.evaluate(ROWS)
                if not await page.locator('.shopify-section--main-product [data-block-type="associated-products"]').count():
                    ok = False; print('FAIL', name, case, 'block missing after the reload; page title:', await page.title()); await ctx.close(); continue
                block = page.locator('.shopify-section--main-product [data-block-type="associated-products"]')
                await page.evaluate("() => { const b = document.querySelector('.shopify-section--main-product [data-block-type=\"associated-products\"]'); const t = b.getClientRects().length ? b : b.previousElementSibling || b.parentElement; t.scrollIntoView({ block: 'center' }) }")
                await page.wait_for_timeout(800); await page.evaluate(RECORD)
                await page.evaluate("() => document.querySelector('cart-drawer').show()"); await page.wait_for_timeout(1500)
                for _ in take:
                    await page.evaluate("() => document.querySelector('cart-drawer line-item-quantity a[href*=\"/cart/change\"]').click()"); await page.wait_for_timeout(3000)
                await page.wait_for_timeout(2500)
                back = await page.evaluate(ROWS); heights = await page.evaluate("() => { window.__on = false; return window.__h.filter((v, i, a) => !i || v !== a[i - 1]) }")
                await page.keyboard.press('Escape'); await page.wait_for_timeout(1500)
                if await block.count(): await block.scroll_into_view_if_needed(); await page.wait_for_timeout(800)
                await page.screenshot(path=os.path.join(OUT, f'{TAG}-pairs-{HANDLE}-{case}-{name}.png'))
                state = await page.evaluate("() => ({ theme: Shopify.theme.id, hscroll: document.documentElement.scrollWidth > innerWidth, clip: [...document.querySelectorAll('[data-block-type=\"associated-products\"] .horizontal-product')].some(r => r.style.overflow) })")
                errs = [e[:140] for e in errors if not any(n.lower() in e.lower() for n in NOISE)]
                good = hidden == [h for h in full if h not in take] and back == full and not state['hscroll'] and not state['clip'] and not errs and (not LOCAL or bool(served))
                ok = ok and good
                print('PASS' if good else 'FAIL', json.dumps({'viewport': name, 'case': case, 'full': full, 'in cart': hidden, 'after removing': back, 'height steps': len(heights), 'heights': heights[:4] + ['...'] + heights[-3:], **state, 'errors': errs}))
                await ctx.close()
        await browser.close()
    print('RESULT', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)

asyncio.run(main())
