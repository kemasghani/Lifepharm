// Accordion smoothness on a live product page (D-217): opens and closes each buy-box accordion at CPU 4x and reports frame gaps,
// style recalc and layout time per toggle (Chrome Performance metrics). Desktop 1440 by default, MOBILE=1 for 390.
// Needs puppeteer-core and chrome-launcher: LP_NODE_MODULES=<a node_modules folder that has them>.
// Usage: node accordion-jank.mjs <product url> [label]   SWAP=file.json  [[url regex, old, new], ...] swapped in served CSS/JS (A/B)
import { createRequire } from 'module'; import fs from 'fs';
const require = createRequire(process.env.LP_NODE_MODULES.replace(/\/?$/, '/'));
const puppeteer = require('puppeteer-core'); const chromeLauncher = require('chrome-launcher');
const [, , url, label = 'acc'] = process.argv; const mobile = process.env.MOBILE === '1';
const chrome = await chromeLauncher.launch({ chromeFlags: ['--headless=new', '--no-first-run'] });
const browser = await puppeteer.connect({ browserURL: `http://127.0.0.1:${chrome.port}`, defaultViewport: null });
const page = await browser.newPage();
if (mobile) await page.emulate({ viewport: { width: 390, height: 844, deviceScaleFactor: 2, isMobile: true, hasTouch: true }, userAgent: 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36' });
else await page.setViewport({ width: 1440, height: 900 });
await page.evaluateOnNewDocument(() => { window.__loaf = []; new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__loaf.push({ t: Math.round(e.startTime), d: Math.round(e.duration), style: Math.round(e.styleAndLayoutStart ? e.startTime + e.duration - e.styleAndLayoutStart : 0), scripts: e.scripts.map(s => ({ d: Math.round(s.duration), src: (s.sourceURL || '').replace(/^https?:\/\//, '').replace(/\?.*$/, '').split('/').slice(-1)[0], fn: (s.sourceFunctionName || s.invoker || '').slice(0, 50), fl: Math.round(s.forcedStyleAndLayoutDuration), pos: s.sourceCharPosition })) }); }).observe({ type: 'long-animation-frame', buffered: true }); });
const SW = process.env.SWAP ? JSON.parse(fs.readFileSync(process.env.SWAP, 'utf8')) : [];
if (SW.length) { await page.setRequestInterception(true); page.on('request', async (q) => { const hit = SW.filter(([re]) => new RegExp(re).test(q.url())); if (!hit.length) return q.continue(); let body = await (await fetch(q.url())).text(); let n = 0; for (const [, a, b] of hit) { if (body.includes(a)) { body = body.split(a).join(b); n++; } else console.log('MISS', a.slice(0, 60)); } q.respond({ status: 200, contentType: q.url().includes('.css') ? 'text/css' : 'application/javascript', body }); }); }
if (process.env.JSFILE) { await page.setRequestInterception(true); page.on('request', (q) => { if (/assets\/theme\.js/.test(q.url())) return q.respond({ status: 200, contentType: 'application/javascript', body: fs.readFileSync(process.env.JSFILE, 'utf8') }); if (process.env.CSSFILE && /assets\/lp-premium\.css/.test(q.url())) return q.respond({ status: 200, contentType: 'text/css', body: fs.readFileSync(process.env.CSSFILE, 'utf8') }); q.continue(); }); }
const w = (ms) => new Promise(r => setTimeout(r, ms));
await page.goto(url, { waitUntil: 'load', timeout: 90000 }); await w(3000); await page.mouse.move(5, 5); await page.mouse.down(); await page.mouse.up(); await w(12000);
await page.evaluate(() => document.querySelectorAll('[class*="klaviyo"], .needsclick').forEach(e => e.closest('div[role=dialog]')?.remove()));
if (await page.evaluate(() => document.title).then(t => /moment/i.test(t))) { console.log('challenge page'); process.exit(1); }
const cdp = await page.createCDPSession(); await cdp.send('Performance.enable'); await cdp.send('Emulation.setCPUThrottlingRate', { rate: Number(process.env.CPU || 4) });
const n = await page.evaluate(() => document.querySelectorAll('.shopify-section--main-product details[is="accordion-disclosure"] > summary').length);
const res = [];
for (let i = 0; i < n; i++) for (const act of ['open', 'close']) {
  await page.evaluate((i) => { const s = document.querySelectorAll('.shopify-section--main-product details[is="accordion-disclosure"] > summary')[i]; s.scrollIntoView({ block: 'center' }); }, i); await w(600);
  const t0 = await page.evaluate(() => { window.__g = []; let last = performance.now(); window.__run = true; const loop = (t) => { window.__g.push(Math.round(t - last)); last = t; if (window.__run) requestAnimationFrame(loop); }; requestAnimationFrame(loop); return performance.now(); });
  const m0 = Object.fromEntries((await cdp.send('Performance.getMetrics')).metrics.map(m => [m.name, m.value]));
  await page.evaluate((i) => document.querySelectorAll('.shopify-section--main-product details[is="accordion-disclosure"] > summary')[i].click(), i);
  await w(900);
  const m1 = Object.fromEntries((await cdp.send('Performance.getMetrics')).metrics.map(m => [m.name, m.value]));
  const lay = { layouts: m1.LayoutCount - m0.LayoutCount, layoutMs: Math.round((m1.LayoutDuration - m0.LayoutDuration) * 1000), styleMs: Math.round((m1.RecalcStyleDuration - m0.RecalcStyleDuration) * 1000), scriptMs: Math.round((m1.ScriptDuration - m0.ScriptDuration) * 1000), nodes: m1.Nodes };
  const r = await page.evaluate((t0) => { window.__run = false; const g = window.__g.slice(1); return { name: '', frames: g.length, over20: g.filter(x => x > 20).length, over33: g.filter(x => x > 33).length, worst: Math.max(...g), loaf: window.__loaf.filter(e => e.t >= t0) }; }, t0);
  r.name = await page.evaluate((i) => document.querySelectorAll('.shopify-section--main-product details[is="accordion-disclosure"] > summary')[i].textContent.trim().slice(0, 30), i);
  r.lay = lay; res.push(r);
  console.log(`${act.padEnd(5)} ${r.name.padEnd(30)} frames ${r.frames} >20ms ${r.over20} >33ms ${r.over33} worst ${r.worst}  layouts ${lay.layouts} layout ${lay.layoutMs}ms style ${lay.styleMs}ms script ${lay.scriptMs}ms nodes ${lay.nodes}`);
  if (process.env.FN) for (const e of r.loaf) for (const s of e.scripts) if (s.d > 5) console.log('      ', s.d, 'ms forced', s.fl, s.fn, s.src, s.pos);
}
console.log(`== ${label}: >20ms ${res.reduce((a, r) => a + r.over20, 0)}, >33ms ${res.reduce((a, r) => a + r.over33, 0)} of ${res.reduce((a, r) => a + r.frames, 0)} frames; style/layout in long frames ${res.reduce((a, r) => a + r.loaf.reduce((b, e) => b + e.style, 0), 0)} ms`);
await browser.disconnect(); await chrome.kill();
