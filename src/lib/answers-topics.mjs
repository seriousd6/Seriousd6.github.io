// answers-topics.mjs — the single source for /answers/ topic lists, shared by
// the [slug] page and the letter index.
//
// Nave's Topical Bible ships 5,322 heads but ~650 are verse-less stubs
// (ANXIETY, ABETTING, …) — including some of the most-asked topics. For those,
// this module generates a verse list at build time by scanning the BSB text
// with the SAME matching the runtime search uses: light stemming plus the
// curated synonym table (assets/js/search-synonyms.js). Generated topics are
// flagged so the page can label its source honestly ("matched from the
// Berean Standard Bible text" vs "Nave's Topical Bible").
import fs from 'node:fs';
import { SYNONYMS } from '../../assets/js/search-synonyms.js';
import { stemWord } from '../../assets/js/search-index.js';
import { rankTopicRefs } from './verse-weight.mjs';
import { handedToBiblepedia } from './answers-handover.mjs';

const stem = stemWord;

const STOP = new Set(['the', 'and', 'of', 'in', 'to', 'for', 'with', 'a', 'an', 'or']);

// Curated openers for the modern-question topics: pure text-match ranking
// surfaces wrong-sense hits ("green or red depression" — mildew in walls,
// Leviticus 14) above the verses every pastor would actually name. Pinned
// refs lead the page (validated against the BSB before use); text matches
// fill the rest.
const PINNED = {
  anxiety:     ['Philippians 4:6', '1 Peter 5:7', 'Psalms 94:19', 'Matthew 6:34', 'John 14:27'],
  worry:       ['Matthew 6:25', 'Matthew 6:34', 'Philippians 4:6', '1 Peter 5:7', 'Luke 12:25'],
  depression:  ['Psalms 42:11', 'Psalms 34:18', 'Isaiah 41:10', 'Psalms 40:1', 'Matthew 11:28'],
  loneliness:  ['Genesis 2:18', 'Psalms 68:6', 'Hebrews 13:5', 'Psalms 25:16', 'Isaiah 41:10'],
  stress:      ['Matthew 11:28', 'Philippians 4:6', 'Psalms 55:22', 'John 14:27', 'Isaiah 26:3'],
  fear:        ['Isaiah 41:10', '2 Timothy 1:7', 'Psalms 34:4', 'Joshua 1:9', '1 John 4:18'],
  temptation:  ['1 Corinthians 10:13', 'James 1:12', 'Hebrews 4:15', 'Matthew 26:41'],
  patience:    ['James 1:3', 'Romans 12:12', 'Galatians 6:9', 'Psalms 27:14'],
  healing:     ['Psalms 147:3', 'James 5:16', 'Jeremiah 17:14', '1 Peter 2:24'],
  forgiveness: ['1 John 1:9', 'Ephesians 4:32', 'Colossians 3:13', 'Matthew 6:14'],
  doubt:       ['Mark 9:24', 'James 1:6', 'Matthew 14:31', 'John 20:29'],
  pride:       ['Proverbs 16:18', 'James 4:6', 'Proverbs 11:2', 'Philippians 2:3'],
  jealousy:    ['Proverbs 14:30', 'James 3:16', '1 Corinthians 13:4', 'Galatians 5:26'],
  envy:        ['Proverbs 14:30', 'James 3:16', '1 Corinthians 13:4', 'Psalms 37:1'],
  greed:       ['Luke 12:15', '1 Timothy 6:10', 'Hebrews 13:5', 'Ecclesiastes 5:10'],
  gossip:      ['Proverbs 16:28', 'Proverbs 11:13', 'Ephesians 4:29', 'James 1:26'],
  lying:       ['Proverbs 12:22', 'Colossians 3:9', 'Ephesians 4:25', 'Exodus 20:16'],
  honesty:     ['Ephesians 4:25', 'Proverbs 12:22', 'Colossians 3:9', 'Proverbs 11:3'],
  laziness:    ['Proverbs 13:4', 'Proverbs 6:6', 'Colossians 3:23', '2 Thessalonians 3:10'],
  courage:     ['Joshua 1:9', 'Deuteronomy 31:6', 'Psalms 27:14', '1 Corinthians 16:13'],
  gratitude:   ['1 Thessalonians 5:18', 'Psalms 107:1', 'Colossians 3:17', 'Philippians 4:6'],
  generosity:  ['2 Corinthians 9:7', 'Proverbs 11:25', 'Acts 20:35', 'Luke 6:38'],
  addiction:   ['John 8:36', '1 Corinthians 10:13', '2 Corinthians 5:17', 'Romans 6:14'],
  grief:       ['Matthew 5:4', 'Psalms 34:18', 'Revelation 21:4', '1 Thessalonians 4:13'],
  guilt:       ['Romans 8:1', '1 John 1:9', 'Psalms 103:12', 'Isaiah 1:18'],
  shame:       ['Romans 10:11', 'Psalms 34:5', 'Isaiah 61:7', 'Romans 8:1'],
};

