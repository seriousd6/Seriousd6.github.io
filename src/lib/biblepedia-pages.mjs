// The Biblepedia articles that get a page of their own, each with the data its page carries (#bp-page-data):
// its index entry, its row of the link graph, its Nave's topics and the verses of the topics folded into it (Step 14
// piece 2: src/lib/topic-verses.mjs, drawn by assets/js/bp-verses.js). Read by src/pages/biblepedia/[slug]/index.astro
// (inline in the page) and [slug]/data.json.js (the same data as a file, for a move to the article inside an open
// Biblepedia page: biblepedia.js _bpPageFetch). One place, so the page and the file cannot disagree.
// Ids that are unsafe in a path segment (a handful contain ';' or brackets) get no page and stay client-rendered via ?a=.
import fs from 'node:fs';
import path from 'node:path';
import { versesFor } from './topic-verses.mjs';
import { questionsAbout } from './questions.mjs';

let _pages = null;
export function biblepediaPages() {
  if (_pages) return _pages;
  const root = path.resolve('./data/biblepedia');
  const index = JSON.parse(fs.readFileSync(path.join(root, 'index.json'), 'utf8'));
  const files = new Set(fs.readdirSync(path.join(root, 'articles')).map(f => f.replace(/\.json$/, '')));
  const safe = /^[a-z0-9.-]+$/;
  // What the article view would otherwise fetch whole (links.json, nave.json): this article's share.
  const links = JSON.parse(fs.readFileSync(path.join(root, 'links.json'), 'utf8')).links || {};
  const naveBySlug = new Map(JSON.parse(fs.readFileSync('./data/topical/nave.json', 'utf8')).map(t => [t.slug, t]));
  _pages = index
    .filter(e => e.has_article !== false && files.has(e.id) && safe.test(e.id))
    .map(e => {
      const article = JSON.parse(fs.readFileSync(path.join(root, 'articles', `${e.id}.json`), 'utf8'));
      // Same rule as biblepedia.js _populateArticleBody.
      const naveSlugs = article.nave_slugs || (e.nave_topics || []).map(t => t.slug);
      const pageData = { entry: e, links: links[e.id] || null, nave: naveSlugs.map(s => naveBySlug.get(s)).filter(Boolean) };
      const verses = versesFor(e.id);
      if (verses) pageData.verses = verses;
      // The Questions whose subject this article is (plan Step 14): one gets a card with its short answer, several a
      // list. In the page data so an article drawn in an open Biblepedia page shows the card with its text, as the
      // built page does, instead of after two more requests (it pushed the text down).
      const about = questionsAbout(e.id);
      const lead = about.find(a => a.slug === e.id) || (about.length === 1 ? about[0] : null);
      const qcard = lead ? { one: { slug: lead.slug, question: lead.question, short: lead.short } }
        : about.length ? { many: about.map(a => ({ slug: a.slug, question: a.question })) } : null;
      if (qcard) pageData.qcard = qcard;
      return { e, article, pageData };
    });
  return _pages;
}
