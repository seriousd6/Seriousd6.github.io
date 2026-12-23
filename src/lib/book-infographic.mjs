// One page per book, /biblepedia/books/<book>/: the book's infographic. Read by src/pages/biblepedia/books/.
//
// INTENT: everything the site already knows about one book, on one page, in this order: the setting (who wrote it,
//   when, where, to whom, why), the key passages written out, the book's shape (its zoom) and outline in words, the
//   book in the whole Bible (its poster), how the rest of Scripture uses it, its places and its time, where readers
//   differ, and where to go deeper. Nothing here is new writing except data/books/differ.json: the cards are laid out
//   from data the site already shows elsewhere (book introductions, book context, places, quotations, echoes).
// CHANGE? A card's text: change its source file, not this module. The places map is drawn here, at build time, from
//   the site's own coast and rivers (data/maps/base/base.json, read only), so it prints and works offline.
// VERIFY: /biblepedia/books/ruth/ shows Bethlehem and Moab on the map, Matthew 1:5 under "the rest of Scripture",
//   and the zoom and the poster drawn; /biblepedia/books/acts/ draws a map from Rome to Jerusalem.
import fs from 'node:fs';
import { versePreview } from './bsb-text.mjs';

const J = (p) => JSON.parse(fs.readFileSync(p, 'utf8'));
const strip = (s) => String(s || '').replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim();

