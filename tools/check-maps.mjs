// Map background check (docs/agents/maps-engine.md): our relief tiles load at six views from zoom 5 to 14, place
// names appear, and a screenshot of each view is written to tools/out/ for a look.
// usage: node tools/check-pages.mjs --serve 4401 (in another shell), then node tools/check-maps.mjs http://127.0.0.1:4401
import { spawn } from 'node:child_process';
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
import { fileURLToPath } from 'node:url';
const SITE = process.argv[2];
const OUT = path.join(path.dirname(fileURLToPath(import.meta.url)), 'out'); fs.mkdirSync(OUT, { recursive: true });
const exe = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find((p) => fs.existsSync(p));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'kbs-dg-'));
const chrome = spawn(exe, ['--headless=new', '--disable-gpu', '--no-first-run', '--disable-extensions', `--user-data-dir=${profile}`, '--remote-debugging-port=0', 'about:blank'], { stdio: 'ignore' });
let port = 0;
for (let i = 0; i < 120 && !port; i++) { await sleep(250); try { port = Number(fs.readFileSync(path.join(profile, 'DevToolsActivePort'), 'utf8').split('\n')[0]); } catch {} }
const pg = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((t) => t.type === 'page');
const ws = new WebSocket(pg.webSocketDebuggerUrl); await new Promise((r) => { ws.onopen = r; });
let seq = 0; const waiting = new Map(); const errors = [];
ws.onmessage = (e) => { const m = JSON.parse(e.data), p = m.params;
  if (m.id) { waiting.get(m.id)?.(m.result || {}); waiting.delete(m.id); return; }
  if (m.method === 'Runtime.exceptionThrown') errors.push(p.exceptionDetails.exception?.description?.split('\n')[0] || p.exceptionDetails.text);
  if (m.method === 'Runtime.consoleAPICalled' && p.type === 'error') errors.push(p.args.map((a) => a.value || a.description || '').join(' ')); };
const send = (method, params = {}) => new Promise((r) => { const id = ++seq, late = setTimeout(() => { waiting.delete(id); r({}); }, 15000); waiting.set(id, (v) => { clearTimeout(late); r(v); }); ws.send(JSON.stringify({ id, method, params })); });
const run = async (x) => { const r = await send('Runtime.evaluate', { expression: x, awaitPromise: true, returnByValue: true }); return r.exceptionDetails ? 'EXC ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text) : r.result?.value; };
const until = async (x, ms = 20000) => { for (let t = 0; t < ms; t += 250) { if (await run(x)) return true; await sleep(250); } return false; };
await send('Page.enable'); await send('Runtime.enable'); await send('Network.setBypassServiceWorker', { bypass: true });
await send('Page.addScriptToEvaluateOnNewDocument', { source: "try { localStorage.setItem('bsw_onboarded', '1'); } catch (e) {}" });
const out = []; const check = (name, ok, info) => out.push((ok ? 'ok   ' : 'FAIL ') + name + (info ? '  ' + JSON.stringify(info) : ''));
const shot = async (sel, file, width = 1500, theme = null) => {
  await run(`document.querySelectorAll('.bp-diagram__scroll').forEach(e=>{e.style.overflow='visible'})`);
  await send('Emulation.setDeviceMetricsOverride', { width, height: 900, deviceScaleFactor: 1, mobile: width < 700 });
  if (theme) await run(`document.documentElement.setAttribute('data-theme',${JSON.stringify(theme)})`);
  await sleep(400);
  const r = await run(`(()=>{const e=document.querySelector(${JSON.stringify(sel)}); if(!e) return null; e.scrollIntoView(); const b=e.getBoundingClientRect(); return {x:b.left+scrollX,y:b.top+scrollY,w:b.width,h:b.height};})()`);
  if (!r) { check('shot ' + file, false, 'no element'); return; }
  const img = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true, clip: { x: r.x, y: r.y, width: Math.max(r.w, (await run(`(()=>{const e=document.querySelector(${JSON.stringify(sel)}); return Math.max(...[...e.querySelectorAll('svg')].map(v=>v.getBoundingClientRect().right-e.getBoundingClientRect().left), e.getBoundingClientRect().width)})()`))), height: Math.min(r.h, 6000), scale: 1 } });
  fs.writeFileSync(path.join(OUT, file), Buffer.from(img.data, 'base64'));
  if (theme) await run(`document.documentElement.removeAttribute('data-theme')`);
};
const go = async (u) => { await send('Emulation.setDeviceMetricsOverride', { width: 1500, height: 900, deviceScaleFactor: 1, mobile: false }); await send('Page.navigate', { url: SITE + u }); await sleep(800); };






