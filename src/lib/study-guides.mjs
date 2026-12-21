// study-guides.mjs — the group study guides kept as data (Step 6, 2026-12-20).
//
// INTENT: a guide is written once, as data/study-guides/<slug>.json, and drawn three ways: the guide
//   (/study-guides/<slug>/), its leader's page (/study-guides/<slug>/leader/) and, through study-print.css, paper.
//   Text marks a Bible reference as {Book c:v} or {Book c:v|label}; it becomes a link that opens the verse.
//   Each session's scripture is printed from the Berean Standard Bible here, at build, so it is never retyped.
// CHANGE? The shape is checked by scripts/check-study-guides.py (quotations against the BSB, references, one leader
//   note for each question). The older hand-built guides (ephesians, romans-1-8, …) are separate pages.
// VERIFY: /study-guides/isaiah/ lists thirteen sessions; /study-guides/isaiah/4/ prints Isaiah 8:11-9:7 from the BSB
//   with {references} as links; /study-guides/isaiah/leader/ has an aim and what each passage teaches. (Every guide is in
//   the second shape since 2026-12-21: study-guides2.mjs draws it.)
import fs from 'node:fs';
import path from 'node:path';

const DIR = './data/study-guides';

export function allGuides() {
  if (!fs.existsSync(DIR)) return [];
  return fs.readdirSync(DIR).filter(f => f.endsWith('.json')).sort()
    .map(f => JSON.parse(fs.readFileSync(path.join(DIR, f), 'utf8')));
}

// Leader notes for the guides whose pages are written by hand (src/pages/study-guides/<slug>/): only the
// leader's page is drawn from data, from data/study-guides/leader/<slug>.json.
export function leaderOnlyGuides() {
  const dir = path.join(DIR, 'leader');
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir).filter(f => f.endsWith('.json')).sort()
    .map(f => JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8')));
}

const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
export const readerHref = (r) => `/read/?ref=${encodeURIComponent(r)}`;

// "{John 3:16|3:16}" → a verse link. The text itself is trusted HTML written for the site (<em> and the like).
export function rich(text) {
  return String(text || '').replace(/\{([^}|]+)(?:\|([^}]*))?\}/g, (m, ref, label) =>
    `<a class="ref" data-ref="${esc(ref.trim())}" href="${readerHref(ref.trim())}">${esc((label || ref).trim())}</a>`);
}

// A label for a reference: "John 1:19-2:25" → "John 1:19–2:25".
export const nice = (ref) => String(ref).replace(/-/g, '–');

const _books = new Map();
export function bsbText(ref) {
  const m = /^((?:[1-3] )?[A-Za-z ]+?) (\d+):(\d+)(?:-(\d+))?$/.exec(String(ref).trim());
  if (!m) return null;
  const id = m[1].toLowerCase().replace(/[^a-z0-9]/g, '').replace(/^psalm$/, 'psalms');
  if (!_books.has(id)) {
    const p = path.resolve('./data/bible/BSB', `${id}.json`);
    _books.set(id, fs.existsSync(p) ? JSON.parse(fs.readFileSync(p, 'utf8')).chapters || {} : null);
  }
  const ch = (_books.get(id) || {})[m[2]];
  if (!ch) return null;
  const out = [];
  for (let v = +m[3]; v <= +(m[4] || m[3]); v++) if (ch[v]) out.push(String(ch[v]).replace(/<[^>]+>/g, '').trim());
  return out.length ? out.join(' ') : null;
}

// One meeting of about an hour and a quarter; the leader's page shows it once.
export const PLAN = [
  ['Welcome and the opening question', 10],
  ['Read the passage aloud', 10],
  ['The teaching, in your own words', 10],
  ['The questions', 35],
  ['Close and pray', 10],
];
