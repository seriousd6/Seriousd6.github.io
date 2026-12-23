// Questions: the written answers (data/answers/written.json, made by scripts/add-answers.py) as a Biblepedia article
// type (plan Step 14). Each lives at /biblepedia/q/<slug>/; its old /answers/<slug>/ address sends the reader there.
// The two hub pages moved with them: /biblepedia/q/reasons-for-faith/ and /biblepedia/q/teachings/.
//
// This module is the one place that knows those addresses, the subject article of each question, and the
// address rewrite for links written as /answers/<slug>/ in answer and article text.
import fs from 'node:fs';
import { foldTarget } from './topic-fold.mjs';

const read = (p) => JSON.parse(fs.readFileSync(p, 'utf8'));
const WRITTEN = read('./data/answers/written.json');
export const questionGroups = WRITTEN.groups;
export const questions = WRITTEN.answers;
const BY_SLUG = new Map(questions.map(a => [a.slug, a]));
export const HUBS = ['reasons-for-faith', 'teachings'];
// Every /answers/<slug>/ that now points into Biblepedia.
export const movedSlugs = new Set([...BY_SLUG.keys(), ...HUBS]);

export const questionUrl = (slug) => `/biblepedia/q/${slug}/`;
export const groupUrl = (group) => `/biblepedia/q/#g-${group}`;
// "/answers/trinity/" → "/biblepedia/q/trinity/"; a topic folded into an article (src/lib/topic-fold.mjs),
// "/answers/sabbath/" → "/biblepedia/sabbath/#verses"; any other address is kept.
export function questionHref(href) {
  const m = /^\/answers\/([a-z0-9-]+)\/(#.*)?$/.exec(href || '');
  if (!m) return href;
  if (movedSlugs.has(m[1])) return questionUrl(m[1]) + (m[2] || '');
  return (!m[2] && foldTarget(m[1])) || href;
}
// The same, inside HTML.
export const rewriteLinks = (html) => String(html || '').replace(/href="(\/answers\/[a-z0-9-]+\/(?:#[^"]*)?)"/g, (m, h) => `href="${questionHref(h)}"`);

// Biblepedia's article list, loaded once.
let _bp = null;
function bpIndex() {
  if (!_bp) {
    const ix = read('./data/biblepedia/index.json');
    const files = new Set(fs.readdirSync('./data/biblepedia/articles').map(f => f.replace(/\.json$/, '')));
    _bp = new Map(ix.filter(e => e.has_article !== false && files.has(e.id) && /^[a-z0-9.-]+$/.test(e.id)).map(e => [e.id, e]));
  }
  return _bp;
}
export const CATEGORY = {
  people: 'Person', places: 'Place', concepts: 'Concept', names: 'Name', events: 'Event',
  father: 'Church Father', commentator: 'Commentator', regions: 'Region',
};
const articleOf = (href) => { const m = /^\/biblepedia\/([a-z0-9.-]+)\/$/.exec(href || ''); return m && bpIndex().get(m[1]) ? m[1] : null; };

// A question's subject: the first Biblepedia article its "read" list names (most answers name one).
export function subjectOf(a) {
  for (const [, h] of a.read || []) { const id = articleOf(h); if (id) return id; }
  return null;
}
// For each article, the questions whose subject it is, in the answers' own order.
let _bySubject = null;
export function questionsAbout(id) {
  if (!_bySubject) {
    _bySubject = new Map();
    for (const a of questions) { const s = subjectOf(a); if (s) { if (!_bySubject.has(s)) _bySubject.set(s, []); _bySubject.get(s).push(a); } }
  }
  return _bySubject.get(id) || [];
}

// What a link in a question points to, for the "Linked from this answer" list and the hover preview.
export function describeLink(href, label) {
  const q = /^\/biblepedia\/q\/([a-z0-9-]+)\/$/.exec(questionHref(href));
  if (q && BY_SLUG.has(q[1])) { const a = BY_SLUG.get(q[1]); return { href: questionUrl(q[1]), title: a.question, kind: 'question', label: 'Question', brief: a.short }; }
  const id = articleOf(href);
  if (id) {
    const e = bpIndex().get(id);
    return { href, title: e.term || label, kind: e.category || 'concepts', label: CATEGORY[e.category] || 'Concept', brief: e.brief || '' };
  }
  if (/^\/library\//.test(href || '')) return { href, title: label, kind: 'library', label: 'Library', brief: '' };
  return null;
}

// Every link a question makes, in order, once each: the "read" list first, then the links in its text.
export function linksOf(a) {
  const out = [], seen = new Set();
  const add = (h, t) => {
    const d = describeLink(h, t);
    if (!d || seen.has(d.href) || d.href === questionUrl(a.slug)) return;
    seen.add(d.href); out.push(d);
  };
  for (const [t, h] of a.read || []) add(h, t);
  for (const html of [a.html, a.differ, a.help]) {
    for (const m of String(html || '').matchAll(/<a [^>]*href="([^"]+)"[^>]*>([\s\S]*?)<\/a>/g)) add(m[1], m[2].replace(/<[^>]+>/g, ''));
  }
  return out;
}
