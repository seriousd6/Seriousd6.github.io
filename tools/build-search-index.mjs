/* build-search-index.mjs — the files the search reads: verses (below), and then how well known each verse is,
 * the commentary sections, and the Greek and Hebrew words (second half of this file; assets/js/search-index.js
 * says what each file holds).
 *
 * The runtime verse search used to fetch all 66 books of the current version
 * (several MB) and scan linearly on every query — fine on broadband, sluggish
 * on phones. This emits a compact token → verse-id index for the DEFAULT
 * version (BSB), chunked by the token's first two letters so a query downloads
 * a few small files instead of the whole Bible. Non-indexed versions keep the
 * legacy book-loop scan (search.js falls back automatically).
 *
 * Output: dist/assets/search-index/BSB/<two letters | letter + "_" | 0>.json (pieceOf() below; one for every
 *   two letters, empty when no word begins so, so a search never asks for a file that is not there)
 *   { "v": 1, "version": "BSB", "tokens": { "love": [id, Δ, Δ, …], … } }
 *   dist/assets/search-index/BSB/spell-<a-z|0>.json  { "v": 1, "n": { word: verses } }: every word, for the
 *   spelling check (a slip may be in the second letter, so it reads all the words of the first)
 *   dist/assets/search-index/text/<book id>/<chapter>.json  { verse: text }: the verses shown, a chapter at a
 *   time, so a first search does not download whole books (search.js reads the book when it is already stored)
 * Verse ids are (bookIdx << 16) | (ch << 8) | v — bookIdx in data/bible/
 * books.json order (the same order core.js bookOrder uses) — delta-encoded
 * ascending. Decoder: assets/js/search-index.js. Keep the two in sync.
 *
 * Run via npm run build (imported at the end of tools/build-assets.mjs).
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { verseData } from '../src/lib/verse-weight.mjs';
import { stemWord, wordsOf, fold } from '../assets/js/search-index.js';
import { STOP, TRANSLIT } from '../assets/js/search-words.js';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DIST = path.join(ROOT, 'dist');
const VERSION = 'BSB';

const books = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/bible/books.json'), 'utf8'));

const postings = new Map();   // token → number[] (ascending verse ids; per-token dedupe)

books.forEach((book, bookIdx) => {
  const file = path.join(ROOT, 'data/bible', VERSION, `${book.id}.json`);
  if (!fs.existsSync(file)) return;
  const data = JSON.parse(fs.readFileSync(file, 'utf8'));
  const chapters = data.chapters || {};
  for (const ch of Object.keys(chapters)) {
    for (const v of Object.keys(chapters[ch])) {
      const id = (bookIdx << 16) | (parseInt(ch, 10) << 8) | parseInt(v, 10);
      const text = String(chapters[ch][v])
        .replace(/<[^>]+>/g, ' ')
        .toLowerCase()
        .replace(/[‘’]/g, "'");
      const seen = new Set();
      for (const raw of text.split(/[^a-z']+/)) {
        const tok = raw.replace(/^'+|'+$/g, '');
        if (tok.length < 2 || seen.has(tok)) continue;
        seen.add(tok);
        let list = postings.get(tok);
        if (!list) postings.set(tok, (list = []));
        list.push(id);   // books/chapters/verses iterate in ascending order
      }
    }
  }
});

// Chunk by the first two letters (keep pieceOf in step with assets/js/search-index.js); delta-encode each posting list.
const pieceOf = (w) => /^[a-z]{2}/.test(w) ? w.slice(0, 2) : /^[a-z]/.test(w) ? w[0] + '_' : '0';
const chunks = new Map(), spell = new Map();
for (const [tok, ids] of postings) {
  const key = pieceOf(tok), first = /^[a-z]/.test(tok) ? tok[0] : '0';
  if (!spell.has(first)) spell.set(first, {});
  spell.get(first)[tok] = ids.length;
  let chunk = chunks.get(key);
  if (!chunk) chunks.set(key, (chunk = {}));
  const deltas = new Array(ids.length);
  let prev = 0;
  for (let i = 0; i < ids.length; i++) { deltas[i] = ids[i] - prev; prev = ids[i]; }
  chunk[tok] = deltas;
}

const outDir = path.join(DIST, 'assets/search-index', VERSION);
fs.rmSync(outDir, { recursive: true, force: true });
fs.mkdirSync(outDir, { recursive: true });
let total = 0, largest = 0;
const letters = 'abcdefghijklmnopqrstuvwxyz'.split('');
for (const a of letters) for (const b of [...letters, '_']) if (!chunks.has(a + b)) chunks.set(a + b, {});
if (!chunks.has('0')) chunks.set('0', {});
for (const [key, tokens] of chunks) {
  const json = JSON.stringify({ v: 1, version: VERSION, tokens });
  fs.writeFileSync(path.join(outDir, `${key}.json`), json);
  total += json.length; largest = Math.max(largest, json.length);
}
for (const [first, n] of spell) fs.writeFileSync(path.join(outDir, `spell-${first}.json`), JSON.stringify({ v: 1, n }));
console.log(`[search-index] ${VERSION}: ${postings.size} tokens, ${chunks.size} pieces (largest ${Math.round(largest / 1024)} KB), ${(total / 1024 / 1024).toFixed(1)} MB raw`);

// The verses' text a chapter at a time.
const textDir = path.join(DIST, 'assets/search-index/text');
fs.rmSync(textDir, { recursive: true, force: true });
let chFiles = 0;
for (const book of books) {
  const file = path.join(ROOT, 'data/bible', VERSION, `${book.id}.json`);
  if (!fs.existsSync(file)) continue;
  const chapters = JSON.parse(fs.readFileSync(file, 'utf8')).chapters || {};
  fs.mkdirSync(path.join(textDir, book.id), { recursive: true });
  for (const ch of Object.keys(chapters)) { fs.writeFileSync(path.join(textDir, book.id, `${ch}.json`), JSON.stringify(chapters[ch])); chFiles++; }
}
console.log(`[search-index] ${VERSION} text: ${chFiles} chapter files`);

/* ── How well known each verse is ──────────────────────────── */
const base = path.join(DIST, 'assets/search-index');
const write = (name, data) => { const j = JSON.stringify(data); fs.mkdirSync(path.dirname(path.join(base, name)), { recursive: true }); fs.writeFileSync(path.join(base, name), j); return j.length; };
const vd = verseData();
const fameOf = (ref) => vd.fame[vd.num.get(ref)] || 0;
write('fame.json', books.map((b) => {
  const ch = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/bible', VERSION, `${b.id}.json`), 'utf8')).chapters;
  return Object.keys(ch).map((c) => { const last = Math.max(...Object.keys(ch[c]).map(Number)); let s = '';
    for (let v = 1; v <= last; v++) s += Math.round(fameOf(`${b.name} ${c}:${v}`) * 35).toString(36); return s; });
}));

