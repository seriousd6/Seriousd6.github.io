// The cross-reference explorer's pages (/biblepedia/crossrefs/ and /biblepedia/crossrefs/<book>/), read at build time.
//
// INTENT: each book page carries, written out, what the drawing shows, so it prints and reads without the script: the
//   books it is most linked with and its strongest links, both verses' text beside each other. The drawing itself
//   (assets/js/crossref-explorer.js) loads data/crossrefs/<book>.json in the browser.
// CHANGE? The links: data/crossrefs/<book>.json, {ch: {v: [[ref, votes, note?]]}} from OpenBible.info (readers' votes).
//   The axis (books, chapters, verses a chapter): data/biblepedia/diagrams/cross-reference-arcs.json (axis, ch).
// VERIFY: /biblepedia/crossrefs/isaiah/ — Romans and Matthew near the top of "most linked with"; the strongest links each
//   show the Isaiah verse and the other verse written out.
import fs from 'node:fs';
import { verseText } from './bsb-text.mjs';

const BOOKS = JSON.parse(fs.readFileSync('./data/bible/books.json', 'utf8'));
const ARCS = JSON.parse(fs.readFileSync('./data/biblepedia/diagrams/cross-reference-arcs.json', 'utf8'));
const BY_NAME = new Map(BOOKS.map((b, i) => [b.name, i]));
const REF = /^(.+?) (\d+):(\d+)(?:-(\d+))?$/;

// The 66 books for the browser: id, name, short name, shelf kind, verses in each chapter.
export function explorerAxis() {
  return BOOKS.map((b, i) => ({ id: b.id, n: b.name, s: ARCS.axis[i].s, k: ARCS.axis[i].k, ch: ARCS.ch[i] }));
}

// "Isaiah 53:5-8" at most three verses long, so a written-out pair stays short.
function shortRef(ref) {
  const m = REF.exec(ref);
  if (!m || !m[4]) return ref;
  return +m[4] - +m[3] > 2 ? `${m[1]} ${m[2]}:${m[3]}-${+m[3] + 2}` : ref;
}

let cache = null;
export function crossrefPages() {
  if (cache) return cache;
  cache = BOOKS.map((b, bi) => {
    const data = JSON.parse(fs.readFileSync(`./data/crossrefs/${b.id}.json`, 'utf8'));
    // Both sides: the links other books' files hold into this one (scripts/crossrefs/build-ways.py)
    const waysPath = `./data/crossrefs-ways/${b.id}.json`;
    const ways = fs.existsSync(waysPath) ? JSON.parse(fs.readFileSync(waysPath, 'utf8')).in || {} : {};
    const toBook = new Array(BOOKS.length).fill(0);
    const all = [];
    for (const src of [data, ways]) for (const [ch, vs] of Object.entries(src)) {
      for (const [v, list] of Object.entries(vs)) {
        for (const [ref, votes] of list) {
          const m = REF.exec(ref);
          if (!m) continue;
          const ti = BY_NAME.get(m[1]);
          if (ti === undefined) continue;
          toBook[ti]++;
          all.push({ from: `${b.name} ${ch}:${v}`, to: ref, ti, votes });
        }
      }
    }
    // The strongest links, at most 3 to any one book and one a verse of this book, so the list shows the spread.
    all.sort((x, y) => y.votes - x.votes);
    const strongest = [], perBook = new Map(), perVerse = new Set();
    for (const x of all) {
      if (strongest.length >= 30) break;
      if (x.ti === bi) continue;
      if ((perBook.get(x.ti) || 0) >= 3 || perVerse.has(x.from)) continue;
      const to = shortRef(x.to);
      const a = verseText(x.from), t = verseText(to);
      if (!a || !t) continue;
      perBook.set(x.ti, (perBook.get(x.ti) || 0) + 1);
      perVerse.add(x.from);
      strongest.push({ from: x.from, to, votes: x.votes, a, t, toId: BOOKS[x.ti].id });
    }
    const most = toBook.map((n, i) => ({ id: BOOKS[i].id, name: BOOKS[i].name, n })).filter((x) => x.n && x.id !== b.id)
      .sort((x, y) => y.n - x.n).slice(0, 12);
    return {
      book: { id: b.id, name: b.name, testament: b.testament, chapters: b.chapters, genre: b.genre },
      total: all.length, books: toBook.filter(Boolean).length, most, strongest,
      prev: bi > 0 ? { id: BOOKS[bi - 1].id, name: BOOKS[bi - 1].name } : null,
      next: bi < BOOKS.length - 1 ? { id: BOOKS[bi + 1].id, name: BOOKS[bi + 1].name } : null,
    };
  });
  return cache;
}