const view = async (name, lat, lon, z, file, w = 1100, h = 760) => {
  await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: false });
  await run(`(()=>{const m=window.__kbsMap; m.invalidateSize(); m.setView([${lat},${lon}],${z},{animate:false});})()`);
  await sleep(2500);
  const info = await run(`(()=>{const c=document.querySelector('.kbs-base-map'); const t=[...c.querySelectorAll('.kbs-tile img')]; return {tiles:t.length, loaded:t.filter(i=>i.complete&&i.naturalWidth).length, names:[...c.querySelectorAll('.kbs-map-place span')].map(s=>s.textContent).filter(t=>/^(Jerusalem|Damascus|Bethlehem|Babylon|Corinth|Rome)$/.test(t)), count:c.querySelectorAll('.kbs-map-place').length}})()`);
  check(name, info && info.loaded > 0, info);
  const r = await run(`(()=>{const b=document.querySelector('.kbs-base-map').getBoundingClientRect(); return {x:b.left+scrollX,y:b.top+scrollY,w:b.width,h:b.height}})()`);
  const img = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true, clip: { x: r.x, y: r.y, width: r.w, height: r.h, scale: 1 } });
  fs.writeFileSync(path.join(OUT, file), Buffer.from(img.data, 'base64'));
};
await send('Page.addScriptToEvaluateOnNewDocument', { source: "(function(){var t=setInterval(function(){if(window.L&&L.Map&&!L.Map.__hooked){L.Map.__hooked=1;L.Map.addInitHook(function(){window.__kbsMap=this;});clearInterval(t);}},5);})();" });
await go('/maps/#holy-land');
check('map ready', await until(`!!window.__kbsMap && !!document.querySelector('.kbs-base-map .kbs-tile img')`, 30000));
await view('world z5', 33, 38, 5, 'map-z5.png');
await view('levant z8', 32.2, 35.5, 8, 'map-z8.png');
await view('jerusalem area z11', 31.8, 35.25, 11, 'map-z11.png');
await view('jerusalem z14', 31.776, 35.234, 14, 'map-z14.png');
await view('babylon z9', 32.5, 44.4, 9, 'map-babylon-z9.png');
await view('corinth z10', 37.9, 22.9, 10, 'map-corinth-z10.png');
// The reader's place pop-up, drawn by our own engine (assets/js/kbs-map.js): no Leaflet on the page, tiles load,
// the place's name stays shown, a neighbour names itself on hover, and drag, zoom and the + button work.
await go('/read/?ref=Luke+2');
check('reader ready', await until(`typeof window.__bswOpenPlacePopup === 'function'`, 30000));
await send('Emulation.setDeviceMetricsOverride', { width: 1100, height: 900, deviceScaleFactor: 1, mobile: false });
await run(`window.__bswOpenPlacePopup('bethlehem'), 1`);
const popReady = await until(`!!document.querySelector('.bsw-placepop .kbs-map .kbs-tile img.leaflet-tile-loaded')`, 20000);
await sleep(1500);
const pop = await run(`(()=>{const c=document.querySelector('.bsw-placepop .kbs-map'); if(!c) return null; const t=[...c.querySelectorAll('.kbs-tile img')];
  return {leaflet: !!window.L, size: [c.clientWidth, c.clientHeight], tiles: t.length, loaded: t.filter(i=>i.complete&&i.naturalWidth).length,
    label: (c.querySelector('.leaflet-tooltip-permanent')||{}).textContent||null, dots: c.querySelectorAll('path.leaflet-interactive').length,
    names: c.querySelectorAll('.kbs-map-place').length, credit: (c.querySelector('.leaflet-control-attribution')||{}).textContent||''}})()`);
check('reader pop-up map', popReady && pop && !pop.leaflet && pop.loaded > 0 && pop.label && pop.dots > 1 && /OpenBible/.test(pop.credit), pop);
const hover = await run(`(()=>{const c=document.querySelector('.bsw-placepop .kbs-map'); const d=[...c.querySelectorAll('path.leaflet-interactive')][0];
  d.dispatchEvent(new MouseEvent('mouseover',{bubbles:true})); const t=[...c.querySelectorAll('.leaflet-tooltip:not(.leaflet-tooltip-permanent)')].map(e=>e.textContent);
  d.dispatchEvent(new MouseEvent('mouseout',{bubbles:true})); return {shown:t, after:c.querySelectorAll('.leaflet-tooltip:not(.leaflet-tooltip-permanent)').length}})()`);
check('neighbour name on hover', hover && hover.shown.length === 1 && hover.after === 0, hover);
const moved = await run(`(async()=>{const c=document.querySelector('.bsw-placepop .kbs-map'), m=c._kbsMap, a=m.getCenter(), z=m.getZoom(), r=c.getBoundingClientRect();
  const ev=(t,x,y,el)=>(el||document).dispatchEvent(new PointerEvent(t,{bubbles:true,clientX:x,clientY:y,pointerId:1,pointerType:'mouse',button:0}));
  ev('pointerdown',r.left+100,r.top+100,c); for(let i=1;i<=5;i++) ev('pointermove',r.left+100+i*20,r.top+100+i*10); ev('pointerup',r.left+200,r.top+150);
  const b=m.getCenter(); c.querySelector('.leaflet-control-zoom-in').click(); await new Promise(r=>setTimeout(r,600));
  return {dragLon: +(a.lng-b.lng).toFixed(4), z0: z, z1: m.getZoom()}})()`);
