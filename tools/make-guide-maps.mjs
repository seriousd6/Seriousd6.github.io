#!/usr/bin/env node
// make-guide-maps.mjs — the relief picture under each study-guide map (Step 6b, 2026-12-21).
//
// INTENT: a guide in the second shape (data/study-guides/<slug>.json, "maps") names a box of latitude and longitude;
//   this cuts that box out of the site's own Levant relief sheet (data/maps/base/levant.webp, the Maps page's) and
//   writes data/study-guides/maps/<map id>.webp, a small picture a phone can load. Regions and places are drawn over it
//   at build by src/lib/study-guides.mjs (mapView), with the same projection.
// CHANGE? A map may name another sheet of base.json ("sheet"). Each sheet is placed like the Maps page places it (Leaflet: linear in Web Mercator between its bounds, in
//   data/maps/base/base.json). If a box changes, run this again and commit the picture.
// VERIFY: node tools/make-guide-maps.mjs; open /study-guides/john-1-12/5/: Sychar sits at the foot of Mount Gerizim,
//   the Sea of Galilee's label sits on the lake.
import fs from 'node:fs';
import path from 'node:path';
import sharp from 'sharp';

const WIDTH = 720;
const base = JSON.parse(fs.readFileSync('data/maps/base/base.json', 'utf8'));
const merc = (lat) => Math.log(Math.tan(Math.PI / 4 + lat * Math.PI / 360));

fs.mkdirSync('data/study-guides/maps', { recursive: true });
let n = 0;
for (const f of fs.readdirSync('data/study-guides').filter(f => f.endsWith('.json'))) {
  const g = JSON.parse(fs.readFileSync(path.join('data/study-guides', f), 'utf8'));
  for (const [id, m] of Object.entries(g.maps || {})) {
    // a map may name the sheet it is cut from ("sheet": "jerusalem.webp"); the default is the Levant
    const sheet = base.sheets.find(x => x.file === (m.sheet || 'levant.webp'));
    const [[s0, w0], [n0, e0]] = sheet.bounds;
    const src = path.join('data/maps/base', sheet.file);
    const { width: W, height: H } = await sharp(src).metadata();
    const px = (lon) => (lon - w0) / (e0 - w0) * W;
    const py = (lat) => (merc(n0) - merc(lat)) / (merc(n0) - merc(s0)) * H;
    const [[s, w], [nn, e]] = m.box;
    const left = Math.round(px(w)), top = Math.round(py(nn));
    const cw = Math.round(px(e)) - left, ch = Math.round(py(s)) - top;
    const out = path.join('data/study-guides/maps', id + '.webp');
    await sharp(src).extract({ left, top, width: cw, height: ch }).resize({ width: Math.min(WIDTH, cw * 2) }).webp({ quality: 72 }).toFile(out);
    console.log(`${out}: ${cw}×${ch} of the sheet, ${(fs.statSync(out).size / 1024).toFixed(0)} KB`);
    n++;
  }
}
console.log(`${n} map pictures`);
