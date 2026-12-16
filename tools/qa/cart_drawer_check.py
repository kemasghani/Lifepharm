"""Cart drawer check at 390 and 1440: real taps on the cart icon and the close button, with products in the cart (L-102, L-103).

Reports taps that did nothing, how long the drawer takes to open and close at 4x CPU slowdown, and product-section changes per
second while idle (a script that rewrites the page for ever shows here). Uses a throwaway cart.
Usage: uv run --no-project --with playwright python tools/qa/cart_drawer_check.py <base_url> <theme_id or -> [path]"""
import sys
from playwright.sync_api import sync_playwright
base, tid = sys.argv[1].rstrip('/'), sys.argv[2]
path = sys.argv[3] if len(sys.argv) > 3 else '/products/laminine'
ADD = """async () => { const p = await (await fetch('/products.json?limit=12')).json(); const v = p.products.flatMap((x) => x.variants.filter((v) => v.available).slice(0, 1)).slice(0, 2);
  await fetch('/cart/add.js', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ items: v.map((x) => ({ id: x.id, quantity: 1 })) }) });
  document.dispatchEvent(new CustomEvent('cart:refresh')); return v.length }"""
IDLE = """() => new Promise((r) => { let n = 0; new MutationObserver((x) => { n += x.length }).observe(document.querySelector('.shopify-section--main-product') || document.body, { subtree: true, childList: true, characterData: true }); setTimeout(() => r(n / 4), 4000) })"""
BOX = """(act) => { const d = document.getElementById('cart-drawer'); const all = act === 'open' ? [...document.querySelectorAll('header [aria-controls="cart-drawer"]')] : [...d.querySelectorAll('[is="close-button"]'), ...d.shadowRoot.querySelectorAll('[is="close-button"]')];
  const r = all.find((e) => e.getBoundingClientRect().width > 0).getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2] }"""
failed = 0
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    for w, h, mob in ((390, 844, True), (1440, 900, False)):
        c = b.new_context(viewport={'width': w, 'height': h}, is_mobile=mob, has_touch=mob)
        pg = c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:120]))
        if tid != '-':
            pg.goto(f'{base}/?preview_theme_id={tid}', wait_until='domcontentloaded'); pg.wait_for_timeout(1500)
        pg.goto(base + path, wait_until='domcontentloaded', timeout=90000); pg.wait_for_timeout(8000)
        theme = pg.evaluate('window.Shopify && Shopify.theme ? String(Shopify.theme.id) : "no storefront (rate limit or challenge page)"')
        if not theme.isdigit():
            print(w, theme); failed += 1; c.close(); continue
        items = pg.evaluate(ADD); pg.wait_for_timeout(3000)
        idle = pg.evaluate(IDLE)
        pg.evaluate("""() => { window.__t = {}; const d = document.getElementById('cart-drawer'); window.addEventListener('click', () => { __t.start = performance.now() }, true);
          for (const e of ['dialog:after-show', 'dialog:after-hide']) d.addEventListener(e, (x) => { if (x.target === d) (__t[e] = __t[e] || []).push(Math.round(performance.now() - __t.start)) }) }""")
        c.new_cdp_session(pg).send('Emulation.setCPUThrottlingRate', {'rate': 4})
        dead = []
        for i in range(8):
            for act in ('open', 'close'):
                (pg.touchscreen.tap if mob else pg.mouse.click)(*pg.evaluate(BOX, act)); pg.wait_for_timeout(1100)
                if pg.evaluate("document.getElementById('cart-drawer').hasAttribute('open')") != (act == 'open'):
                    dead.append(f'{act} {i}'); pg.evaluate(f"document.getElementById('cart-drawer').{'show' if act == 'open' else 'hide'}()"); pg.wait_for_timeout(1100)
        t = pg.evaluate('__t'); med = lambda k: sorted(t.get(k) or [0])[len(t.get(k) or [0]) // 2]
        hs = pg.evaluate('document.documentElement.scrollWidth > innerWidth + 1')
        ok = not dead and idle < 3 and not hs and items > 0
        failed += not ok
        print('ok  ' if ok else 'FAIL', w, 'theme', theme, 'items', items, 'open', med('dialog:after-show'), 'ms close', med('dialog:after-hide'), 'ms, taps ignored', dead, 'idle changes/s', idle, 'h-scroll', hs, 'js errors', errs)
        c.close()
    b.close()
sys.exit(1 if failed else 0)