check('drag and zoom', moved && moved.dragLon > 0 && moved.z1 === moved.z0 + 1, moved);
await sleep(1500);
{ const r = await run(`(()=>{const b=document.querySelector('.bsw-placepop').getBoundingClientRect(); return {x:b.left+scrollX,y:b.top+scrollY,w:b.width,h:b.height}})()`);
  const img = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true, clip: { x: r.x, y: r.y, width: r.w, height: r.h, scale: 1 } });
  fs.writeFileSync(path.join(OUT, 'reader-place.png'), Buffer.from(img.data, 'base64')); }
// Biblepedia: a place article's location map and a region article's map, on our own engine.
const bpMap = async (name, u, sel, file) => {
  if (u) await go(u);
  await send('Emulation.setDeviceMetricsOverride', { width: 1200, height: 900, deviceScaleFactor: 1, mobile: false });
  const ready = await until(`!!document.querySelector('${sel}.kbs-map .kbs-tile img.leaflet-tile-loaded')`, 30000);
  await sleep(1500);
  const info = await run(`(()=>{const c=document.querySelector('${sel}'); if(!c) return null; const t=[...c.querySelectorAll('.kbs-tile img')];
    return {kbs: c.classList.contains('kbs-map'), leaflet: !!window.L, size: [c.clientWidth, c.clientHeight], loaded: t.filter(i=>i.complete&&i.naturalWidth).length,
      dots: c.querySelectorAll('path.leaflet-interactive').length, zoom: c._kbsMap && c._kbsMap.getZoom()}})()`);
  check(name, ready && info && info.kbs && !info.leaflet && info.loaded > 0 && info.dots > 0 && info.size[1] > 100, info);
  const r = await run(`(()=>{const e=document.querySelector('${sel}'); if(!e||!e.clientWidth) return null; e.scrollIntoView({block:'center'}); const b=e.getBoundingClientRect(); return {x:b.left+scrollX,y:b.top+scrollY,w:b.width,h:b.height}})()`);
  if (!r) return info;
  const img = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true, clip: { x: r.x, y: r.y, width: r.w, height: r.h, scale: 1 } });
  if (img.data) fs.writeFileSync(path.join(OUT, file), Buffer.from(img.data, 'base64'));
  return info;
};
await bpMap('biblepedia place map', '/biblepedia/?a=bethlehem', '.bp-loc-map', 'bp-place.png');
const popup = await run(`(()=>{const d=document.querySelector('.bp-loc-map path.leaflet-interactive:last-of-type')||document.querySelector('.bp-loc-map path.leaflet-interactive');
  const b=d.getBoundingClientRect(); d.dispatchEvent(new MouseEvent('click',{bubbles:true,clientX:b.left+b.width/2,clientY:b.top+b.height/2}));
  return (document.querySelector('.bp-loc-map .leaflet-popup-content')||{}).textContent||null})()`);
check('biblepedia place pop-up', !!popup, popup);
await bpMap('biblepedia region map', '/biblepedia/galilee/', '.bp-region-map', 'bp-region.png');
const rhover = await run(`(()=>{const d=document.querySelector('.bp-region-map path.bp-rmap-marker'); if(!d) return null; d.dispatchEvent(new MouseEvent('mouseover',{bubbles:true}));
  const t=(document.querySelector('.bp-region-map .leaflet-tooltip')||{}).textContent||null; d.dispatchEvent(new MouseEvent('mouseout',{bubbles:true})); return t})()`);
check('biblepedia region hover name', !!rhover, rhover);
// Passage Study's "Where & when" map in its Places tab (study-desk.js), on our own engine: Romans 1.
await go('/study/passage/?ref=Romans+1');
await until(`!!document.querySelector('#sd-tab-placetime')`, 30000);
await run(`document.querySelector('#sd-tab-placetime').click(), 1`);
await bpMap('passage study map', null, '.study-map', 'study-map.png');
const sd = await run(`(()=>{const c=document.querySelector('.study-map'); if(!c) return null; const d=[...c.querySelectorAll('path.leaflet-interactive')].pop(); const all=[...c.querySelectorAll('path')];
  d.dispatchEvent(new MouseEvent('mouseover',{bubbles:true})); const t=c.querySelector('.leaflet-tooltip'), tb=t&&t.getBoundingClientRect(), db=d.getBoundingClientRect();
  const out={powers: all.filter(p=>!p.classList.contains('leaflet-interactive')).length, write: !!c.querySelector('.study-write-marker'), label: c.querySelector('.study-power-label')?.textContent||null,
    tip: t&&t.textContent.slice(0,40), tipAbove: !!(tb && tb.bottom <= db.top + 1 && tb.bottom >= db.top - 16)};
  d.dispatchEvent(new MouseEvent('mouseout',{bubbles:true})); return out})()`);
check('passage study map pieces', sd && sd.powers > 0 && sd.write && sd.label && sd.tip && sd.tipAbove, sd);
check('no page errors', !errors.length, errors.slice(0, 5));
console.log(out.join('\n'));
ws.close(); chrome.kill(); process.exit(0);
