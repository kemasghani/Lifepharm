// INP per interaction on a live page: mobile emulation, CPU 4x slower, Event Timing + Long Animation Frames.
// Needs puppeteer-core and chrome-launcher: installed next to this file, or LP_NODE_MODULES=<a node_modules folder that has them>.
// Usage: node inp.mjs <home|pdp> <run> [baseUrl]
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire(process.env.LP_NODE_MODULES ? process.env.LP_NODE_MODULES.replace(/\/?$/, '/') : import.meta.url);
const puppeteer = require('puppeteer-core');
const chromeLauncher = require('chrome-launcher');

const [, , which = 'home', run = '1', base = 'https://shop.lifepharm.com'] = process.argv;
const url = which === 'home' ? base + '/' : base + '/products/laminine';

const observer = () => {
  const d = (el) => (el && el.tagName ? el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.') : '') : null);
  window.__ev = []; window.__loaf = [];
  new PerformanceObserver((l) => { for (const e of l.getEntries()) if (e.interactionId) window.__ev.push({ name: e.name, id: e.interactionId, start: e.startTime, dur: e.duration, input: e.processingStart - e.startTime, proc: e.processingEnd - e.processingStart, pres: e.startTime + e.duration - e.processingEnd, target: d(e.target) }); })
    .observe({ type: 'event', durationThreshold: 16, buffered: true });
  new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__loaf.push({ start: e.startTime, dur: e.duration, blocking: e.blockingDuration, scripts: e.scripts.map((s) => ({ src: s.sourceURL, fn: s.sourceFunctionName, inv: s.invoker, type: s.invokerType, dur: s.duration, start: s.startTime })) }); })
    .observe({ type: 'long-animation-frame', buffered: true });
};

const chrome = await chromeLauncher.launch({ chromeFlags: ['--headless=new', '--no-first-run', '--window-size=412,823'] });
const browser = await puppeteer.connect({ browserURL: `http://127.0.0.1:${chrome.port}`, defaultViewport: null });
const page = await browser.newPage();
await page.emulate({ viewport: { width: 412, height: 823, deviceScaleFactor: 1.75, isMobile: true, hasTouch: true }, userAgent: 'Mozilla/5.0 (Linux; Android 11; moto g power (2022)) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36' });
const cdp = await page.createCDPSession();
await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
if (process.env.BLOCK) { await cdp.send('Network.enable'); await cdp.send('Network.setBlockedURLs', { urls: process.env.BLOCK.split(',') }); }
await page.evaluateOnNewDocument(observer);
await page.goto(url + (url.includes('?') ? '&' : '?') + 'inp=' + Date.now() + (process.env.PREVIEW ? '&preview_theme_id=' + process.env.PREVIEW : ''), { waitUntil: 'load', timeout: 90000 });
await new Promise((r) => setTimeout(r, 4000));

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const steps = [];
const mark = async (label, fn, settle = 1500) => {
  const t = await page.evaluate(() => performance.now());
  let ok = true;
  try { await fn(); } catch (e) { ok = 'ERR ' + e.message.slice(0, 80); }
  await sleep(settle);
  steps.push({ label, t, ok });
};
const tapSel = async (sel) => { const el = await page.$(sel); if (!el) throw new Error('no ' + sel); await el.evaluate((n) => n.scrollIntoView({ block: 'center' })); await sleep(400); await el.tap(); };
const tapText = async (sel, re) => {
  const handles = await page.$$(sel);
  for (const h of handles) { const ok = await h.evaluate((n, r) => new RegExp(r, 'i').test(n.textContent) && n.offsetParent !== null, re); if (ok) { await h.evaluate((n) => n.scrollIntoView({ block: 'center' })); await sleep(400); await h.tap(); return; } }
  throw new Error('no text ' + re);
};

if (which === 'home') {
  await mark('1st tap: product tab (starts deferred apps)', () => tapSel('.lp-pt__tab[data-lp-tab="skin-regeneration"]'), 600);
  await mark('2nd tap 0.6 s later: product tab', () => tapSel('.lp-pt__tab[data-lp-tab="all"]'), 3000);
  await page.evaluate(() => window.scrollTo(0, 0)); await sleep(800);
  await mark('menu open', () => tapSel('[data-lp-menu-toggle]'));
  await mark('menu category', () => tapSel('.lp-menu__cat[data-lp-menu-open="cat-1"]'));
  await mark('menu close (Escape)', () => page.keyboard.press('Escape'));
  await mark('language button', () => tapSel('[aria-controls="lp-lang-mobile-dialog"]'));
  await mark('language close (Escape)', () => page.keyboard.press('Escape'));
} else {
  await mark('1st tap: size card 120 (starts deferred apps)', () => tapSel('label.lp-vcard[for^="option-value-2"]'), 600);
  await mark('2nd tap 0.6 s later: size card 30', () => tapSel('label.lp-vcard[for^="option-value-1"]'), 3000);
  await mark('one-time purchase', () => tapText('label, button, [role=radio], div[class*=option]', '^\\s*One-Time Purchase'));
  await mark('subscribe & save', () => tapText('label, button, [role=radio], div[class*=option]', '^\\s*Subscribe'));
  await mark('add to cart (opens drawer)', () => tapText('button[type=submit]', 'add to cart'), 4000);
  await mark('cart close (Escape)', () => page.keyboard.press('Escape'));
  await mark('timeline toggle', () => tapSel('[data-lp-tl-toggle]'));
}

const data = await page.evaluate(() => ({ ev: window.__ev, loaf: window.__loaf, theme: window.Shopify && Shopify.theme && Shopify.theme.id }));
const out = steps.map((s, i) => {
  const end = i + 1 < steps.length ? steps[i + 1].t : Infinity;
  const ev = data.ev.filter((e) => e.start >= s.t && e.start < end);
  const worst = ev.sort((a, b) => b.dur - a.dur)[0] || null;
  let scripts = [];
  if (worst) {
    const lo = worst.start, hi = worst.start + worst.dur;
    for (const f of data.loaf) if (f.start < hi && f.start + f.dur > lo - 50) for (const sc of f.scripts) scripts.push(sc);
    scripts = scripts.sort((a, b) => b.dur - a.dur).slice(0, 5).map((x) => ({ dur: Math.round(x.dur), type: x.type, inv: (x.inv || '').slice(0, 60), src: (x.src || '').replace(/\?.*/, '').slice(-70), fn: x.fn }));
  }
  return { label: s.label, ok: s.ok, inp: worst ? Math.round(worst.dur) : 0, parts: worst ? [Math.round(worst.input), Math.round(worst.proc), Math.round(worst.pres)] : null, event: worst && worst.name, target: worst && worst.target, scripts };
});
fs.writeFileSync(`${process.env.TAG || ''}${which}_${run}.json`, JSON.stringify({ url, theme: data.theme, out }, null, 1));
for (const o of out) console.log(String(o.inp).padStart(5), 'ms', o.label, o.ok === true ? '' : o.ok, o.parts ? `[input ${o.parts[0]} / handlers ${o.parts[1]} / paint ${o.parts[2]}]` : '');
await browser.disconnect(); await chrome.kill();