let _pages = null;
export function bookInfographics() {
  if (_pages) return _pages;
  const books = J('./data/bible/books.json');
  const ctx = J('./data/study/book-context.json');
  const coords = J('./data/maps/place-coords.json').places;
  const studies = J('./data/books-content.json').books;
  const quotes = J('./data/ot-in-nt/quotations.json');
  const differ = fs.existsSync('./data/books/differ.json') ? J('./data/books/differ.json') : {};
  const base = J('./data/maps/base/base.json');
  const bpIndex = new Map(J('./data/biblepedia/index.json').map((e) => [e.id, e]));
  const dgIndex = J('./data/biblepedia/diagrams/index.json');

  // Book names and abbreviations → id (for the quotation list, which writes "Isa 7:14" and "Ps 14:1-3; 5:9").
  const byAbbr = new Map();
  for (const b of books) {
    byAbbr.set(b.name.toLowerCase(), b);
    for (const a of b.abbrevs || []) byAbbr.set(a.toLowerCase().replace(/\.$/, ''), b);
  }
  for (const [a, id] of [['ps', 'psalms'], ['psa', 'psalms'], ['isa', 'isaiah'], ['deut', 'deuteronomy'], ['gen', 'genesis'],
    ['exod', 'exodus'], ['lev', 'leviticus'], ['num', 'numbers'], ['zech', 'zechariah'], ['mal', 'malachi'], ['hos', 'hosea'],
    ['jer', 'jeremiah'], ['mic', 'micah'], ['hab', 'habakkuk'], ['prov', 'proverbs'], ['matt', 'matthew'], ['rom', 'romans'],
    ['heb', 'hebrews'], ['gal', 'galatians'], ['eph', 'ephesians'], ['jas', 'james'], ['rev', 'revelation'], ['ezek', 'ezekiel'],
    ['dan', 'daniel'], ['1 sam', '1samuel'], ['2 sam', '2samuel'], ['1 pet', '1peter'], ['2 pet', '2peter'], ['1 cor', '1corinthians'],
    ['2 cor', '2corinthians'], ['1 kgs', '1kings'], ['2 kgs', '2kings'], ['joel', 'joel'], ['amos', 'amos'], ['job', 'job']]) {
    const b = books.find((x) => x.id === id);
    if (b) byAbbr.set(a, b);
  }
  // "Ps 14:1-3; 5:9; 140:3" → [{book, ref}], the book carried over to the parts that leave it out.
  const parseRefs = (s) => {
    const out = [];
    let cur = null;
    for (const part of String(s).split(';')) {
      const m = /^\s*((?:[1-3] )?[A-Za-z][A-Za-z ]*?)\.? (\d.*)$/.exec(part) || [null, null, part.trim()];
      if (m[1]) cur = byAbbr.get(m[1].toLowerCase()) || null;
      if (cur && /^\d/.test(m[2])) out.push({ book: cur, ref: `${cur.name} ${m[2].trim()}` });
    }
    return out;
  };
  const bookOfRef = (ref) => parseRefs(ref)[0]?.book || null;

  // Every echo, from either end, once per pair of verses.
  const ORDER = { quote: 0, fulfillment: 1, type: 2, parallel: 3, allusion: 4, theme: 5 };
  const echoes = new Map(books.map((b) => [b.id, []]));
  const seenPair = new Set();
  for (const b of books) {
    const e = J(`./data/echoes/${b.id}.json`);
    for (const [ch, vs] of Object.entries(e)) for (const [v, list] of Object.entries(vs)) for (const x of list) {
      const from = `${b.name} ${ch}:${v}`;
      const tb = bookOfRef(x.target);
      if (!tb || tb.id === b.id) continue;
      const key = [from, x.target].sort().join('|');
      if (seenPair.has(key)) continue;
      seenPair.add(key);
      const rec = { from, to: x.target, type: x.type, note: strip(x.note) };
      echoes.get(b.id).push(rec);
      echoes.get(tb.id).push({ from: x.target, to: from, type: x.type, note: rec.note });
    }
  }

  _pages = books.map((b, i) => {
    const intro = J(`./data/books/introductions/${b.id}.json`);
    const c = ctx[b.id] || {};
    const zoom = J(`./data/biblepedia/diagrams/zoom-${b.id}.json`);
    const poster = J(`./data/biblepedia/diagrams/poster-${b.id}.json`);
    const articleId = (zoom.articles || [])[0] || null;
    const article = articleId && bpIndex.get(articleId);

    // Key passages, written out (BSB).
    // "Jude 3" in a one-chapter book is Jude 1:3.
    const full = (ref) => (b.chapters === 1 && !/:/.test(ref) ? ref.replace(/ (\d+(?:-\d+)?)$/, ' 1:$1') : ref);
    const keys = (intro.key_verses || []).map((k) => ({ ref: full(k.ref), note: k.note || '', text: (versePreview([full(k.ref)], 1)[0] || {}).text || '' }));

    // How the rest of Scripture uses the book. The main quotations first (data/ot-in-nt), then the echo notes.
    const ot = b.testament === 'OT';
    const quoted = [];
    for (const q of quotes) {
      const nt = parseRefs(q.nt_ref)[0];
      const ots = parseRefs(q.ot_ref);
      if (ot && ots.some((x) => x.book.id === b.id)) quoted.push({ here: ots.filter((x) => x.book.id === b.id).map((x) => x.ref).join('; '), there: nt ? nt.ref : q.nt_ref, marker: q.quotation_marker || '' });
      if (!ot && nt && nt.book.id === b.id) quoted.push({ here: nt.ref, there: ots.map((x) => x.ref).join('; ') || q.ot_ref, marker: q.quotation_marker || '' });
    }
    const ech = echoes.get(b.id);
    const counts = {};
    for (const x of ech) counts[x.type] = (counts[x.type] || 0) + 1;
    const other = (x) => bookOfRef(x.to);
    // For an Old Testament book the New Testament's use of it first; for a New Testament book its use of the Old.
    const seenNote = new Set();
    const pick = ech.filter((x) => { const t = other(x); return t && (t.testament !== b.testament); })
      .filter((x) => { const k = x.note.slice(0, 80); if (seenNote.has(k)) return false; seenNote.add(k); return true; })
      .sort((p, q) => (ORDER[p.type] ?? 9) - (ORDER[q.type] ?? 9) || p.from.localeCompare(q.from, 'en', { numeric: true }))
      .slice(0, 10);
    const byBook = {};
    for (const x of ech) { const t = other(x); if (t) byBook[t.name] = (byBook[t.name] || 0) + 1; }
    const topBooks = Object.entries(byBook).sort((p, q) => q[1] - p[1] || p[0].localeCompare(q[0])).slice(0, 6);

    // Places: the book's most-named places that have a location, counted in its text.
    const pl = countPlaces(b, coords, bpIndex).slice(0, 14);
    const map = pl.length ? drawMap(base, pl, c) : null;

    // Every other drawing in the Diagrams catalog that reads this book, in the browse page's order (its shape and poster are drawn above).
    const door = (dgIndex.books || []).find((x) => x.id === b.id);
    const more = door ? dgIndex.catalog.filter((x) => x.section !== dgIndex.bookSection && (x.books || []).includes(door.name))
      .map((x) => ({ id: x.id, title: x.title, kind: x.kind, thumb: !!x.thumb, href: `/biblepedia/?cat=diagrams&db=${encodeURIComponent(door.name)}&d=${encodeURIComponent(x.id)}` })) : [];

    const st = studies[b.id] || {};
    const guides = [].concat(st.group_guide || []).filter((x) => x && x.exists);
    return {
      book: b, intro, ctx: c, keys, quoted, counts, pick, topBooks, total: ech.length, places: pl, map,
      differ: differ[b.id] || null,
      zoomId: zoom.id, posterId: poster.id, stats: poster.stats || [],
      more, drawingsHref: door ? `/biblepedia/?cat=diagrams&db=${encodeURIComponent(door.name)}` : null,
      article: article ? { id: articleId, title: article.term || article.title || b.name } : null,
      guides, treatment: st.commentary && st.commentary.exists ? st.commentary : null,
      diagrams: (dgIndex.articles[articleId] || []).concat(dgIndex.members[articleId] || []).filter((id) => id !== zoom.id && id !== poster.id),
      prev: books[i - 1] || null, next: books[i + 1] || null,
    };
  });
  return _pages;
}