/* ── Passage headings, and the names people know passages by ─ */
// Cut by the stems of their words, so a search reads only its own stems' pieces: heads/<pieceOf(stem)>.json =
// { r: { heading number: [title, bookIdx, chapter, from, to, name?] }, s: { stem: [heading numbers] } }. words.json
// lists the pieces (`heads`). The stems are found as the reader's side finds them (findAnswers in search-index.js).
const headPieces = [];
{
  const at = new Map(books.map((b, i) => [b.id, i])), byName = new Map(books.map((b, i) => [b.name, i]));
  const J = (f) => JSON.parse(fs.readFileSync(path.join(ROOT, 'data', f), 'utf8'));
  const heads = J('sections-index.json').sections.filter((s) => at.has(s.book) && s.startV).map((s) => [s.title, at.get(s.book), s.ch, s.startV, s.endV]);
  for (const [known, a] of Object.entries(J('sections-aliases.json').aliases)) for (const ref of a.refs) {
    const m = /^(.+?) (\d+)(?::(\d+)(?:-(\d+))?)?/.exec(ref); if (!m || !byName.has(m[1])) continue;
    heads.push([a.title, byName.get(m[1]), +m[2], +(m[3] || 1), +(m[4] || m[3] || 0), known]);
  }
  const byPiece = new Map();
  heads.forEach((r, i) => {
    const st = new Set();
    for (const n of [r[0], r[5]]) if (n) for (const w of wordsOf(n)) if (!STOP.has(w)) st.add(stemWord(w));
    for (const s of st) {
      const p = pieceOf(s); if (!byPiece.has(p)) byPiece.set(p, { r: {}, s: {} });
      const d = byPiece.get(p); d.r[i] = r; (d.s[s] ||= []).push(i);
    }
  });
  let hBytes = 0, hBig = 0;
  for (const [p, d] of byPiece) { const n = write(`heads/${p}.json`, d); hBytes += n; hBig = Math.max(hBig, n); headPieces.push(p); }
  headPieces.sort();
  console.log(`[search-index] headings: ${heads.length} in ${byPiece.size} pieces, ${(hBytes / 1024).toFixed(0)} KB, largest ${(hBig / 1024).toFixed(1)} KB`);
}

