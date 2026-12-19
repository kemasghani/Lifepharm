// Scroll smoothness on a live page (D-215): mobile emulation, CPU 4x slower, ten thumb flicks with reading pauses.
// Counts frames slower than 33 ms per flick and names the scripts behind them (Long Animation Frames).
// Needs puppeteer-core and chrome-launcher: installed next to this file, or LP_NODE_MODULES=<a node_modules folder that has them>.
// Usage: node scroll-jank.mjs <url> [label]
//   GAPS=700,700,2500,...  pause after each flick in ms (default: the reading pattern used for D-215)
//   WARM=1                 tap and wait 12 s first, so the apps are already running
//   BLOCK=host,host        block requests to these hosts (one app at a time, to weigh it)
//   INJECT=file.json       [[old, new], ...] swapped in the page's HTML; JSFILE=path serves a local lp-premium.js
//   FN=1                   list each theme script entry with its function and character position
// Runs vary: compare medians of 3 runs, before and after, on the same live page.
import { createRequire } from 'module';
const require = createRequire(process.env.LP_NODE_MODULES ? process.env.LP_NODE_MODULES.replace(/\/?$/, '/') : import.meta.url);
const puppeteer = require('puppeteer-core'); const chromeLauncher = require('chrome-launcher');
const [, , url, label = 'page'] = process.argv;
const chrome = await chromeLauncher.launch({ chromeFlags: ['--headless=new', '--no-first-run'] });
const browser = await puppeteer.connect({ browserURL: `http://127.0.0.1:${chrome.port}`, defaultViewport: null });
const page = await browser.newPage();
await page.emulate({ viewport: { width: 390, height: 844, deviceScaleFactor: 2, isMobile: true, hasTouch: true }, userAgent: 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36' });
await page.evaluateOnNewDocument(() => {
  window.__loaf = [];
  new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__loaf.push({ t: Math.round(e.startTime), d: Math.round(e.duration), block: Math.round(e.blockingDuration), style: Math.round(e.styleAndLayoutStart ? e.startTime + e.duration - e.styleAndLayoutStart : 0), scripts: e.scripts.map(s => ({ d: Math.round(s.duration), src: (s.sourceURL || s.name || '').replace(/^https?:\/\//, '').replace(/\?.*$/, '').slice(0, 90), fn: (s.sourceFunctionName || s.invoker || '').slice(0, 60), fl: Math.round(s.forcedStyleAndLayoutDuration), pos: s.sourceCharPosition })) }); }).observe({ type: 'long-animation-frame', buffered: true });
});
const w = (ms) => new Promise(r => setTimeout(r, ms));
const cdp = await page.createCDPSession();
const block = (process.env.BLOCK || '').split(',').filter(Boolean);
// INJECT: swap code in the page's own HTML (same live page, one change), to compare like with like
const swaps = process.env.INJECT ? JSON.parse((await import('fs')).readFileSync(process.env.INJECT, 'utf8')) : [];
if (swaps.length || block.length || process.env.JSFILE) { await page.setRequestInterception(true); page.on('request', async (q) => {
  if (block.some(h => q.url().includes(h))) return q.abort();
  if (process.env.JSFILE && /assets\/lp-premium\.js/.test(q.url())) return q.respond({ status: 200, contentType: 'application/javascript', body: (await import('fs')).readFileSync(process.env.JSFILE, 'utf8') });
  if (swaps.length && q.isNavigationRequest() && q.resourceType() === 'document' && q.url().startsWith(url.split('?')[0])) {
    const res = await fetch(q.url(), { headers: { 'user-agent': q.headers()['user-agent'] } }); let body = await res.text(); let n = 0;
    for (const [a, b] of swaps) if (body.includes(a)) { body = body.replace(a, b); n++; }
    console.log('swapped', n, 'of', swaps.length);
    return q.respond({ status: 200, contentType: 'text/html; charset=utf-8', body });
  }
  q.continue();
}); }

await page.goto(url, { waitUntil: 'load', timeout: 90000 }); await w(4000);
if (process.env.WARM) { await page.touchscreen.tap(200, 300); await w(12000); } // apps already started: steady state
await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
const t0 = await page.evaluate(() => { window.__gaps = []; let last = performance.now(); const loop = (t) => { window.__gaps.push(Math.round(t - last)); last = t; if (window.__run) requestAnimationFrame(loop); }; window.__run = true; requestAnimationFrame(loop); return Math.round(performance.now()); });
// Five thumb flicks down, pauses between, like reading a page
const GAPS = (process.env.GAPS || '700,700,2500,700,2500,700,700,3000,700,2500').split(',').map(Number); const perFlick = []; for (let i = 0; i < GAPS.length; i++) { const n0 = await page.evaluate(() => window.__gaps.length); await cdp.send('Input.synthesizeScrollGesture', { x: 200, y: 600, yDistance: i % 4 === 3 ? 500 : -700, speed: 1200, gestureSourceType: 'touch' }); await w(GAPS[i]); perFlick.push(await page.evaluate((n0) => window.__gaps.slice(n0).filter(x => x > 33).length, n0)); }
console.log('stuttering frames per flick', JSON.stringify(perFlick));
console.log('apps loaded:', JSON.stringify(await page.evaluate(() => ({ clarity: !!document.querySelector('script[src*="clarity.ms/tag"]'), klaviyo: !!document.querySelector('script[src*="static.klaviyo.com/onsite/js/"]'), gorgias: !!window.GorgiasChat, standIn: !!document.querySelector('.lp-chat-launcher:not([hidden])') }))));
const r = await page.evaluate((t0) => { window.__run = false; const g = window.__gaps.slice(2); return { frames: g.length, over33: g.filter(x => x > 33).length, over50: g.filter(x => x > 50).length, worst: Math.max(...g), loaf: window.__loaf.filter(e => e.t >= t0) }; }, t0);
console.log(`== ${label}: ${r.frames} frames during scroll, ${r.over33} slower than 33 ms (visible stutter), ${r.over50} over 50 ms, worst ${r.worst} ms`);
const agg = new Map();
for (const e of r.loaf) for (const s of e.scripts) { const k = s.src || s.fn; const a = agg.get(k) || { n: 0, ms: 0, fl: 0 }; a.n++; a.ms += s.d; a.fl += s.fl; agg.set(k, a); }
console.log('slow frames:', r.loaf.length, ' total ms:', r.loaf.reduce((a, e) => a + e.d, 0), ' style+layout ms inside them:', r.loaf.reduce((a, e) => a + e.style, 0));
if (process.env.FN) for (const e of r.loaf) for (const s of e.scripts) if (/lifepharm|compiled_assets/.test(s.src)) console.log('    theme:', s.d, 'ms forced', s.fl, s.fn, s.src.split('/').pop(), 'char', s.pos);
for (const [k, a] of [...agg].sort((x, y) => y[1].ms - x[1].ms).slice(0, 12)) console.log(`  ${String(a.ms).padStart(5)} ms in ${a.n} runs, forced layout ${a.fl} ms  ${k}`);
await browser.disconnect(); await chrome.kill();
