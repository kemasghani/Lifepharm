// CPU profile of one interaction (CPU 4x slower, mobile): node prof.mjs <url> <selector> [warmSelector]
// Needs puppeteer-core and chrome-launcher: installed next to this file, or LP_NODE_MODULES=<a node_modules folder that has them>.
import { createRequire } from 'module';
const require = createRequire(process.env.LP_NODE_MODULES ? process.env.LP_NODE_MODULES.replace(/\/?$/, '/') : import.meta.url);
const puppeteer = require('puppeteer-core'); const chromeLauncher = require('chrome-launcher');
const [, , url, sel, warm] = process.argv;
const chrome = await chromeLauncher.launch({ chromeFlags: ['--headless=new', '--no-first-run'] });
const browser = await puppeteer.connect({ browserURL: `http://127.0.0.1:${chrome.port}`, defaultViewport: null });
const page = await browser.newPage();
await page.emulate({ viewport: { width: 412, height: 823, deviceScaleFactor: 1.75, isMobile: true, hasTouch: true }, userAgent: 'Mozilla/5.0 (Linux; Android 11; moto g power (2022)) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36' });
const cdp = await page.createCDPSession();
await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
await page.goto(url, { waitUntil: 'load', timeout: 90000 });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
await sleep(3000);
const el = await page.$(sel); await el.evaluate((n) => n.scrollIntoView({ block: 'center' }));
await sleep(9000); // let deferred apps finish so only the interaction is profiled
await cdp.send('Profiler.enable'); await cdp.send('Profiler.setSamplingInterval', { interval: 200 }); await cdp.send('Profiler.start');
await el.tap(); await sleep(1500);
const { profile } = await cdp.send('Profiler.stop');
const byId = new Map(profile.nodes.map((n) => [n.id, n])); const self = new Map();
const dt = profile.timeDeltas; profile.samples.forEach((id, i) => { const n = byId.get(id); const f = n.callFrame; const k = `${f.functionName || '(anon)'} ${f.url.replace(/\?.*/, '').split('/').slice(-1)[0]}:${f.lineNumber}:${f.columnNumber}`; self.set(k, (self.get(k) || 0) + (dt[i] || 0) / 1000); });
const tot = [...self.values()].reduce((a, b) => a + b, 0);
// inclusive per url (excluding idle/program/gc)
console.log('top self time (ms, CPU 4x):');
[...self.entries()].filter(([k]) => !/^\((idle|program)\)/.test(k)).sort((a, b) => b[1] - a[1]).slice(0, 18).forEach(([k, v]) => console.log(v.toFixed(0).padStart(6), k));
// inclusive time for top-level stacks: walk parents
const parent = new Map(); profile.nodes.forEach((n) => (n.children || []).forEach((c) => parent.set(c, n.id)));
const incl = new Map(); profile.samples.forEach((id, i) => { const seen = new Set(); let cur = id; while (cur) { const f = byId.get(cur).callFrame; const k = `${f.functionName || '(anon)'} ${f.url.replace(/\?.*/, '').split('/').slice(-1)[0]}:${f.lineNumber}`; if (!seen.has(k)) { seen.add(k); incl.set(k, (incl.get(k) || 0) + (dt[i] || 0) / 1000); } cur = parent.get(cur); } });
console.log('top inclusive:'); [...incl.entries()].filter(([k]) => !/^\((root|idle|program)\)/.test(k)).sort((a, b) => b[1] - a[1]).slice(0, 25).forEach(([k, v]) => console.log(v.toFixed(0).padStart(6), k));
const callers = new Map(); profile.samples.forEach((id, i) => { const f = byId.get(id).callFrame; if (f.functionName !== "getBoundingClientRect" && f.functionName !== "focus") return; let p = parent.get(id), chain = []; while (p && chain.length < 4) { const c = byId.get(p).callFrame; chain.push(`${c.functionName || "(anon)"} ${c.url.replace(/\?.*/, "").split("/").slice(-1)[0]}:${c.lineNumber}:${c.columnNumber}`); p = parent.get(p); } const k = f.functionName + " <- " + chain.join(" <- "); callers.set(k, (callers.get(k) || 0) + (dt[i] || 0) / 1000); });
console.log("forced layout callers:"); [...callers.entries()].sort((a, b) => b[1] - a[1]).slice(0, 8).forEach(([k, v]) => console.log(v.toFixed(0).padStart(6), k));
const host = new Map(); profile.samples.forEach((id, i) => { let cur = id, h = null; while (cur) { const u = byId.get(cur).callFrame.url; if (u) { h = u.replace(/\?.*/, ''); } cur = parent.get(cur); } h = h || '(browser: layout, style, gc)'; const k = h.replace(/^https?:\/\//, '').replace(/\/[^/]*$/, '/').slice(0, 90) + (h.split('/').pop() || ''); if (/^\((idle|program)\)/.test(byId.get(id).callFrame.functionName)) return; host.set(k, (host.get(k) || 0) + (dt[i] || 0) / 1000); });
console.log('by outermost script:'); [...host.entries()].sort((a, b) => b[1] - a[1]).slice(0, 14).forEach(([k, v]) => console.log(v.toFixed(0).padStart(6), k));
await browser.disconnect(); await chrome.kill();