/* ── Biblepedia articles, by every name they answer to ───────
 * t: canonical id → title. n: every other name (alias, merged synonym, redirect id) as a slug →
 * [target, name as written], where target is the canonical id, with "#section" for a name that
 * points into an umbrella article. A slug that is a canonical id, or the slug of its own title,
 * needs no n entry.
 * Cut by the name's first two letters ("__" for any other start): articles/<aa>.json = { t, n } for the names beginning
 * so, with the titles their n entries point to; words.json lists the pieces (`articles`). The Search page reads only the
 * pieces of the names it looks up (_loadArticles in assets/js/search.js). */
const articlePieces = [];
{
  const idx = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/biblepedia/index.json'), 'utf8'));
  const byId = new Map(idx.map((e) => [e.id, e]));
  const slug = (x) => String(x).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[’']/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  const t = {}, n = {};
  for (const e of idx) if (e.has_article && !e.redirect) t[e.id] = e.term;
  const canon = (e) => {
    let anchor = '';
    for (let hop = 0; hop < 6 && e && e.redirect && byId.has(e.redirect); hop++) { if (e.anchor) anchor = e.anchor; e = byId.get(e.redirect); }
    return e && t[e.id] ? e.id + (anchor ? '#' + anchor : '') : null;
  };
  const add = (name, target) => {
    const k = slug(name);
    if (!k || k === target || t[k] || n[k] || slug(t[target] || '') === k) return;
    n[k] = [target, String(name)];
  };
  for (const id of Object.keys(t)) { const k = slug(t[id]); if (k && k !== id && !t[k] && !n[k]) n[k] = [id, t[id]]; }
  for (const e of idx) if (t[e.id]) (e.aliases || []).forEach((a) => add(a, e.id));
  for (const e of idx) if (e.redirect) { const c = canon(e); if (c) { add(e.term, c); add(e.id, c); } }
  const pieceOfA = (k) => /^[a-z0-9]{2}/.test(k) ? k.slice(0, 2) : '__', parts = new Map();
  const part = (k) => { const p = pieceOfA(k); if (!parts.has(p)) parts.set(p, { t: {}, n: {} }); return parts.get(p); };
  for (const [k, v] of Object.entries(t)) part(k).t[k] = v;
  for (const [k, v] of Object.entries(n)) { const d = part(k), id = v[0].split('#')[0]; d.n[k] = v; if (t[id]) d.t[id] = t[id]; }
  fs.rmSync(path.join(base, 'articles'), { recursive: true, force: true });
  let kb = 0;
  for (const [p, d] of parts) { kb += write(`articles/${p}.json`, d) / 1024; articlePieces.push(p); }
  articlePieces.sort();
  console.log(`[search-index] articles: ${Object.keys(t).length} titles, ${Object.keys(n).length} other names, ${parts.size} pieces, ${kb.toFixed(0)} KB`);
}

/* ── Commentary sections ───────────────────────────────────────
 * Two bodies of text: the site's own commentary (data/synthesis) and the digest of the historical commentators
 * (data/commentary/cow-synthesis). The commentators' full text is 296 MB and is not indexed; the digest covers the same
 * sections and names the voices. A section is scored for each stem once, here (BM25), as a digit from 1 to 9. */
const sections = [], bags = [];
const plain = (h) => String(h || '').replace(/<[^>]+>/g, ' ').replace(/&[a-z]+;|&#\d+;/g, ' ');
books.forEach((book, b) => {
  for (const [kind, dir] of [['s', 'data/synthesis'], ['c', 'data/commentary/cow-synthesis']]) {
    for (let c = 1; c <= book.chapters; c++) {
      const f = path.join(ROOT, dir, book.id, `${c}.json`);
      if (!fs.existsSync(f)) continue;
      const d = JSON.parse(fs.readFileSync(f, 'utf8')), keys = Object.keys(d).map(Number).filter(Boolean).sort((x, y) => x - y);
      keys.forEach((v, i) => {
        const e = d[v], own = typeof e === 'object';
        const m = own && /^(\d+)(?:\D+(\d+))?/.exec(e.range || '');
        const end = m ? +(m[2] || m[1]) : keys[i + 1] ? keys[i + 1] - 1 : vd.num.has(`${book.name} ${c}:${v}`) ? lastVerse(book.name, c, v) : v;
        sections.push(own ? [kind, b, c, v, end, e.pericope_label || ''] : [kind, b, c, v, end]);
        const bag = new Map(), add = (t, w) => { for (const x of wordsOf(plain(t))) { if (x.length < 3 || STOP.has(x)) continue; const s = stemWord(x); if (s.length > 1) bag.set(s, (bag.get(s) || 0) + w); } };
        if (own) { add(e.pericope_label, 4); for (const k of ['synthesis', 'theological_application', 'christology', 'literary_structure', 'historical_context']) add(e[k], 1); } else add(e, 1);
        bags.push(bag);
      });
    }
  }
});
function lastVerse(name, c, v) { while (vd.num.has(`${name} ${c}:${v + 1}`)) v++; return v; }
const df = new Map(), size = bags.map((b) => { let n = 0; for (const [s, w] of b) { df.set(s, (df.get(s) || 0) + 1); n += w; } return n; });
const mean = size.reduce((a, x) => a + x, 0) / size.length, post = new Map();
bags.forEach((bag, i) => {
  for (const [s, tf] of bag) {
    const n = df.get(s); if (n < 2 || n > bags.length * 0.35) continue;      // a slip, or a word that is everywhere
    const x = tf / (tf + 1.2 * (0.35 + 0.65 * size[i] / mean));               // 0–1; the reader's side adds the word's rarity
    if (!post.has(s)) post.set(s, []);
    post.get(s).push([i, x]);
  }
});
const files = new Map();
for (const [s, list] of post) {
  const keep = list.sort((a, b) => b[1] - a[1]).slice(0, 500).sort((a, b) => a[0] - b[0]);
  let prev = 0;
  const k = s.slice(0, 2); if (!/^[a-z0-9]{2}$/.test(k)) continue;
  if (!files.has(k)) files.set(k, {});
  files.get(k)[s] = keep.map(([i, x]) => { const d = i - prev; prev = i; return d * 10 + Math.max(1, Math.min(9, Math.round(x * 9))); });
}
// A piece over 40 KB is cut again by the stem's next letter ("_" past its end), up to five letters; words.json lists
// the cut prefixes (the reader's side, notes() in assets/js/search-index.js, follows them).
const noteSplit = [];
const cutNotes = (k, d) => {
  if (JSON.stringify(d).length <= 40 * 1024 || k.length >= 5) { files.set(k, d); return; }
  noteSplit.push(k);
  const parts = {};
  for (const [s, list] of Object.entries(d)) { const k2 = s.slice(0, k.length + 1).padEnd(k.length + 1, '_'); (parts[k2] ||= {})[s] = list; }
  for (const [k2, d2] of Object.entries(parts)) cutNotes(k2, d2);
};
for (const [k, d] of [...files]) { files.delete(k); cutNotes(k, d); }
// Where each section is, by its number: per book, the site's own ('s') then the digest's ('c'), each "ch:v[-end],…;ch:…"
// (an end is written only where it is not the next section's verse less one). The reader's side (notePlaces in
// search-index.js) unpacks it in the same order; a section's label is read from its chapter file when it is shown.
const notesAt = [];
for (let i = 0; i < sections.length;) {
  const b = sections[i][1], row = { s: [], c: [] };
  while (i < sections.length && sections[i][1] === b) {
    const k = sections[i][0], ch = sections[i][2], ents = [];
    while (i < sections.length && sections[i][1] === b && sections[i][0] === k && sections[i][2] === ch) ents.push(sections[i++]);
    row[k].push(ch + ':' + ents.map((e, j) => { const nx = ents[j + 1]; return e[3] + (nx && e[4] === nx[3] - 1 ? '' : '-' + e[4]); }).join(','));
  }
  notesAt[b] = [row.s.join(';'), row.c.join(';')];
}
let noteBytes = write('notes-at.json', { n: sections.length, b: notesAt }), biggest = 0;
for (const [k, d] of files) { const n = write(`notes/${k}.json`, d); noteBytes += n; biggest = Math.max(biggest, n); }
console.log(`[search-index] commentary: ${sections.length} sections, ${post.size} words, ${files.size} files, ${(noteBytes / 1048576).toFixed(1)} MB, largest ${(biggest / 1024).toFixed(0)} KB`);

/* ── Greek and Hebrew words, by the letters people type ────── */
const J = (f) => JSON.parse(fs.readFileSync(path.join(ROOT, 'data/strongs', f), 'utf8'));
const dict = { G: J('greek.json'), H: J('hebrew.json') }, spelled = { G: J('greek.json'), H: J('hebrew-extra.json') }, studies = J('studies.json');
const key = {}, rest = {};
for (const [w, code] of Object.entries(TRANSLIT)) {
  const e = dict[code[0]][code]; if (!e) throw new Error(`search-words.js: ${w} → ${code} is not in Strong's`);
  let r = studies[code]?.see || [];
  if (r.length < 5) { const f = path.join(ROOT, 'data/strongs/refs', `${code.toLowerCase()}.json`);
    if (fs.existsSync(f)) r = [...r, ...JSON.parse(fs.readFileSync(f, 'utf8')).refs.filter((x) => !r.includes(x)).sort((a, b) => fameOf(b) - fameOf(a))].slice(0, 8); }
  key[w] = { c: code, l: e.lemma, m: e.short || e.gloss || '', r };
}
for (const L of ['G', 'H']) for (const [code, e] of Object.entries(spelled[L])) {
  const w = fold(e.translit || ''); if (!/^[a-z]{3,}$/.test(w) || key[w]) continue;
  (rest[w] ||= []).push(code);
}
for (const w of Object.keys(rest)) rest[w] = rest[w].slice(0, 6);
// The rest is read only for a one-word search, by its first letter: words-all/<a-z>.json.
const byLetter = {};
for (const [w, codes] of Object.entries(rest)) (byLetter[w[0]] ||= {})[w] = codes;
for (const l of 'abcdefghijklmnopqrstuvwxyz') write(`words-all/${l}.json`, byLetter[l] || {});   // every letter, so none is missing
console.log(`[search-index] words: ${Object.keys(key).length} with verses, ${Object.keys(rest).length} more in ${Object.keys(byLetter).length} files, ${(write('words.json', { key, notes: noteSplit.sort(), pieces: [...files.keys()].sort(), heads: headPieces, articles: articlePieces }) / 1024).toFixed(0)} KB; commentary pieces cut again: ${noteSplit.length}`);

/* ── Greek and Hebrew words by meaning: the Search page's "Greek and Hebrew words" group ──
 * That group once read all of Strong's (3.7 MB, 909 KB as sent) to look through every entry. Here, ahead of time:
 *   strongs/<two letters | letter + "_" | "__">.json { p: { word or meaning: [n, Δ…] }, d: { word or "word word": [n, Δ…] } }
 *     p: an entry's own spelling (accents removed) and its usual meaning (the first of `short`), lower case;
 *     d: the words of its meaning and definition (`short`, `def`), and each pair of them side by side, both
 *        not STOP words; a word in more than 1,500 entries is left out and listed in x instead.
 *   strongs/lemma.json { lemma: [n…] }: the word in Greek or Hebrew letters, read only when such letters are typed.
 *   strongs/cards/<G|H><number / 250>.json { code: [lemma, transliteration, meaning to 100 letters] }: the cards shown.
 * An entry's number n: Greek G26 → 26, Hebrew H2617 → 12617. Lists ascend and are delta-encoded. Reader: search.js. */
{
  const num = (code) => (code[0] === 'H' ? 10000 : 0) + parseInt(code.slice(1), 10);
  const plainText = (s) => String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const toks = (s) => String(s || '').toLowerCase().split(/[^a-z0-9]+/).filter(Boolean);
  const pieceOfS = (k) => /^[a-z0-9]{2}/.test(k) ? k.slice(0, 2) : /^[a-z0-9]/.test(k) ? k[0] + '_' : '__';
  const P = new Map(), D = new Map(), lemma = {}, cards = {};
  const put = (m, k, n) => { if (!k) return; let s = m.get(k); if (!s) m.set(k, (s = new Set())); s.add(n); };
  for (const L of ['G', 'H']) for (const [code, e] of Object.entries(dict[L])) {
    const n = num(code);
    put(P, plainText(e.translit), n); put(P, String(e.short || '').toLowerCase().split(/,\s*/)[0], n);
    if (e.lemma) (lemma[e.lemma.toLowerCase()] ||= []).push(n);
    for (const f of [e.short, e.def]) {
      const w = toks(f);
      w.forEach((x, i) => { if (STOP.has(x)) return; put(D, x, n); if (i && !STOP.has(w[i - 1])) put(D, w[i - 1] + ' ' + x, n); });
    }
    (cards[code[0] + Math.floor(+code.slice(1) / 250)] ||= {})[code] = [e.lemma || '', e.translit || '', String(e.short || e.def || '').slice(0, 100)];
  }
  const delta = (set) => { let prev = 0; return [...set].sort((a, b) => a - b).map((x) => { const d = x - prev; prev = x; return d; }); };
  const pieces = new Map(), piece = (k) => { const p = pieceOfS(k); if (!pieces.has(p)) pieces.set(p, { p: {}, d: {}, x: [] }); return pieces.get(p); };
  for (const [k, s] of P) piece(k).p[k] = delta(s);
  for (const [k, s] of D) { if (s.size > 1500) piece(k).x.push(k); else piece(k).d[k] = delta(s); }
  const sdir = path.join(base, 'strongs'); fs.rmSync(sdir, { recursive: true, force: true });
  let bytes = 0, largest = 0;
  const all36 = 'abcdefghijklmnopqrstuvwxyz0123456789'.split('');
  for (const a of all36) for (const b of [...all36, '_']) if (!pieces.has(a + b)) pieces.set(a + b, { p: {}, d: {}, x: [] });   // every piece, so none is missing
  if (!pieces.has('__')) pieces.set('__', { p: {}, d: {}, x: [] });
  for (const [p, d] of pieces) { const n = write(`strongs/${p}.json`, d); bytes += n; largest = Math.max(largest, n); }
  bytes += write('strongs/lemma.json', lemma);
  for (const [c, d] of Object.entries(cards)) bytes += write(`strongs/cards/${c}.json`, d);
  console.log(`[search-index] Strong's by meaning: ${P.size} spellings and meanings, ${D.size} words and pairs, ${pieces.size} pieces (largest ${Math.round(largest / 1024)} KB), ${Object.keys(cards).length} card files, ${(bytes / 1048576).toFixed(1)} MB`);
}

/* ── Passages' text: the Search page's Passages group ──
 * data/sections-body.json holds the key words of each passage (parallel to data/sections-index.json); the group once
 * read all of it (1.3 MB, 444 KB as sent). Here, by the word's first two letters:
 *   passages/<two letters>.json { word: [passage number, Δ…] }, and passages/pieces.json { pieces: [those written] }.
 * Reader: findInBodies() in assets/js/sections.js. */
{
  const body = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/sections-body.json'), 'utf8')).body || [];
  const W = new Map();
  body.forEach((str, i) => { for (const w of new Set(String(str).split(/\s+/))) { if (w.length < 3) continue; let l = W.get(w); if (!l) W.set(w, (l = [])); l.push(i); } });
  const pieces = new Map();
  for (const [w, l] of W) { const p = /^[a-z0-9]{2}/.test(w) ? w.slice(0, 2) : '__'; if (!pieces.has(p)) pieces.set(p, {}); let prev = 0; pieces.get(p)[w] = l.map((x) => { const d = x - prev; prev = x; return d; }); }
  fs.rmSync(path.join(base, 'passages'), { recursive: true, force: true });
  let bytes = 0, largest = 0;
  for (const [p, d] of pieces) { const n = write(`passages/${p}.json`, d); bytes += n; largest = Math.max(largest, n); }
  write('passages/pieces.json', { pieces: [...pieces.keys()].sort() });
  console.log(`[search-index] passages' text: ${body.length} passages, ${W.size} words, ${pieces.size} pieces (largest ${Math.round(largest / 1024)} KB), ${Math.round(bytes / 1024)} KB`);
}
