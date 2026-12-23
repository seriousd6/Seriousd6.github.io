// answers-handover.mjs — the Nave topics whose page belongs to Biblepedia (Step 5, 2026-12-19).
//
// INTENT: 1,360 of Nave's 5,322 heads rest on a single verse, and most of those are the name of a person or a place
//   (ABDI, 2 Chronicles 29:12). A "What does the Bible say about Abdi?" page answers nothing that the Biblepedia
//   article on Abdi does not answer better, so such a head is handed to Biblepedia: it leaves the Answers index and
//   the sitemap, and its page, which still answers its address, shows the verse and sends the reader to the article.
//   Handed over: one verse in Nave, a Biblepedia article (has_article not false) on the same id in people, places or
//   names, and no written answer. One-verse subjects that are ideas (ague, anatomy) keep their page.
// CHANGE? The categories are Biblepedia's own (data/biblepedia/index.json). Used by src/lib/answers-topics.mjs, the
//   answers pages and astro.config.mjs (sitemap); all read the same set from here.
//   Since Step 14 piece 2 (src/lib/topic-fold.mjs) every topic with an article forwards to that article's Verses
//   section, these included; this set still keeps them out of the A to Z.
// VERIFY: /answers/ has no Abdi in its A to Z; /answers/abdi/ forwards to /biblepedia/abdi/#verses (2 Chronicles 29:12).
import fs from 'node:fs';
import path from 'node:path';

const NAMES = new Set(['people', 'places', 'names']);
let _set = null;

export function handedToBiblepedia(root = '.') {
  if (_set) return _set;
  const read = (p) => JSON.parse(fs.readFileSync(path.join(root, p), 'utf8'));
  const bp = new Map(read('data/biblepedia/index.json').map(e => [e.id, e]));
  const written = new Set(read('data/answers/written.json').answers.map(a => a.slug));
  _set = new Set();
  for (const e of read('data/topical/nave.json')) {
    const a = bp.get(e.slug);
    if ((e.verses || []).length === 1 && a && a.has_article !== false && NAMES.has(a.category) && !written.has(e.slug)) _set.add(e.slug);
  }
  return _set;
}
