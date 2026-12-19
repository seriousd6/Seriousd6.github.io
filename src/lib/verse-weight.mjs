// verse-weight.mjs — which verses on a subject matter most, worked out from the cross-references.
//
// INTENT: A topic's verse list is in the order its source gives it, which is mostly Bible order, so "Divorce" opened
//   with Exodus 21 and "Hell" with Isaiah 5. The cross-references (data/crossrefs, each with a count of votes) say
//   which verses readers of the Bible connect. A verse ranks high on a topic when it is linked to many other
//   verses of the same topic, when it uses the topic's own word, and when it is well known in general.
// Used by answers-topics.mjs (order of key verses) and tools/build-search-index.mjs (how well known each verse is).
import fs from 'node:fs';

const REF = /^(.+?) (\d+)(?::(\d+)(?:[-–](\d+))?)?/;
let _data = null;

/** Every verse gets a number; `links` holds [other verse, votes], `fame` a 0–1 measure of how often it is cited. */
export function verseData() {
  if (_data) return _data;
  const books = JSON.parse(fs.readFileSync('./data/bible/books.json', 'utf8'));
  const num = new Map(), refs = [], texts = [];
  for (const b of books) {
    const ch = JSON.parse(fs.readFileSync(`./data/bible/BSB/${b.id}.json`, 'utf8')).chapters;
    for (const c of Object.keys(ch)) for (const v of Object.keys(ch[c])) {
      num.set(`${b.name} ${c}:${v}`, refs.length); refs.push(`${b.name} ${c}:${v}`);
      texts.push(String(ch[c][v]).replace(/<[^>]+>/g, ' ').toLowerCase().replace(/[‘’]/g, "'"));
    }
  }
  /** "Matthew 5:31-32" → its verse numbers; a whole chapter gives every verse in it. */
  const expand = (ref) => {
    const m = REF.exec(ref); if (!m) return [];
    const out = [];
    for (let v = +(m[3] || 1), end = m[3] ? +(m[4] || m[3]) : 200; v <= end; v++) {
      const n = num.get(`${m[1]} ${m[2]}:${v}`);
      if (n === undefined) break;
      out.push(n);
    }
    return out;
  };
  const links = refs.map(() => []), cited = new Float64Array(refs.length);
  for (const b of books) {
    const f = `./data/crossrefs/${b.id}.json`;
    if (!fs.existsSync(f)) continue;
    const ch = JSON.parse(fs.readFileSync(f, 'utf8'));
    for (const c of Object.keys(ch)) for (const v of Object.keys(ch[c])) {
      const from = num.get(`${b.name} ${c}:${v}`);
      if (from === undefined || !Array.isArray(ch[c][v])) continue;
      for (const [ref, votes] of ch[c][v]) {
        if (!(votes > 0)) continue;
        const to = expand(ref), share = votes / Math.max(1, to.length);
        for (const t of to) { links[from].push([t, share]); links[t].push([from, share]); cited[t] += share; cited[from] += share / 4; }
      }
    }
  }
  const top = Math.log1p(cited.reduce((a, x) => Math.max(a, x), 0));
  const fame = cited.map((x) => Math.log1p(x) / top);
  return (_data = { books, num, refs, texts, links, fame, expand });
}

/** The topic's references, strongest first. `says(text)` is true when a verse uses the topic's own word. */
export function rankTopicRefs(list, says) {
  const { links, fame, texts, expand } = verseData();
  const groups = list.map(expand), home = new Map();
  groups.forEach((g, i) => g.forEach((n) => { if (!home.has(n)) home.set(n, i); }));
  const scored = list.map((ref, i) => {
    const g = groups[i];
    if (!g.length) return { ref, i, s: -1 };
    let inside = 0, known = 0, word = 0;
    for (const n of g) {
      let here = 0;
      for (const [t, w] of links[n]) if (home.has(t) && home.get(t) !== i) here += w;
      inside = Math.max(inside, here); known = Math.max(known, fame[n]); word += says(texts[n]) ? 1 : 0;
    }
    // A long passage holds the topic's word by chance more often, so the share of its verses counts, not the number.
    const uses = word ? 0.5 + 0.5 * (word / g.length) : 0;
    return { ref, i, s: Math.log1p(inside) * (0.35 + 0.65 * uses) + 2 * known * (0.4 + 0.6 * uses) - (g.length > 12 ? 1 : 0) };
  });
  return scored.sort((a, b) => b.s - a.s || a.i - b.i).map((x) => x.ref);
}
