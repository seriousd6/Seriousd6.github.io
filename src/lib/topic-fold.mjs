// Topics folded into Biblepedia (plan Step 14, piece 2). A topic's verse list ("What does the Bible say about X?",
// /answers/<slug>/) whose subject has a Biblepedia article is shown in that article's Verses section
// (/biblepedia/<id>/#verses), and its old page sends the reader there. A topic with no article keeps its page.
//
// The article is the one with the topic's own name, else the first article (in index.json order) that names the topic
// among its Nave's topics. A written answer keeps its Question (/biblepedia/q/<slug>/); its verses still show on the
// article.
import fs from 'node:fs';

const read = (p) => JSON.parse(fs.readFileSync(p, 'utf8'));
let _ix = null;
function load() {
  if (_ix) return _ix;
  const files = new Set(fs.readdirSync('./data/biblepedia/articles').map(f => f.replace(/\.json$/, '')));
  const live = read('./data/biblepedia/index.json').filter(e => e.has_article !== false && files.has(e.id) && /^[a-z0-9.-]+$/.test(e.id));
  const ids = new Set(live.map(e => e.id));
  const naveTo = new Map();
  for (const e of live) {
    const a = read(`./data/biblepedia/articles/${e.id}.json`);
    const slugs = a.nave_slugs || (e.nave_topics || []).map(t => t.slug);   // the same rule as the article page
    for (const s of slugs) if (!naveTo.has(s)) naveTo.set(s, e.id);
  }
  const written = new Set(read('./data/answers/written.json').answers.map(a => a.slug));
  return (_ix = { ids, naveTo, written });
}

// The article a topic's verses belong to, or null.
export function articleFor(slug) {
  const { ids, naveTo } = load();
  return ids.has(slug) ? slug : naveTo.get(slug) || null;
}
// Where a topic's old page sends the reader: its article's Verses section, or null when the page stays
// (no article) or is a Question.
export function foldTarget(slug) {
  if (load().written.has(slug)) return null;
  const id = articleFor(slug);
  return id ? `/biblepedia/${id}/#verses` : null;
}
