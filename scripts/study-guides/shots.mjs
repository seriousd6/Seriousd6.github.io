#!/usr/bin/env node
// shots.mjs: screenshots of a guide's maps and pages, at phone width, in headless Chrome or Edge (Step 6b lane).
//
// INTENT: map labels clip at the picture's edge or sit on top of each other, and nothing but a look catches it.
//   For every map of a guide this opens the session whose question uses it, scrolls to the map and saves a picture;
//   then the front page, the leader's page and, if given, an old session link (to see the redirect land).
// USE: start the preview (node scripts/study-guides/serve.mjs), then
//      node scripts/study-guides/shots.mjs SLUG [OUTDIR] [BASE] [OLDLINK]
//   e.g. node scripts/study-guides/shots.mjs isaiah shots http://127.0.0.1:8765 '#s-9'
//   Pictures: OUTDIR/SLUG-<map id>.png, SLUG-front.png, SLUG-leader.png, SLUG-old.png. Open and look at each one.
//   It prints "page errors: none" or the script errors the pages threw.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { tidyOnExit } from '../../tools/tidy-on-exit.mjs';

const [SLUG, OUT = 'shots', BASE = 'http://127.0.0.1:8765', OLD] = process.argv.slice(2);
if (!SLUG) { console.log('usage: node scripts/study-guides/shots.mjs SLUG [OUTDIR] [BASE] [OLDLINK]'); process.exit(2); }
const g = JSON.parse(fs.readFileSync(`data/study-guides/${SLUG}.json`, 'utf8'));
fs.mkdirSync(OUT, { recursive: true });

const exe = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  '/usr/bin/google-chrome', '/usr/bin/chromium'].find((p) => fs.existsSync(p));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'sg-shots-'));
let chrome; tidyOnExit(() => ({ chrome, profile: prof }));
chrome = spawn(exe, ['--headless=new', '--disable-gpu', '--no-first-run', `--user-data-dir=${prof}`, '--remote-debugging-port=0', 'about:blank'], { stdio: 'ignore' });
let port = 0;
for (let i = 0; i < 120 && !port; i++) { await sleep(250); try { port = +fs.readFileSync(path.join(prof, 'DevToolsActivePort'), 'utf8').split('\n')[0]; } catch {} }
const page = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((t) => t.type === 'page');
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((r) => { ws.onopen = r; });
let seq = 0;
const waiting = new Map();
const errors = [];
ws.onmessage = (e) => {
  const m = JSON.parse(e.data);
  if (m.id) { waiting.get(m.id)?.(m.result || {}); waiting.delete(m.id); }
  if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description?.slice(0, 300) || m.params.exceptionDetails.text);
};
const send = (method, params = {}) => new Promise((r) => { const id = ++seq; const t = setTimeout(() => r({}), 20000); waiting.set(id, (v) => { clearTimeout(t); r(v); }); ws.send(JSON.stringify({ id, method, params })); });
const ev = async (x) => (await send('Runtime.evaluate', { expression: x, awaitPromise: true, returnByValue: true })).result?.value;
const go = async (u) => { await send('Page.navigate', { url: BASE + u }); await sleep(700); for (let i = 0; i < 60 && !(await ev(`document.readyState==='complete'`)); i++) await sleep(250); await sleep(1500); };
const shot = async (n) => { const s = await send('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(path.join(OUT, n + '.png'), Buffer.from(s.data, 'base64')); console.log('saved', path.join(OUT, n + '.png')); };

try {
  await send('Page.enable'); await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: 390, height: 1100, deviceScaleFactor: 1, mobile: true });
  for (const id of Object.keys(g.maps || {})) {
    const n = g.sessions.findIndex((s) => [...s.look, ...s.think, ...s.live].some((q) => q.map === id)) + 1;
    await go(`/study-guides/${SLUG}/${n}/`);
    await ev(`window.scrollTo(0, document.querySelector('#map-${id}').getBoundingClientRect().top + scrollY - 70)`);
    await sleep(500); await shot(`${SLUG}-${id}`);
  }
  await go(`/study-guides/${SLUG}/`); await shot(`${SLUG}-front`);
  await go(`/study-guides/${SLUG}/leader/`); await shot(`${SLUG}-leader`);
  if (OLD) { await go(`/study-guides/${SLUG}/${OLD}`); await sleep(1000); console.log('old link landed on', await ev('location.pathname')); await shot(`${SLUG}-old`); }
} catch (e) { console.log('FAIL', e); }
console.log('page errors:', errors.length ? errors : 'none');
chrome.kill(); await sleep(1500);
for (let i = 0; i < 10; i++) { try { fs.rmSync(prof, { recursive: true, force: true }); break; } catch { await sleep(500); } }
process.exit(0);
