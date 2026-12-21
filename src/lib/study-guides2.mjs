// study-guides2.mjs — the second shape of group study guide (Step 6b, 2026-12-21).
//
// INTENT: the group discovers; the guide does not lecture (docs/plans/study-guides-teaching.md). A guide with
//   "shape": 2 in data/study-guides/<slug>.json is drawn as a front page, one page per session (Last time, Start
//   here, Read, Look, Think, Live, Pray, This week), the whole guide on one page for print, and a leader's page that
//   carries the teaching, the notes and what the passage plainly teaches. Maps are the site's own relief picture
//   (cut by tools/make-guide-maps.mjs) with regions, places, lakes and rivers drawn over it here, at build.
// CHANGE? The shape is checked by scripts/check-study-guides.py (check2). The first-shape guides keep
//   src/lib/study-guides.mjs and their own pages.
// VERIFY: /study-guides/john-1-12/ lists twelve sessions; /study-guides/john-1-12/5/ has the map beside question 1;
//   /study-guides/john-1-12/leader/ shows minutes, a note under each question and "What the passage teaches".
import fs from 'node:fs';
import { allGuides } from './study-guides.mjs';

export const shape2 = () => allGuides().filter(g => g.shape === 2);

// The parts of a meeting of about an hour, in order, with minutes; the leader's page shows it.
export const PLAN2 = [
  ['Last time', 5, 'one question on the last session'],
  ['Start here', 5, 'a question from life, before reading'],
  ['Read', 5, 'the passage aloud, then once more quietly'],
  ['Look', 15, 'what the passage says'],
  ['Think', 15, 'what it means'],
  ['Live', 10, 'what to do about it'],
  ['Pray', 5, ''],
];

// The questions of a session, numbered straight through Look, Think and Live.
export function numbered(s) {
  let n = 0;
  return ['look', 'think', 'live'].map(part => ({ part, qs: (s[part] || []).map(q => ({ ...q, n: ++n })) }));
}
export const PART_LABEL = { look: 'Look', think: 'Think', live: 'Live' };
export const PART_SUB = { look: 'What does it say?', think: 'What does it mean?', live: 'How will we live it?' };

// The passage, verse by verse, with its readings: [{ label, verses: [[c, v, text]] }].
const _ch = new Map();
function chapters(book) {
  if (!_ch.has(book)) _ch.set(book, JSON.parse(fs.readFileSync(`./data/bible/BSB/${book}.json`, 'utf8')).chapters || {});
  return _ch.get(book);
}
function span(ref) {
  const m = /^((?:[1-3] )?[A-Za-z ]+?) (\d+):(\d+)-(?:(\d+):)?(\d+)$/.exec(ref.trim());
  if (!m) return null;
  return { book: m[1].toLowerCase().replace(/[^a-z0-9]/g, '').replace(/^psalm$/, 'psalms'), c1: +m[2], v1: +m[3], c2: +(m[4] || m[2]), v2: +m[5] };
}
export function passage(s) {
  const parts = s.readings && s.readings.length ? s.readings : [[s.ref, '']];
  return parts.map(([ref, label]) => {
    const p = span(ref);
    const verses = [];
    if (p) {
      const ch = chapters(p.book);
      for (let c = p.c1; c <= p.c2; c++) {
        for (const [v, t] of Object.entries(ch[c] || {})) {
          if ((c > p.c1 || +v >= p.v1) && (c < p.c2 || +v <= p.v2)) verses.push([c, +v, String(t).replace(/<[^>]+>/g, '').trim()]);
        }
      }
    }
    return { ref, label, verses };
  });
}

// ── Maps ──────────────────────────────────────────────────────────────────────────────────────────────────────────
const WIDTH = 720;
const merc = (lat) => Math.log(Math.tan(Math.PI / 4 + lat * Math.PI / 360));
let _base = null, _coords = null, _regions = null;
function mapData() {
  if (!_base) {
    _base = JSON.parse(fs.readFileSync('./data/maps/base/base.json', 'utf8'));
    _coords = JSON.parse(fs.readFileSync('./data/maps/place-coords.json', 'utf8')).places;
    _regions = JSON.parse(fs.readFileSync('./data/maps/regions.json', 'utf8')).regions;
  }
  return { base: _base, coords: _coords, regions: _regions };
}
// base.json: [lat, lon, dlat, dlon, ...] in ten-thousandths of a degree (as assets/js/base-map.js reads it)
function unpack(q) {
  const out = []; let a = 0, b = 0;
  for (let i = 0; i < q.length; i += 2) { a += q[i]; b += q[i + 1]; out.push([a / 1e4, b / 1e4]); }
  return out;
}

// Everything the page needs to draw one map: the picture, its size, and the shapes and names already projected.
export function mapView(id, m) {
  const { base, coords, regions } = mapData();
  const [[s, w], [n, e]] = m.box;
  const H = Math.round(WIDTH * (merc(n) - merc(s)) / ((e - w) * Math.PI / 180));
  const x = (lon) => +((lon - w) / (e - w) * WIDTH).toFixed(1);
  const y = (lat) => +((merc(n) - merc(lat)) / (merc(n) - merc(s)) * H).toFixed(1);
  const inBox = (pts) => pts.some(([la, lo]) => la >= s - 0.3 && la <= n + 0.3 && lo >= w - 0.3 && lo <= e + 0.3);
  const path = (pts, close) => 'M' + pts.map(([la, lo]) => x(lo) + ' ' + y(la)).join('L') + (close ? 'Z' : '');
  const lakes = base.lakes.map(unpack).filter(inBox).map(p => path(p, true));
  const rivers = base.rivers.map(r => unpack(r[1])).filter(inBox).map(p => path(p, false));
  const coast = base.coast.map(unpack).filter(inBox).map(p => path(p, false));
  // A region is its id, or [id, lat, lon] to place its name where the map has room, or [id, lat, lon, name] to give it
  // a shorter name than the Maps page's (Mesopotamia, not Mesopotamia (Padan-Aram)).
  const areas = (m.regions || []).map(spec => {
    const [rid, nla, nlo, name] = Array.isArray(spec) ? spec : [spec];
    const r = regions.find(z => z.id === rid);
    const per = r && (r.periods.find(p => p.fromYear <= 30 && p.toYear >= 30) || r.periods[0]);
    if (!per) return null;
    const pts = per.coords;
    const cla = pts.reduce((t, p) => t + p[0], 0) / pts.length, clo = pts.reduce((t, p) => t + p[1], 0) / pts.length;
    return { label: name || r.label, color: r.color, d: path(pts, true), lx: x(nlo ?? clo), ly: y(nla ?? cla) };
  }).filter(Boolean);
  const places = (m.places || []).map(([pid, label, side, lat, lon]) => {
    const c = lat != null ? { lat, lon } : coords[pid];
    return c ? { label, side: side || 'right', x: x(c.lon), y: y(c.lat) } : null;
  }).filter(Boolean);
  const labels = (m.labels || []).map(([label, lat, lon, kind]) => ({ label, kind, x: x(lon), y: y(lat) }));
  return { id, title: m.title, caption: m.caption, img: `/data/study-guides/maps/${id}.webp`, w: WIDTH, h: H, lakes, rivers, coast, areas, places, labels };
}