// Subjects people ask about by a name that neither Nave nor the synonym table has. Only the verses are chosen; the
// answer itself belongs to a written answer page.
const ADDED = {
  'second-coming':   ['Matthew 24:30', 'Acts 1:11', '1 Thessalonians 4:16', 'Matthew 24:36', '1 Thessalonians 5:2', '2 Peter 3:10', 'Revelation 1:7', 'Revelation 22:12', 'Titus 2:13', 'Hebrews 9:28', 'John 14:3', 'Mark 13:32', 'Matthew 25:31', '1 John 3:2'],
  'deity-of-christ': ['John 1:1', 'John 10:30', 'John 8:58', 'John 20:28', 'John 5:18', 'Colossians 2:9', 'Titus 2:13', 'Hebrews 1:3', 'Philippians 2:6', 'John 14:9', 'Mark 14:62', 'Romans 9:5', 'John 1:14', 'Isaiah 9:6'],
};

// The written answers (data/answers/written.json, made by scripts/add-answers.py). Each leads its topic's page, and its passages
// come first; a subject no source has gets a page of its own.
const WRITTEN = JSON.parse(fs.readFileSync('./data/answers/written.json', 'utf8'));
export const writtenGroups = WRITTEN.groups;
export const writtenOrder = WRITTEN.answers.map(a => a.slug);
// What the search box on an answers list matches (src/components/AnswerFind.astro): a written answer's question, title and
// Asked phrasings; for a topic, its title.
export const findKey = (...parts) => parts.flat().filter(Boolean).join(' | ').toLowerCase().replace(/[’‘]/g, "'");
export const answerFindKey = (a) => findKey(a.question, a.title, a.asked);
const siteRef = (r) => r.replace(/^Psalm /, 'Psalms ');
for (const a of WRITTEN.answers) PINNED[a.slug] = a.keys.map(siteRef);
const firstVerse = (r) => r.replace(/-[\d:]+$/, '');

function rankWithPins(slug, refs, canon, max) {
  const pins = (PINNED[slug] || []).filter(r => canon.has(firstVerse(r)));
  const pinSet = new Set(pins);
  const rest = [...refs.entries()]
    .filter(([r]) => !pinSet.has(r))
    .sort((a, b) => b[1] - a[1] || canon.get(a[0]) - canon.get(b[0]))
    .map(([r]) => r);
  return [...pins, ...rest].slice(0, max);
}
const MIN_GENERATED = 3;   // fewer text matches than this → no page
const MAX_GENERATED = 40;  // cap a generated topic's verse list

const SPAN = /^(.+ \d+):(\d+)(?:[-–](\d+))?/;
let _cache = null;

