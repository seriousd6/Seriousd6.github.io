// An article's Verses section (plan Step 14, piece 2): the topics whose verses belong to it (topic-fold.mjs articleFor),
// the main verses of the first written out, and each topic's full list. It goes in the article's page data, so the
// static page and the article view (assets/js/biblepedia.js) draw the same thing, also after a move inside Biblepedia.
//
// Every list is carried whole (up to 400 references), even when the article's Nave's section names the same topic:
// that section shows at most 60 verses of each.
import { buildAnswerTopics } from './answers-topics.mjs';
import { versePreview } from './bsb-text.mjs';
import { articleFor } from './topic-fold.mjs';

const MAX_LIST = 400;
const TC_SMALL = new Set(['of', 'the', 'and', 'in', 'on', 'at', 'to', 'for', 'with', 'by', 'a', 'an', 'or']);
export const titleCase = (t) => t.toLowerCase().replace(/(^|[\s(-])([a-z][a-z']*)/g,
  (m, pre, w, off) => pre + ((off > 0 && TC_SMALL.has(w)) ? w : w.charAt(0).toUpperCase() + w.slice(1)));

let _by = null;
function byArticle() {
  if (_by) return _by;
  _by = new Map();
  for (const t of buildAnswerTopics()) {
    const id = articleFor(t.slug);
    if (!id) continue;
    if (!_by.has(id)) _by.set(id, []);
    _by.get(id).push(t);
  }
  return _by;
}

// { key: [{ ref, text }], n, generated, lists: [{ slug, title, n, q?, refs }] } or null (q: it has a Question).
// Drawn by assets/js/bp-verses.js.
export function versesFor(id) {
  const ts = byArticle().get(id);
  if (!ts || !ts.length) return null;
  const lead = ts.find(t => t.slug === id) || ts[0];
  return {
    key: versePreview(lead.key, 8),
    n: lead.verses.length,
    generated: !!lead.generated,
    lists: ts.map(t => {
      const out = { slug: t.slug, title: t.written ? t.written.title : titleCase(t.title), n: t.verses.length, refs: t.verses.slice(0, MAX_LIST) };
      if (t.written) out.q = 1;
      return out;
    }),
  };
}