// ── Places named in a book ──────────────────────────────────────────────────────────────────────────────────────
// Every located place (data/maps/place-coords.json) by its address's words and its name there; the longest name wins
// where two overlap ("Caesarea Philippi" is not Philippi). Its "alts" are other possible sites, not other names, so they
// are not read. A place whose name is also a person's or a tribe's (Dan, Asher) is left out: its count would mix the
// two. Each place is shown by the name the book uses most.
let _placeRe = null, _placeOf = null;
// Words that name a place in the list but are ordinary words in the text ("the king of the South").
const PLAIN = new Set(['Mount', 'South', 'North', 'East', 'West', 'Sea', 'River', 'Valley', 'Wilderness', 'Desert', 'Plain', 'City', 'Gate', 'Hill', 'Land', 'Island', 'Spring', 'Rock']);
function countPlaces(b, coords, bpIndex) {
  if (!_placeRe) {
    _placeOf = new Map();
    // Address words first, for every place (babylon is "Babylon", though its name there is "Babel"); then names.
    const passes = [(id) => [id.replace(/-/g, ' ').replace(/\b\w/g, (x) => x.toUpperCase())], (id, c) => [c.name]];
    for (const names of passes) for (const [id, c] of Object.entries(coords)) {
      for (const n of names(id, c)) {
        if (!n || n.length < 3 || _placeOf.has(n) || PLAIN.has(n)) continue;
        const person = bpIndex.get(n.toLowerCase().replace(/ /g, '-'));
        if (person && person.category === 'people') continue;
        _placeOf.set(n, id);
      }
    }
    const alts = [..._placeOf.keys()].sort((p, q) => q.length - p.length).map((n) => n.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
    _placeRe = new RegExp('\\b(' + alts.join('|') + ')\\b', 'g');
  }
  const bsb = J(`./data/bible/BSB/${b.name.toLowerCase().replace(/[^a-z0-9]/g, '')}.json`);
  const n = new Map(), said = new Map();
  for (const ch of Object.values(bsb.chapters || {})) for (const v of Object.values(ch)) {
    for (const m of String(v).replace(/<[^>]+>/g, '').matchAll(_placeRe)) {
      const id = _placeOf.get(m[1]);
      n.set(id, (n.get(id) || 0) + 1);
      const w = said.get(id) || new Map();
      w.set(m[1], (w.get(m[1]) || 0) + 1);
      said.set(id, w);
    }
  }
  return [...n.entries()].sort((p, q) => q[1] - p[1] || p[0].localeCompare(q[0])).map(([id, count]) => {
    const c = coords[id];
    const name = [...said.get(id).entries()].sort((p, q) => q[1] - p[1] || p[0].localeCompare(q[0]))[0][0];
    return { id, name, count, lat: c.lat, lon: c.lon, conf: c.conf, page: bpIndex.has(id) };
  });
}

// ── The places map ──────────────────────────────────────────────────────────────────────────────────────────────
// [lat, lon, dlat, dlon, ...] in ten-thousandths of a degree (base.json's packing, as base-map.js reads it).
function unpack(q) {
  const out = [];
  let a = 0, o = 0;
  for (let i = 0; i < q.length; i += 2) { a += q[i]; o += q[i + 1]; out.push([a / 1e4, o / 1e4]); }
  return out;
}

const W = 560, H = 400;
function drawMap(base, pl, c) {
  const pts = pl.map((p) => [p.lat, p.lon]);
  if (c.writtenWhere && c.writtenWhere.lat != null) pts.push([c.writtenWhere.lat, c.writtenWhere.lon]);
  for (const s of c.sentTo || []) if (s.lat != null) pts.push([s.lat, s.lon]);
  let la0 = Math.min(...pts.map((p) => p[0])), la1 = Math.max(...pts.map((p) => p[0]));
  let lo0 = Math.min(...pts.map((p) => p[1])), lo1 = Math.max(...pts.map((p) => p[1]));
  const k = Math.cos(((la0 + la1) / 2) * Math.PI / 180);
  // At least 1.6 degrees of latitude, so a one-town book still shows its country; then the page's shape.
  let span = Math.max(la1 - la0, 1.6, ((lo1 - lo0) * k) * H / W);
  const cla = (la0 + la1) / 2, clo = (lo0 + lo1) / 2;
  span *= 1.25;
  la0 = cla - span / 2; la1 = cla + span / 2;
  const lspan = span * W / H / k;
  lo0 = clo - lspan / 2; lo1 = clo + lspan / 2;
  const X = (lon) => ((lon - lo0) / (lo1 - lo0)) * W;
  const Y = (lat) => ((la1 - lat) / (la1 - la0)) * H;
  // Only the parts of each line inside the page (one point beyond each edge, so lines run off it), points 2px apart.
  const mla = (la1 - la0) * 0.04, mlo = (lo1 - lo0) * 0.04;
  const inside = ([a, o]) => a >= la0 - mla && a <= la1 + mla && o >= lo0 - mlo && o <= lo1 + mlo;
  const runs = (line) => {
    const out = [];
    let cur = null;
    line.forEach((p, i) => {
      const keep = inside(p) || (i > 0 && inside(line[i - 1])) || (i < line.length - 1 && inside(line[i + 1]));
      if (keep) { if (!cur) { cur = []; out.push(cur); } cur.push(p); } else cur = null;
    });
    return out.filter((r) => r.length > 1);
  };
  const path = (line, close) => {
    let d = '', lx = null, ly = null;
    line.forEach(([a, o], i) => {
      const x = X(o), y = Y(a);
      if (lx !== null && i < line.length - 1 && Math.abs(x - lx) < 2 && Math.abs(y - ly) < 2) return;
      d += (d ? 'L' : 'M') + Math.round(x) + ' ' + Math.round(y);
      lx = x; ly = y;
    });
    return d + (close ? 'Z' : '');
  };
  const coast = base.coast.flatMap((l) => runs(unpack(l))).map((l) => path(l)).join('');
  const lakes = base.lakes.map(unpack).filter((l) => l.some(inside)).map((l) => path(l, true)).join('');
  const rivers = base.rivers.flatMap((r) => runs(unpack(r[1]))).map((l) => path(l)).join('');
  const labels = base.labels.filter((l) => l[1] > la0 && l[1] < la1 && l[2] > lo0 && l[2] < lo1)
    .map((l) => ({ t: l[0], x: X(l[2]), y: Y(l[1]) }));
  const r = (n) => Math.round(n * 10) / 10;
  // One dot for one spot: Ephrathah is Bethlehem; the list under the map still names both.
  const marks = [];
  for (const p of pl) {
    const x = r(X(p.lon)), y = r(Y(p.lat));
    if (!marks.some((m) => Math.abs(m.x - x) < 4 && Math.abs(m.y - y) < 4)) marks.push({ ...p, x, y });
  }
  // Names, most-named first: right of the dot, else left, else a line below or above; a name that fits nowhere is
  // left off (its dot stays, and the list under the map names it).
  const used = marks.map((m) => [m.x - 5, m.y - 5, 10, 10]);
  for (const m of marks) {
    const w = m.name.length * 6.4 + 4;
    const tries = [[m.x + 7, m.y + 4, 'start'], [m.x - 7, m.y + 4, 'end'], [m.x + 7, m.y + 16, 'start'], [m.x + 7, m.y - 8, 'start'],
      [m.x - 7, m.y + 16, 'end'], [m.x - 7, m.y - 8, 'end']];
    for (const [lx, ly, anchor] of tries) {
      const box = [anchor === 'start' ? lx : lx - w, ly - 11, w, 14];
      if (box[0] < 0 || box[0] + w > W || box[1] < 0 || ly > H - 2) continue;
      if (used.some((u, i) => overlap(u, box) && !(u[2] === 10 && Math.abs(u[0] + 5 - m.x) < 1 && Math.abs(u[1] + 5 - m.y) < 1))) continue;
      used.push(box);
      m.lx = r(lx); m.ly = r(ly); m.anchor = anchor;
      break;
    }
  }
  const extra = [];
  if (c.writtenWhere && c.writtenWhere.lat != null) extra.push({ kind: 'from', name: c.writtenWhere.name, x: r(X(c.writtenWhere.lon)), y: r(Y(c.writtenWhere.lat)) });
  for (const s of c.sentTo || []) if (s.lat != null) extra.push({ kind: 'to', name: s.name, x: r(X(s.lon)), y: r(Y(s.lat)) });
  return { W, H, coast, lakes, rivers, labels, marks, extra, wide: span > 8 };
}
function overlap(a, b) { return a[0] < b[0] + b[2] && b[0] < a[0] + a[2] && a[1] < b[1] + b[3] && b[1] < a[1] + a[3]; }
