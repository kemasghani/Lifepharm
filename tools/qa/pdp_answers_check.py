"""Check of the answers in the Stamped Questions tab (D-161) and of the removed keyword chips, at 390 and 1440. Read-only.
Every answer starts closed, opens in steps and closes again; LifePharm answers carry the mark and show no raw Markdown;
answers by anybody else carry no mark; keyboard works; nothing in a closed answer can be focused.

Usage: uv run --no-project --with playwright python tools/qa/pdp_answers_check.py <outdir> <base_url> <handle> [--local] [--theme <id>]
       --local serves this checkout's lp-premium.js, lp-premium.css and lp-mark.webp in place of the store's copies."""
import asyncio, json, os, sys
from playwright.async_api import async_playwright

args = sys.argv[1:]; LOCAL = '--local' in args
if LOCAL: args.remove('--local')
THEME = None
if '--theme' in args: i = args.index('--theme'); THEME = args[i + 1]; del args[i:i + 2]
OUT, BASE, HANDLE = args; TAG = BASE.split('//')[1].split('.')[0]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets')
LAUNCH = {'executable_path': os.environ['LP_CHROME']} if os.environ.get('LP_CHROME') else {'channel': 'chrome'}
TYPES = {'lp-premium.js': 'application/javascript', 'lp-premium.css': 'text/css', 'lp-mark.webp': 'image/webp'}
Q = "#stamped-main-widget .stamped-questions "
STATE = r"""() => { const r = [...document.querySelectorAll('#stamped-main-widget .stamped-questions .stamped-review-reply')];
  const rowsOf = (s) => new Set([...document.querySelectorAll(s)].filter(e => e.getClientRects().length).map(e => Math.round(e.getBoundingClientRect().top))).size;
  return { pageRows: rowsOf('#stamped-pagination-question a'), answers: r.length, rows: r.filter(e => e.querySelector('.lp-reply__toggle')).length, open: r.filter(e => e.querySelector('[aria-expanded="true"]')).length,
    visibleText: r.filter(e => e.querySelector('.lp-reply__panel')?.getBoundingClientRect().height > 1).length,
    markOnOthers: r.filter(e => !/^lifepharm\b/i.test(e.querySelector('[data-author]')?.dataset.author || '') && e.querySelector('.lp-reply__avatar--brand')).length,
    noMarkOnOwn: r.filter(e => /^lifepharm\b/i.test(e.querySelector('[data-author]')?.dataset.author || '') && !e.querySelector('.lp-reply__avatar--brand')).length,
    markdown: r.filter(e => e.querySelector('.lp-reply__avatar--brand') && /\*\*|\]\(|\\(\n|$)|target=|&lt;/.test(e.querySelector('.stamped-review-reply-body').innerText)).length,
    chips: [...document.querySelectorAll('.stamped-filters-wrapper')].filter(e => e.getClientRects().length).length, hscroll: document.documentElement.scrollWidth > innerWidth } }"""

async def main():
    os.makedirs(OUT, exist_ok=True); ok = True
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, **LAUNCH)
        for name, vp in (('390', {'width': 390, 'height': 844}), ('1440', {'width': 1440, 'height': 900})):
            ctx = await browser.new_context(viewport=vp, device_scale_factor=2); page = await ctx.new_page(); errors = []; missing = []
            page.on('pageerror', lambda e: errors.append(str(e)[:140]) if 'lp-premium' in (e.stack or '') else None)
            page.on('response', lambda r: missing.append(r.url) if 'lp-mark' in r.url and r.status != 200 else None)
            if LOCAL:
                async def swap(route):
                    f = route.request.url.split('?')[0].rsplit('/', 1)[1]; await route.fulfill(path=os.path.join(ROOT, f), content_type=TYPES[f])
                for f in TYPES: await page.route(f'**/assets/{f}*', swap)
            await page.route('**/*klaviyo.com/**', lambda r: r.abort())  # the email pop-up covers the page and takes the click
            if THEME: await page.goto(f'{BASE}/?preview_theme_id={THEME}', wait_until='domcontentloaded')
            await page.goto(f'{BASE}/products/{HANDLE}', wait_until='domcontentloaded'); await page.wait_for_timeout(3000)
            await page.evaluate("document.querySelector('#stamped-main-widget')?.scrollIntoView()")
            try: await page.wait_for_selector('#stamped-main-widget .stamped-tabs li[data-type="questions"]', timeout=20000)
            except Exception: ok = False; print('FAIL', name, 'no Questions tab:', await page.title()); await ctx.close(); continue
            await page.wait_for_timeout(1500); await page.screenshot(path=os.path.join(OUT, f'{TAG}-reviews-{name}.png'))
            await page.locator('#stamped-main-widget .stamped-tabs li[data-type="questions"]').click(); await page.wait_for_timeout(1500)
            start = await page.evaluate(STATE)
            await page.evaluate("scrollTo({ top: document.querySelector('#stamped-questions-filter').getBoundingClientRect().top + scrollY - 110, behavior: 'instant' })"); await page.wait_for_timeout(900)
            await page.screenshot(path=os.path.join(OUT, f'{TAG}-answers-closed-{name}.png'))
            toggle = page.locator(Q + '.lp-reply__toggle').first
            frames = await toggle.evaluate("""(b) => new Promise(done => { const p = b.parentElement.querySelector('.lp-reply__panel'), h = []; b.click(); const t = performance.now();
                const f = () => { h.push(Math.round(p.getBoundingClientRect().height)); performance.now() - t < 800 ? requestAnimationFrame(f) : done(h.filter((v, i) => !i || v !== h[i - 1])) }; f(); })""")
            opened = await page.evaluate(STATE); label = await toggle.inner_text()
            await page.wait_for_timeout(300); await page.screenshot(path=os.path.join(OUT, f'{TAG}-answers-open-{name}.png'))
            await toggle.focus(); await page.keyboard.press('Enter'); await page.wait_for_timeout(800); closed = await page.evaluate(STATE)
            await page.keyboard.press('Tab'); leaked = await page.evaluate("() => !!document.activeElement.closest('.lp-reply__panel')")
            nxt = page.locator('#stamped-pagination-question li.next a, #stamped-pagination-question .next a').first; second = None
            if await nxt.count(): await nxt.click(); await page.wait_for_timeout(2500); second = await page.evaluate(STATE)
            good = start['answers'] > 0 and all(s['rows'] == s['answers'] and not (s['markOnOthers'] or s['noMarkOnOwn'] or s['markdown'] or s['chips'] or s['hscroll']) for s in (start, opened, closed, *([second] if second else [])))
            good = good and start['visibleText'] == 0 and opened['open'] == 1 and closed['visibleText'] == 0 and 'Hide' in label and len(frames) > 3  # a jump would be 2; headless Chrome drops frames at 2880px wide
            good = good and not leaked and not errors and not missing
            good = good and start['pageRows'] <= 1 and (not second or second['pageRows'] == 1)
            ok = ok and good
            print('PASS' if good else 'FAIL', json.dumps({'viewport': name, 'start': start, 'opened': opened['open'], 'steps': len(frames), 'to': frames[-1], 'closed': closed['visibleText'], 'tab leak': leaked, 'page 2': second and [second['rows'], second['answers'], second['markdown']], 'errors': errors, 'mark': missing}))
            await ctx.close()
        await browser.close()
    print('RESULT', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)

asyncio.run(main())