export function buildAnswerTopics() {
  if (_cache) return _cache;
  const nave = JSON.parse(fs.readFileSync('./data/topical/nave.json', 'utf8'));
  const books = JSON.parse(fs.readFileSync('./data/bible/books.json', 'utf8'));

  // One pass over the BSB: stem → ordered list of "Book Ch:V" refs.
  const postings = new Map();
  const canon = new Map();   // ref → canonical sequence, for rank tie-breaks
  for (const book of books) {
    const file = `./data/bible/BSB/${book.id}.json`;
    if (!fs.existsSync(file)) continue;
    const chapters = JSON.parse(fs.readFileSync(file, 'utf8')).chapters || {};
    for (const ch of Object.keys(chapters)) {
      for (const v of Object.keys(chapters[ch])) {
        const ref = `${book.name} ${ch}:${v}`;
        canon.set(ref, canon.size);
        const text = String(chapters[ch][v]).replace(/<[^>]+>/g, ' ').toLowerCase().replace(/[‘’]/g, "'");
        const seen = new Set();
        for (const raw of text.split(/[^a-z']+/)) {
          const tok = raw.replace(/^'+|'+$/g, '');
          if (tok.length < 3) continue;
          const st = stem(tok);
          if (seen.has(st)) continue;
          seen.add(st);
          let list = postings.get(st);
          if (!list) postings.set(st, (list = []));
          list.push(ref);
        }
      }
    }
  }

  // ref → weight: verses hit by the word itself outrank synonym-only hits.
  const refsForWord = (word) => {
    const out = new Map();
    const add = (alt, w) => {
      const list = postings.get(stem(alt));
      if (list) for (const r of list) { if (!(out.get(r) >= w)) out.set(r, w); }
    };
    add(word, 2);
    for (const syn of SYNONYMS[word] || []) add(syn, 1);
    return out;
  };

  const topics = [];
  for (const e of nave) {
    if ((e.verses || []).length > 0) {
      topics.push({ slug: e.slug, title: e.title, verses: e.verses, generated: false });
      continue;
    }
    // Verse-less stub: generate from the text. Multi-word titles AND their
    // significant words ("ABEL-SHITTIM" → abel ∧ shittim).
    const words = e.title.toLowerCase().split(/[^a-z]+/).filter(w => w.length >= 3 && !STOP.has(w));
    if (!words.length) continue;
    let refs = null;   // Map ref → summed weight across words (AND)
    for (const w of words) {
      const m = refsForWord(w);
      if (refs === null) { refs = m; continue; }
      const next = new Map();
      for (const [r, w0] of refs) { const w1 = m.get(r); if (w1) next.set(r, w0 + w1); }
      refs = next;
      if (!refs.size) break;
    }
    if (!refs || refs.size < MIN_GENERATED) continue;
    // Curated pins first, then strongest matches (direct-word hits above
    // synonym-only), canonical order within a weight band.
    topics.push({ slug: e.slug, title: e.title, verses: rankWithPins(e.slug, refs, canon, MAX_GENERATED), generated: true });
  }

  // The synonym table names the modern questions people actually type
  // (depression, loneliness, stress, worry…) — most aren't Nave heads at
  // all. Any key without a topic gets a generated page too (adjective
  // variants excluded; their noun form owns the page).
  const VARIANT_KEYS = new Set(['anxious', 'afraid', 'wealth']);
  const have = new Set(topics.map(t => t.slug));
  for (const key of Object.keys(SYNONYMS)) {
    if (have.has(key) || VARIANT_KEYS.has(key)) continue;
    const refs = refsForWord(key);
    if (refs.size < MIN_GENERATED) continue;
    topics.push({ slug: key, title: key.toUpperCase(), verses: rankWithPins(key, refs, canon, MAX_GENERATED), generated: true });
  }

  for (const [slug, refs] of Object.entries(ADDED)) {
    for (const r of refs) if (!canon.has(r)) throw new Error(`answers-topics: ${slug} lists ${r}, which is not in the BSB`);
    if (!have.has(slug)) { topics.push({ slug, title: slug.replace(/-/g, ' ').toUpperCase(), verses: refs, generated: true }); PINNED[slug] = refs; }
  }

  const bySlug = new Map(topics.map(t => [t.slug, t]));
  for (const a of WRITTEN.answers) {
    let t = bySlug.get(a.slug);
    if (!t) topics.push(t = { slug: a.slug, title: a.title.toUpperCase(), verses: a.keys.map(siteRef), generated: true, own: true });
    t.written = a;
  }

  // Nave has a couple of duplicate heads (SIN, REVERENCE); first wins so the
  // page and key.json routes never emit conflicting-path warnings.
  const seenSlugs = new Set();
  _cache = topics.filter(t => !seenSlugs.has(t.slug) && seenSlugs.add(t.slug));

  // `bp`: a one-verse name whose page belongs to Biblepedia (answers-handover.mjs).
  const handed = handedToBiblepedia();
  // `key`: the verses to show first. `verses` keeps the order of its source for the full list.
  for (const t of _cache) {
    t.bp = handed.has(t.slug) ? `/biblepedia/${t.slug}/` : null;
    const pins = (PINNED[t.slug] || []).filter(r => canon.has(firstVerse(r)));
    const words = t.title.toLowerCase().split(/[^a-z]+/).filter(w => w.length >= 3 && !STOP.has(w));
    const stems = new Set(words.flatMap(w => [w, ...(SYNONYMS[w] || [])]).map(stem));
    const says = (text) => text.split(/[^a-z']+/).some(w => stems.has(stem(w)));
    t.pins = pins.length;
    t.key = [];
    // "Mark 9:43" and "Mark 9:43-48" are one answer: the first of two that overlap is kept.
    for (const r of [...pins, ...rankTopicRefs(t.verses, says)]) {
      if (t.key.length >= 40) break;
      const m = SPAN.exec(r), a = m && +m[2], z = m && +(m[3] || m[2]);
      if (!m || !t.key.some(k => { const o = SPAN.exec(k); return o && o[1] === m[1] && a <= +(o[3] || o[2]) && +o[2] <= z; })) t.key.push(r);
    }
  }
  return _cache;
}

// The index by need (data/topical/needs.json): groups of topic pages, each checked against the pages built.
export function topicsByNeed() {
  const all = new Map(buildAnswerTopics().map(t => [t.slug, t]));
  return JSON.parse(fs.readFileSync('./data/topical/needs.json', 'utf8')).groups.map(g => ({
    name: g.name,
    list: g.topics.map(s => {
      const t = all.get(s);
      if (!t || t.bp) throw new Error(`data/topical/needs.json: ${g.name} lists ${s}, which has no Answers page`);
      return t;
    }),
  }));
}
