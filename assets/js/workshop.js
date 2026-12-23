/* workshop.js — Original Languages: the verse page (/ol/verse/) and the word page (/ol/word/).
 *
 * The path decides which of the two it is (_solo). Both show a word with _renderWordStudyPanel.
 * This file began as a translation workshop; its review queue, primers, book study and translation mode are
 * retired (docs/plans/OL-DESK-PLAN.md Phase 4b), and /translation/workshop/ only forwards to these two pages.
 * Decisions readers saved then stay in their browser, unread. The file keeps its name: renaming it buys a
 * reader nothing and would change the offline copy's file list.
 */
'use strict';

import { _resolve, parseRef, loadBooks, loadVersions, loadInterlinear, loadStrongs, loadStrongsBook, loadStrongsCodes, loadBook, ORIGINAL, englishVersion, setVersion, loadCommentary, decorateCatena, COMMENTARY_SOURCES, getCommentarySource, setCommentarySource, loadCrossRefs, parseCrossRefEntry, escHtml } from './core.js';
import {
  _authorFreqCache, _cognatesFamilies, _cognatesIndex, _culturalCache, _debatesByCode, _idiomsData, _idiomsIndex,
  _literaryCache, _otInNtCache, _particlesCache, _semanticCache, _stContextCache, _synthesisCache,
  _loadParticles, _loadLiterary, _loadDebates, _loadCultural, _loadIdioms, _loadCognates, _loadOTinNT,
  _loadAuthorFreq, _loadSemanticFields, _loadSTContext, _loadSynthesis } from './ol-data.js';
import { emitDeskWord } from './desk-frame.js';
import { wireRefLinks } from './wire.js';
import { loadParsing, explainParsing } from './parsing.js';
import { autoTagTermsWhenReady } from './terms.js';
import { lexSlot, fillLexicon } from './lexicon.js';

const SK_DEPTH     = 'bsw_ws_depth';

/* ── Book order (full name → display abbreviation) ─────────── */
const BOOK_ORDER_OT = [
  ['genesis','Gen'],['exodus','Exod'],['leviticus','Lev'],['numbers','Num'],['deuteronomy','Deut'],
  ['joshua','Josh'],['judges','Judg'],['ruth','Ruth'],['1samuel','1Sam'],['2samuel','2Sam'],
  ['1kings','1Kgs'],['2kings','2Kgs'],['1chronicles','1Chr'],['2chronicles','2Chr'],
  ['ezra','Ezra'],['nehemiah','Neh'],['esther','Esth'],['job','Job'],['psalms','Ps'],
  ['proverbs','Prov'],['ecclesiastes','Eccl'],['songofsolomon','Song'],['isaiah','Isa'],
  ['jeremiah','Jer'],['lamentations','Lam'],['ezekiel','Ezek'],['daniel','Dan'],
  ['hosea','Hos'],['joel','Joel'],['amos','Amos'],['obadiah','Obad'],['jonah','Jonah'],
  ['micah','Mic'],['nahum','Nah'],['habakkuk','Hab'],['zephaniah','Zeph'],
  ['haggai','Hag'],['zechariah','Zech'],['malachi','Mal'],
];
const BOOK_ORDER_NT = [
  ['matthew','Matt'],['mark','Mark'],['luke','Luke'],['john','John'],['acts','Acts'],
  ['romans','Rom'],['1corinthians','1Cor'],['2corinthians','2Cor'],['galatians','Gal'],
  ['ephesians','Eph'],['philippians','Phil'],['colossians','Col'],['1thessalonians','1Th'],
  ['2thessalonians','2Th'],['1timothy','1Tim'],['2timothy','2Tim'],['titus','Tit'],
  ['philemon','Phm'],['hebrews','Heb'],['james','Jas'],['1peter','1Pet'],['2peter','2Pet'],
  ['1john','1Jn'],['2john','2Jn'],['3john','3Jn'],['jude','Jude'],['revelation','Rev'],
];
// INTENT: O(1) NT book membership test derived from BOOK_ORDER_NT so that language
//   detection in _studyPassage() stays in sync with the book-order definition above.
// CHANGE? If a book is added to BOOK_ORDER_NT, this Set updates automatically.
const NT_BOOKS = new Set(BOOK_ORDER_NT.map(function([id]) { return id; }));

/* ── Module state ──────────────────────────────────────────── */

// INTENT: Passage study mode state — when true, column 2 shows interlinear tiles
//   instead of the vocabulary queue. Depth and translationMode apply to the dossier.
// CHANGE? If additional passage-mode views are added (SW-B/C/D), extend _passageRef
//   to carry chapter range info so tabs can query the right data.
// VERIFY: Type "John 1:1" in the passage input, click Study → sw-passage-view is
//   shown, ws-browse-panel is hidden, tiles appear.
let _passageMode     = false;
let _studyMode       = 'verse';   // 'verse' (the verse page) | 'word' (the word page)
let _passageRef      = null;      // parsed ref object (bookId, ch, v, endCh, endV)
let _depth           = 2;         // 1=Reader, 2=Student, 3=Scholar
let _lastWordCode    = null;      // last word opened in verse mode (for dossier tab re-render)
let _originalWordOrder = true;  // when true, Hebrew tiles flow RTL (original language direction)

// P21 Phase 1 (docs/plans/OL-DESK-PLAN.md): the OL reference caches and their loaders
// moved to ol-data.js so the coming /ol/ desk pages share one data layer.
let _interData      = null; // last-loaded interlinear book data; set by _studyPassage, read by the verse bar and clause view

// INTENT: Vocabulary flashcard state for SW-N. Deck is a Set of Strong's codes persisted
//   in localStorage; progress tracks SRS due-dates and intervals per code.
//   _fcQueue is the list of due codes for the current flashcard session (rebuilt on open).
// CHANGE? If localStorage keys change (SK_FC_DECK, SK_FC_PROGRESS), migrate old data.
// VERIFY: Add G3056 to deck (☆→★), open flashcards → λόγος appears as due card.
const SK_FC_DECK     = 'bsw_ws_fc_deck';      // JSON: { greek: [...], hebrew: [...] }
const SK_FC_PROGRESS = 'bsw_ws_fc_progress';  // JSON: { code: { due, interval, ease } }
// INTENT: FC_INTERVALS are seed intervals for the first review only.
//   After the first rating, _fcRate() computes subsequent intervals using the ease factor
//   (SM-2-style): Good = prev_interval × ease; Easy = prev_interval × ease × 1.3.
const FC_INTERVALS   = { again: 1, hard: 3, good: 7, easy: 21 };  // first-review seeds only
let _fcDeck    = { greek: new Set(), hebrew: new Set() };  // loaded from localStorage on init
let _fcProgress = {};   // code → { due: ISO string, interval: days }
let _fcQueue   = [];    // current session due codes (shuffled)
let _fcIdx     = 0;     // position in _fcQueue
let _fcReviewed = 0;    // count reviewed this session

/* ── DOM refs ──────────────────────────────────────────────── */
let $layout;

/* ── SW-B: Grammar Significance section ───────────────────── */
// INTENT: Build the Grammar Significance HTML for the dossier. If the word is a
//   recognized discourse particle, show a function card explaining what it does
//   in plain English. If it is a verb or noun, show applicable morphology notes
//   from the preloaded morphology-significance cache (best-effort; may be empty).
// CHANGE? If particle/morphology JSON schemas change, update field references here.
//   If new POS categories are added, extend the POS → morph-key mapping below.
// VERIFY: Click G1063 (γάρ) → "Ground / Reason" card appears in red/amber with
//   plain explanation. Click G3056 (λόγος, noun) → morphology section shows genitive
//   and dative case notes. Click G3004 (λέγω, verb) → aspect notes appear.
function _renderGrammarSection(code, lang) {
  const particles = _particlesCache[lang] || {};
  const particle  = particles[code];

  let inner = '';

  // ── Particle function card
  if (particle) {
    inner += '<div class="sw-particle-card sw-particle--' + particle.function + '" style="border-color:currentColor">'
      + '<div class="sw-particle-card__fn">'
      + '<span class="sw-particle-card__word">' + _esc(particle.word) + '</span>'
      + '<strong>' + _esc(particle.function_label) + '</strong>'
      + '</div>'
      + '<p class="sw-particle-card__plain">' + _esc(particle.plain) + '</p>';
    if (particle.example) {
      inner += '<div class="sw-particle-card__example">'
        + '<span class="sw-particle-card__example-ref">' + _esc(particle.example.ref) + '</span>'
        + _esc(particle.example.note)
        + '</div>';
    }
    inner += '</div>';
  }

  if (!inner) return '';

  return '<div class="sw-grammar-section" data-depth-min="1">'
    + '<div class="sw-grammar-section__title">Grammar Significance</div>'
    + inner
    + '</div>';
}

// INTENT: Render a compact book-distribution heat map so the user can see at a glance
//   where a word clusters (e.g. a Pauline hapax vs. a synoptic staple) before setting defaults.
// CHANGE? If BOOK_ORDER_OT / BOOK_ORDER_NT are changed, the cells rendered here will shift order.
// VERIFY: Open a high-frequency entry (e.g. G3056 λόγος); OT and NT rows should show coloured
//   cells for every book with occurrences; hover titles should show book abbreviation + count.
function _renderBookDistribution(bookFreq, lang) {
  if (!bookFreq || !Object.keys(bookFreq).length) return '';
  const max = Math.max(...Object.values(bookFreq), 1);
  const cell = ([key, abbr]) => {
    const n = bookFreq[key] || 0;
    if (!n) return `<span class="ws-bdist-cell ws-bdist-cell--zero" title="${abbr}"></span>`;
    const intensity = Math.ceil((n / max) * 4); // 1–4 heat levels
    return `<span class="ws-bdist-cell ws-bdist-cell--h${intensity}" title="${abbr}: ${n}×"></span>`;
  };
  const showOT = lang === 'hebrew' || Object.keys(bookFreq).some(k => BOOK_ORDER_OT.some(([bk]) => bk === k && bookFreq[bk] > 0));
  const showNT = lang === 'greek'  || Object.keys(bookFreq).some(k => BOOK_ORDER_NT.some(([bk]) => bk === k && bookFreq[bk] > 0));
  let html = '<div class="ws-section ws-section--bdist" data-depth-min="2"><div class="ws-section-title">Bible Distribution</div><div class="ws-bdist">';
  if (showOT) html += `<div class="ws-bdist-row"><span class="ws-bdist-label">OT</span><div class="ws-bdist-cells">${BOOK_ORDER_OT.map(cell).join('')}</div></div>`;
  if (showNT) html += `<div class="ws-bdist-row"><span class="ws-bdist-label">NT</span><div class="ws-bdist-cells">${BOOK_ORDER_NT.map(cell).join('')}</div></div>`;
  html += '</div></div>';
  return html;
}

// INTENT: Render the LXX Bridge as a concise set of Greek-rendering chips for a Hebrew entry,
//   showing frequency and a note explaining what the Greek choice captures vs. misses.
//   Evidence that the semantic range problem is ancient — the LXX translators faced it too.
// CHANGE? If lxx_bridge schema changes in build-lxx-bridge.py (field names: greek_code,
//   greek_lemma, frequency, note), update the template literals here.
// VERIFY: Open H2617 (חֶסֶד) — LXX Bridge section shows ἔλεος chip (170×) as dominant,
//   χάρις (12×) secondary, each with a note. Section title and layout match ws-lxx-bridge CSS.
function _renderLxxBridge(bridge) {
  if (!bridge || !bridge.length) return '';
  var items = bridge.map(function(p) {
    return '<div class="ws-lxx-pair">'
      + '<span class="ws-lxx-pair__lemma">' + _esc(p.greek_lemma || '') + '</span>'
      + '<span class="ws-lxx-pair__code">'  + _esc(p.greek_code  || '') + '</span>'
      + (p.frequency ? '<span class="ws-lxx-pair__freq">' + p.frequency + '×</span>' : '')
      + (p.note      ? '<span class="ws-lxx-pair__note">' + _esc(p.note) + '</span>'      : '')
      + '</div>';
  }).join('');
  return '<div class="ws-section ws-section--lxx" data-depth-min="3">'
    + '<div class="ws-section-title">LXX Bridge <span class="ws-section-note">— how Septuagint translators rendered this word</span></div>'
    + '<div class="ws-lxx-bridge">' + items + '</div>'
    + '</div>';
}

/* ── Utility ───────────────────────────────────────────────── */
// Use the shared escaper from core.js (imported above) rather than a local duplicate.
// escHtml also escapes single quotes and guards null; aliased so existing _esc() calls stand.
var _esc = escHtml;

function _initDepth() {
  const raw = localStorage.getItem(SK_DEPTH);
  try { _depth = parseInt(raw, 10) || 2; } catch { _depth = 2; }
  if (_depth < 1 || _depth > 3) _depth = 2;
  _applyDepth(_depth);
}

function _applyDepth(level) {
  _depth = level;
  try { localStorage.setItem(SK_DEPTH, String(level)); } catch (e) {}
  const page = document.querySelector('.ws-page');
  if (page) {
    page.classList.remove('sw-depth-1', 'sw-depth-2', 'sw-depth-3');
    page.classList.add('sw-depth-' + level);
  }
  // Update depth toggle buttons
  document.querySelectorAll('.sw-depth-btn').forEach(function (btn) {
    btn.classList.toggle('sw-depth-btn--active', parseInt(btn.dataset.depth, 10) === level);
  });
}

/* ── Passage study mode (SW-A) ─────────────────────────────── */

// INTENT: Render the "Word Family" section for the dossier (SW-H). Looks up the clicked
//   code in _cognatesIndex to find its root, then finds the full family in _cognatesFamilies.
//   Each family member renders as a clickable chip — click navigates to that word's dossier.
//   Shows the root meaning callout to make the etymology visually prominent.
// CHANGE? If chip click behavior should differ (e.g. open in a new panel), update the
//   onclick handler on .sw-cognate-chip. If max chips should change, adjust the slice limit.
// VERIFY: Click H3519 (כָּבוֹד) → "Word Family" shows root H3513 callout "כָּבַד — heavy/honor"
//   + chips for all family members. Click a chip → dossier navigates to that entry.
//   Click G25 (ἀγαπάω) → family shows G26 ἀγάπη and G27 ἀγαπητός chips.
function _renderCognateSection(code) {
  var prefix = code.startsWith('G') ? 'G' : 'H';
  var index  = _cognatesIndex[prefix];
  var fams   = _cognatesFamilies[prefix];
  if (!index || !fams) return '';  // data not loaded (shouldn't happen — pre-warmed)

  var rootCode = index[code];
  if (!rootCode) return '';  // not in any family

  // Find the family object
  var family = null;
  for (var i = 0; i < fams.length; i++) {
    if (fams[i].root === rootCode) { family = fams[i]; break; }
  }
  if (!family || family.members.length < 2) return '';

  // Build chip HTML — members sorted by is_root first, then others
  var rootMember  = family.members.find(function(m) { return m.is_root; }) || family.members[0];
  var selfMember  = family.members.find(function(m) { return m.code === code && !m.is_root; });

  function chip(m) {
    var isActive = m.code === code ? ' sw-cognate-chip--active' : '';
    var isRoot   = m.is_root       ? ' sw-cognate-chip--root'   : '';
    return '<span class="sw-cognate-chip' + isActive + isRoot + '" data-code="' + _esc(m.code) + '" title="' + _esc(m.gloss) + '" role="button" tabindex="0">'
      + '<span class="sw-cognate-chip__lemma">' + _esc(m.lemma) + '</span>'
      + '<span class="sw-cognate-chip__gloss">' + _esc(m.gloss.split(',')[0]) + '</span>'
      + '<span class="sw-cognate-chip__code">' + _esc(m.code) + '</span>'
      + '</span>';
  }

  // Show root callout + all chips (cap at 12 members to keep dossier scannable)
  var shown = family.members.slice(0, 12);
  if (selfMember && shown.indexOf(selfMember) < 0) shown[11] = selfMember;
  var allChips = shown.map(chip).join('');

  var rootCallout = '<div class="sw-cognate-root-callout">'
    + '<span class="sw-cognate-root-callout__lemma">' + _esc(rootMember.lemma) + '</span>'
    + (rootMember.translit ? '<span class="sw-cognate-root-callout__translit">' + _esc(rootMember.translit) + '</span>' : '')
    + ' <span class="sw-cognate-root-callout__dash">—</span> '
    + '<span class="sw-cognate-root-callout__meaning">' + _esc(family.root_meaning) + '</span>'
    + '</div>';

  return '<div class="ws-section sw-cognate-section" data-depth-min="2">'
    + '<div class="ws-section-title">Word Family <span class="ws-section-note">— derived from one root, according to Strong’s</span></div>'
    + rootCallout
    + '<div class="sw-cognate-chips">' + allChips + '</div>'
    + '</div>';
}

// INTENT: Find quotation entries relevant to the current passage (NT side) or the OT ref
//   being studied. In passage mode, matches any quotation whose nt_ref overlaps with the
//   current study passage range. Returns array of matching quotation objects.
// CHANGE? If _passageRef format changes, update the ch/v comparison logic here.
// VERIFY: Study Matt 1:23 → _findRelevantQuotations() returns the Isa 7:14 entry.
//   Study John 1:1-18 → no OT-in-NT entries (John 1 has no explicit formal quotations).
function _findRelevantQuotations() {
  if (!_otInNtCache || !_passageRef) return [];
  var results = [];
  _otInNtCache.forEach(function(q) {
    var parsed = parseRef(q.nt_ref);
    if (!parsed) return;
    if (parsed.bookId !== _passageRef.bookId) return;
    // Check verse overlap
    var qCh = parsed.ch;
    var qV  = parsed.v;
    if (qCh < _passageRef.ch || qCh > _passageRef.endCh) return;
    if (qCh === _passageRef.ch && qV < _passageRef.v) return;
    if (qCh === _passageRef.endCh && qV > _passageRef.endV) return;
    results.push(q);
  });
  return results;
}

// INTENT: Render the OT-in-NT three-column comparison panel for the passage view.
//   Shows all formal quotations in the current passage with MT | LXX | NT columns,
//   key differences highlighted, and an interpretation note.
//   Called from _renderPassageTiles() (or _studyPassage) after tiles are rendered.
// CHANGE? If the passage tab system is refactored, move this rendering to the Intertextual tab.
//   If quotations.json gains more fields (e.g. commentary_refs), add them here.
// VERIFY: Study Matt 1:22-23 → "Intertextual" tab → OT-in-NT panel shows Isa 7:14 with
//   three columns, עַלְמָה/παρθένος difference card highlighted gold, fulfillment type badge.
function _renderOTinNTPanel(quotations) {
  if (!quotations || !quotations.length) return '';

  var typeLabels = {
    'direct-predictive':     { label: 'Direct prediction', cls: 'sw-nt-type--direct' },
    'typological':           { label: 'Typological',        cls: 'sw-nt-type--typology' },
    'typological-predictive':{ label: 'Typological + predictive', cls: 'sw-nt-type--both' },
    'applicational':         { label: 'Applicational',      cls: 'sw-nt-type--apply' },
    'scriptural-proof':      { label: 'Cited as Scripture', cls: 'sw-nt-type--apply' },
  };

  var html = '<div class="sw-ot-in-nt-panel">';
  html += '<div class="ws-section-title">OT Quotations in This Passage</div>';

  quotations.forEach(function(q) {
    var typeInfo = typeLabels[q.fulfillment_type] || { label: q.fulfillment_type, cls: '' };
    html += '<div class="sw-ot-block">';

    // Header
    html += '<div class="sw-ot-block__header">'
      + '<span class="sw-ot-block__refs"><a class="ref" data-ref="' + _esc(q.nt_ref) + '">' + _esc(q.nt_ref) + '</a>'
      + ' ← <a class="ref" data-ref="' + _esc(q.ot_ref) + '">' + _esc(q.ot_ref) + '</a></span>'
      + (q.quotation_marker ? '<span class="sw-ot-block__marker">"' + _esc(q.quotation_marker) + '"</span>' : '')
      + '<span class="sw-ot-type-badge ' + typeInfo.cls + '">' + typeInfo.label + '</span>'
      + '</div>';

    // Three-column compare (only entries that carry the original texts; Step 10's drafted
    // entries carry Brenton's English of the Greek Old Testament instead)
    if (q.lxx_english && !q.lxx_greek) html += '<div class="sw-ot-block__note"><strong>Greek OT' +
      (q.lxx_ref ? ' (' + _esc(q.lxx_ref) + ')' : '') + ', Brenton:</strong> ' + _esc(q.lxx_english) + '</div>';
    if (q.mt_hebrew || q.lxx_greek || q.nt_greek) html += '<div class="sw-triple-compare">'
      + '<div class="sw-triple-col sw-triple-col--mt"><div class="sw-triple-col__header">Hebrew MT</div>'
      + '<div class="sw-triple-col__text sw-triple-col__text--heb">' + _esc(q.mt_hebrew || '—') + '</div></div>'
      + '<div class="sw-triple-col sw-triple-col--lxx"><div class="sw-triple-col__header">Greek LXX</div>'
      + '<div class="sw-triple-col__text">' + _esc(q.lxx_greek || '—') + '</div></div>'
      + '<div class="sw-triple-col sw-triple-col--nt"><div class="sw-triple-col__header">NT Text</div>'
      + '<div class="sw-triple-col__text">' + _esc(q.nt_greek || '—') + '</div></div>'
      + '</div>';

    // Key differences
    if (q.key_differences && q.key_differences.length) {
      html += '<div class="sw-ot-diffs">';
      q.key_differences.forEach(function(diff) {
        html += '<div class="sw-diff-highlight"><span class="sw-diff-highlight__word">' + _esc(diff.word) + '</span>'
          + '<span class="sw-diff-highlight__note">' + _esc(diff.note) + '</span></div>';
      });
      html += '</div>';
    }

    // Interpretation note
    if (q.interpretation_note) {
      html += '<div class="sw-ot-block__note">' + _esc(q.interpretation_note) + '</div>';
    }

    html += '</div>';
  });

  html += '</div>';
  return html;
}

// INTENT: Render the Author Frequency section (SW-J) in the dossier. Shows per-author
//   normalized rates as a small heat map with peak-author badge. Only rendered at Student+.
//   Authors with zero rate are hidden to keep the display compact.
// CHANGE? If author group labels change in build-author-frequencies.py, update NT_AUTHORS
//   and OT_AUTHORS maps here so labels match the JSON keys.
// VERIFY: Click G1343 (δικαιοσύνη) → Paul has highlighted peak badge; relative rates visible.
function _renderAuthorFreqSection(code, lang) {
  var key    = lang === 'greek' ? 'greek' : 'hebrew';
  var cache  = _authorFreqCache[key];
  if (!cache) return '';
  var entry  = cache[code];
  if (!entry || !entry.rates) return '';

  var NT_AUTHORS = ['Paul', 'John', 'Luke', 'Matthew', 'Mark', 'Peter', 'Hebrews', 'James', 'Jude'];
  var OT_AUTHORS = ['Moses', 'Historical', 'Wisdom', 'Major', 'Minor'];
  var authors    = lang === 'greek' ? NT_AUTHORS : OT_AUTHORS;

  var maxRate = Math.max.apply(null, Object.values(entry.rates));
  if (maxRate === 0) return '';

  var cells = '';
  authors.forEach(function(author) {
    var rate = entry.rates[author] || 0;
    if (!rate) return;
    var intensity = Math.ceil((rate / maxRate) * 4);
    var isPeak    = author === entry.peak;
    cells += '<div class="sw-author-cell' + (isPeak ? ' sw-author-cell--peak' : '') + '" title="' + _esc(author) + ': ' + rate.toFixed(2) + '/1000 words">'
      + '<div class="sw-author-cell__bar sw-author-heat--' + intensity + '"></div>'
      + '<span class="sw-author-cell__label">' + _esc(author) + '</span>'
      + (isPeak ? '<span class="sw-author-cell__peak-badge">★</span>' : '')
      + '</div>';
  });

  if (!cells) return '';
  return '<div class="ws-section sw-author-freq-section" data-depth-min="2">'
    + '<div class="ws-section-title">Author Frequency <span class="ws-section-note">— normalized per 1,000 words</span></div>'
    + '<div class="sw-author-grid">' + cells + '</div>'
    + '</div>';
}

// INTENT: Render the Semantic Neighborhood section (SW-I) in the dossier. Shows the top
//   PMI co-occurring words as clickable chips — clicking navigates to that word's dossier.
//   Rendered at Scholar depth only since PMI requires interpretation to use correctly.
// CHANGE? If the co-count threshold should appear in the display, add it to the chip title.
//   If chip click should also update the queue highlight, call _renderQueueActive() after.
// VERIFY: Click H2617 (חֶסֶד hesed) → "Semantic Neighborhood" chips include אֱמֶת, אֱמוּנָה.
//   Click one of those chips → dossier navigates to that entry.
function _renderSemanticSection(code, lang, dict) {
  var key      = lang === 'greek' ? 'greek' : 'hebrew';
  var cache    = _semanticCache[key];
  if (!cache) return '';
  var neighbors = cache[code];
  if (!neighbors || !neighbors.length) return '';

  var html = '<div class="ws-section sw-semantic-section" data-depth-min="3">'
    + '<div class="ws-section-title">Semantic Neighborhood <span class="ws-section-note">— words that travel together in the corpus (PMI)</span></div>'
    + '<div class="sw-semantic-chips">';

  // Show top 8 neighbors
  var topN = neighbors.slice(0, 8);
  topN.forEach(function(n) {
    var entry = dict && dict[n.code];
    var lemma = entry ? (entry.lemma || '') : '';
    var gloss = entry ? (entry.gloss || '').split(',')[0] : n.code;
    html += '<span class="sw-semantic-chip" data-code="' + _esc(n.code) + '" role="button" tabindex="0"'
      + ' title="' + _esc(n.code) + ' ' + _esc(lemma) + ' — PMI ' + n.pmi + '">'
      + (lemma ? '<span class="sw-semantic-chip__lemma">' + _esc(lemma) + '</span>' : '')
      + '<span class="sw-semantic-chip__gloss">' + _esc(gloss) + '</span>'
      + '<span class="sw-semantic-chip__code">' + _esc(n.code) + '</span>'
      + '</span>';
  });

  html += '</div>'
    + '<p class="sw-semantic-note">PMI = pointwise mutual information. Higher = these words co-occur more than random chance across the biblical corpus.</p>'
    + '</div>';
  return html;
}

// INTENT: Render the "Second Temple Context" dossier section for a clicked Strong's code.
//   Finds all context entries where strongs_keys[] includes the code. If the current passage
//   is active, also includes entries whose trigger_passages overlap with the passage.
//   Rendered at Scholar depth (data-depth-min="3") since this is specialist background.
// CHANGE? If this should show at Student depth for key entries, change data-depth-min to "2".
//   If the section should appear only in passage mode, add a _passageMode guard.
// VERIFY: Click G3056 (λόγος) → "Second Temple Context" card appears with Philo entry.
//   Click G5207 (υἱός) → Son of Man (1 Enoch) and son-of-x idiom context entries appear.
function _renderSTContext(code) {
  if (!_stContextCache || !_stContextCache.length) return '';

  // Find entries matching this Strong's code
  var matches = _stContextCache.filter(function(e) {
    return (e.strongs_keys || []).indexOf(code) >= 0;
  });

  // Also include trigger_passages matches if in passage mode
  if (_passageRef) {
    _stContextCache.forEach(function(e) {
      if (matches.indexOf(e) >= 0) return;  // already in
      var tps = e.trigger_passages || [];
      for (var i = 0; i < tps.length; i++) {
        var parsed = parseRef(tps[i]);
        if (!parsed) continue;
        if (parsed.bookId !== _passageRef.bookId) continue;
        if (parsed.ch < _passageRef.ch || parsed.ch > _passageRef.endCh) continue;
        matches.push(e);
        break;
      }
    });
  }

  if (!matches.length) return '';

  var html = '<div class="ws-section sw-st-section" data-depth-min="3">'
    + '<div class="ws-section-title">Second Temple Context <span class="ws-section-note">— Jewish background for this word/passage</span></div>';

  matches.forEach(function(e) {
    html += '<div class="sw-st-card">'
      + '<div class="sw-st-card__header">'
      + '<span class="sw-st-source-chip">' + _esc(e.source) + '</span>'
      + '<span class="sw-st-work">' + _esc(e.source_work || '') + '</span>'
      + (e.source_date ? '<span class="sw-st-date">' + _esc(e.source_date) + '</span>' : '')
      + '</div>'
      + '<p class="sw-st-context">' + _esc(e.context) + '</p>'
      + '<p class="sw-st-significance">' + _esc(e.significance) + '</p>'
      + (e.representative_quote
          ? '<blockquote class="sw-st-quote">' + _esc(e.representative_quote) + '</blockquote>'
          : '')
      + '</div>';
  });

  html += '</div>';
  return html;
}

// INTENT: Check whether a debate's trigger_passages overlap with the current study passage.
//   Returns the matching trigger refs as strings (for display), or all triggers if no passage active.
// CHANGE? If _passageRef format changes (bookId/ch/v/endCh/endV), update comparison logic here.
// VERIFY: Study Rom 3:22 → πίστις Χριστοῦ debate shows "Active in this passage: Rom 3:22".
//   Study John 1 → pistis-christou debate does NOT appear (no trigger matches).
function _debateTriggerMatches(debate) {
  if (!_passageRef) return debate.trigger_passages || [];  // browse mode: show all triggers
  var matches = [];
  (debate.trigger_passages || []).forEach(function(trigStr) {
    var parsed = parseRef(trigStr);
    if (!parsed) return;
    if (parsed.bookId !== _passageRef.bookId) return;
    if (parsed.ch < _passageRef.ch || parsed.ch > _passageRef.endCh) return;
    if (parsed.ch === _passageRef.ch && parsed.v < _passageRef.v) return;
    if (parsed.ch === _passageRef.endCh && parsed.v > _passageRef.endV) return;
    matches.push(trigStr);
  });
  return matches;
}

// INTENT: Build the Contested Interpretation HTML for the dossier. If the clicked
//   word's code appears in any debate's strongs_keys AND the current passage contains
//   a trigger reference (or no passage is active), render a two-position debate card.
//   Shows position labels, renderings, named proponents, and why-it-matters callout.
// CHANGE? If the grammar-debates.json schema changes (position_c added, field renames),
//   update the HTML generation loop here. If the section should only show in Scholar depth,
//   add data-depth-min="3" to the wrapper.
// VERIFY: Study Gal 2:16 → click G4102 → "Contested Interpretation" card with πίστις
//   Χριστοῦ debate, both positions, proponents, and why-it-matters callout.
//   Study John 1:1 → click G2316 → θεὸς ἦν ὁ λόγος debate card appears.
function _renderDebateSection(code) {
  const debates = _debatesByCode[code];
  if (!debates || !debates.length) return '';

  const STATUS_LABELS = {
    'major-debate': { label: 'Major ongoing debate', cls: 'sw-debate-status--major' },
    'moderate':     { label: 'Significant debate',   cls: 'sw-debate-status--moderate' },
    'settled':      { label: 'Largely settled',      cls: 'sw-debate-status--settled' },
  };

  let html = '';
  debates.forEach(function(debate) {
    const triggers = _debateTriggerMatches(debate);
    // In passage mode, only show if there's a trigger match in the current passage
    if (_passageRef && triggers.length === 0) return;

    const status = STATUS_LABELS[debate.scholarly_status] || { label: debate.scholarly_status, cls: '' };
    const positions = [debate.position_a, debate.position_b, debate.position_c].filter(Boolean);

    html += '<div class="sw-debate-card" data-debate-id="' + _esc(debate.id) + '">'
      + '<div class="sw-debate-card__header">'
      + '<span class="sw-debate-card__icon">⚖</span>'
      + '<div class="sw-debate-card__title">' + _esc(debate.label) + '</div>'
      + '<span class="sw-debate-status ' + status.cls + '">' + _esc(status.label) + '</span>'
      + '</div>';

    if (debate.construction) {
      html += '<div class="sw-debate-card__construction">Construction: <em>' + _esc(debate.construction) + '</em></div>';
    }

    if (triggers.length > 0) {
      html += '<div class="sw-debate-card__triggers">Active in this passage: '
        + triggers.map(function(t) { return '<span class="sw-debate-trigger-ref">' + _esc(t) + '</span>'; }).join(', ')
        + '</div>';
    }

    html += '<div class="sw-debate-positions">';
    positions.forEach(function(pos, i) {
      const letters = ['A', 'B', 'C'];
      html += '<div class="sw-debate-position">'
        + '<div class="sw-debate-position__header">'
        + '<span class="sw-debate-position__letter">' + letters[i] + '</span>'
        + '<span class="sw-debate-position__label">' + _esc(pos.label) + '</span>'
        + '</div>'
        + '<div class="sw-debate-position__rendering">&ldquo;' + _esc(pos.rendering) + '&rdquo;</div>'
        + '<p class="sw-debate-position__arg">' + _esc(pos.argument) + '</p>';
      if (pos.proponents && pos.proponents.length) {
        html += '<div class="sw-debate-position__proponents">'
          + pos.proponents.map(function(p) {
              return '<span class="sw-proponent-chip">' + _esc(p) + '</span>';
            }).join('')
          + '</div>';
      }
      html += '</div>';
    });
    html += '</div>'; // .sw-debate-positions

    if (debate.why_it_matters) {
      html += '<div class="sw-debate-card__why"><strong>Why it matters:</strong> ' + _esc(debate.why_it_matters) + '</div>';
    }

    html += '</div>'; // .sw-debate-card
  });

  if (!html) return '';
  return '<div class="ws-section sw-debates-section" data-depth-min="2"><div class="ws-section-title">Contested Interpretation</div>' + html + '</div>';
}

// INTENT: Build the "Idiom Alert" dossier section for a clicked Strong's code.
//   If the code appears in _idiomsIndex, renders a card for each matching idiom entry
//   explaining what the idiom means and why English readers miss it. Returns '' if
//   no idioms match or if idiom data is not yet loaded.
// CHANGE? If idioms.json schema changes (cultural_meaning, plain_english, key_passages
//   fields), update the HTML template below. If this section should be depth-gated,
//   add data-depth-min="2" to the wrapper div.
// VERIFY: Study John 1 → click G5207 (υἱός) → "Idiom Alert" section appears with
//   "Son of X / Children of X" and "Son of Man" cards, each with plain-English explanation.
function _renderIdiomAlertSection(code) {
  if (!_idiomsIndex || !_idiomsData) return '';
  const ids = _idiomsIndex[code];
  if (!ids || !ids.length) return '';

  let html = '';
  ids.forEach(function(id) {
    const idiom = _idiomsData[id];
    if (!idiom) return;
    html += '<div class="sw-idiom-alert-card">';
    html += '<div class="sw-idiom-alert-card__phrase">' + _esc(idiom.phrase) + '</div>';
    if (idiom.plain_english) {
      html += '<div class="sw-idiom-alert-card__plain">' + _esc(idiom.plain_english) + '</div>';
    }
    if (idiom.cultural_meaning) {
      html += '<details class="sw-idiom-details"><summary>Full cultural explanation</summary>'
        + '<p class="sw-idiom-details__body">' + _esc(idiom.cultural_meaning) + '</p>';
      if (idiom.significance) {
        html += '<p class="sw-idiom-details__sig"><strong>Significance:</strong> ' + _esc(idiom.significance) + '</p>';
      }
      html += '</details>';
    }
    if (idiom.key_passages && idiom.key_passages.length) {
      html += '<div class="sw-idiom-alert-card__refs">Key passages: '
        + idiom.key_passages.map(function(r) {
            return '<a class="ref" data-ref="' + _esc(r) + '">' + _esc(r) + '</a>';
          }).join(' · ')
        + '</div>';
    }
    html += '</div>'; // .sw-idiom-alert-card
  });

  if (!html) return '';
  return '<div class="ws-section sw-idiom-alert-section" data-depth-min="1">'
    + '<div class="ws-section-title">Idiom Alert <span class="ws-section-note">— culturally loaded expression</span></div>'
    + html
    + '</div>';
}

// INTENT: Collect all idioms triggered by Strong's codes in the current passage tiles
//   and return HTML for a collapsible panel shown above the tiles. Each matching idiom
//   gets a compact chip in the panel; clicking one opens its details inline.
//   Returns '' if no idioms match any token in the passage or if idioms not loaded.
// CHANGE? If _renderPassageTiles HTML structure changes (tile data-strongs attribute),
//   the caller in _renderPassageTiles must still pass the collected code set.
// VERIFY: Study John 1:1-18 → collapsible "Idioms in This Passage" panel above tiles
//   shows chips for at least "Son of Man" and "Son of X" (G5207 appears in verse 51 if
//   in range, or G3056 Logos). Panel can be opened/closed via the details element.
function _renderPassageIdioms(codesInPassage) {
  if (!_idiomsIndex || !_idiomsData) return '';
  const seen = {};   // idiom id → true (dedup across multiple code triggers)
  codesInPassage.forEach(function(code) {
    const ids = _idiomsIndex[code];
    if (ids) ids.forEach(function(id) { seen[id] = true; });
  });
  const ids = Object.keys(seen);
  if (!ids.length) return '';

  let html = '<details class="sw-idiom-panel"><summary class="sw-idiom-panel__summary">'
    + '<span class="sw-idiom-panel__badge">' + ids.length + '</span>'
    + ' Idiom' + (ids.length > 1 ? 's' : '') + ' in This Passage'
    + '</summary><div class="sw-idiom-panel__body">';

  ids.forEach(function(id) {
    const idiom = _idiomsData[id];
    if (!idiom) return;
    html += '<div class="sw-idiom-panel__item">'
      + '<div class="sw-idiom-panel__item-phrase">' + _esc(idiom.phrase) + '</div>'
      + '<div class="sw-idiom-panel__item-plain">' + _esc(idiom.plain_english || idiom.cultural_meaning || '') + '</div>'
      + '</div>';
  });

  html += '</div></details>';
  return html;
}

// INTENT: Show passage tiles within verse-mode container; hide browse and empty-state panels.
// CHANGE? If new panels are added to sw-verse-mode, add them to the hidden list here.
// VERIFY: Study John 1:1 → tiles appear; browse panel and empty state are hidden.
function _switchToPassageMode() {
  _passageMode = true;
  document.getElementById('sw-verse-empty').hidden   = true;
  document.getElementById('sw-passage-view').hidden  = false;
}

// INTENT: Return to the empty / entry state when a passage is closed.
//   Browse vocabulary has been replaced by the Word Study dictionary tab,
//   so closing a passage now returns to the blank entry prompt.
// CHANGE? If a new landing state is added to sw-verse-mode, show it here instead.
// VERIFY: Study John 1:1 → click ✕ Close → passage hides, entry prompt shows.
function _switchToBrowseMode() {
  _passageMode = false;
  document.getElementById('sw-passage-view').hidden     = true;
  document.getElementById('sw-verse-empty').hidden      = false;
  const actionsBar = document.getElementById('sw-passage-actions');
  if (actionsBar) actionsBar.hidden = true;
}

// INTENT: Navigate to the verse immediately before or after the currently loaded passage.
//   Uses _interData chapter keys to find chapter boundaries (no separate fetch needed).
//   Stops at the first/last verse of the book rather than overflowing into the next book.
// CHANGE? If _passageRef or _interData structure changes, update chapter/verse lookup here.
// VERIFY: Study John 1:51 → click Next → John 2:1 loads. Study John 1:1 → click Prev → button does nothing.
function _navVerse(delta) {
  if (!_passageRef || !_interData) return;
  var ch = _passageRef.ch;
  var v  = _passageRef.v;
  var bookId = _passageRef.bookId;

  var newV = v + delta;
  var newCh = ch;

  if (delta === 1) {
    var maxV = Math.max.apply(null, Object.keys(_interData[String(ch)] || {}).map(Number));
    if (newV > maxV) {
      var maxCh = Math.max.apply(null, Object.keys(_interData).map(Number));
      if (ch >= maxCh) return; // already at last verse of book
      newCh = ch + 1;
      newV = 1;
    }
  } else {
    if (newV < 1) {
      if (ch <= 1) return; // already at first verse of book
      newCh = ch - 1;
      var prevChData = _interData[String(newCh)] || {};
      newV = Math.max.apply(null, Object.keys(prevChData).map(Number));
    }
  }

  var bookName = _passageRef.bookName || bookId;
  _studyPassage(bookName + ' ' + newCh + ':' + newV);
}

async function _studyPassage(refStr) {
  // INTENT: loadBooks() populates bookLookup which parseRef() requires. It resolves
  //   from cache on repeat calls so there is no visible delay after the first study.
  //   Always switches to Verse Study mode first so the tiles column is visible.
  // CHANGE? If loadBooks() signature changes in core.js, update this await.
  // VERIFY: Type "John 1:1" on first page load and click Study Passage — tiles render.
  _setStudyMode('verse');
  await loadBooks();
  const parsed = parseRef(refStr);
  if (!parsed) {
    const header = document.getElementById('sw-passage-header');
    if (header) header.innerHTML = '<span class="sw-passage-err">Reference not recognised — try "John 1:1" or "Romans 8:1-4"</span>';
    _switchToPassageMode();
    return;
  }
  _passageRef = parsed;

  // INTENT: Push the studied passage into the URL so refresh/share/back preserves it.
  //   ?ref= is already read on load (line ~5110); this closes the read-write symmetry.
  // CHANGE? If URL scheme changes from ?ref= to ?passage=, update both here and the load-time param read below.
  // VERIFY: Study John 1:1 → URL bar updates to ?ref=John+1%3A1; refresh → passage reloads.
  history.replaceState(null, '', '?ref=' + encodeURIComponent(refStr.trim()));

  const isHebrew = !NT_BOOKS.has(parsed.bookId);
  _originalWordOrder = isHebrew;
  const header = document.getElementById('sw-passage-header');
  if (header) header.innerHTML = '<span class="sw-passage-ref-label">' + _esc(parsed.display) + '</span>'
    + (isHebrew ? '<button type="button" class="sw-word-order-btn ws-btn ws-btn--sm ws-btn--active" id="sw-word-order-btn" title="Hebrew runs right to left. Click to lay the words out left to right.">&#x2194; Order</button>' : '')
    + '<button type="button" class="sw-close-passage ws-btn ws-btn--sm" id="sw-close-passage-btn">✕ Close</button>';

  const tilesEl = document.getElementById('sw-ptiles');
  if (tilesEl) {
    tilesEl.innerHTML = '<span class="sw-ptile-loading">Loading…</span>';
    tilesEl.classList.toggle('sw-ptiles--rtl', isHebrew);
  }

  _switchToPassageMode();

  // INTENT: Hebrew tiles run right to left, as the text does; this lays the same words out left to right.
  // CHANGE? If tile container id changes from sw-ptiles, update selector here.
  // VERIFY: Study Genesis 1:1 → first word at the right; click Order → first word at the left.
  var wordOrderBtn = document.getElementById('sw-word-order-btn');
  if (wordOrderBtn) {
    wordOrderBtn.addEventListener('click', function () {
      _originalWordOrder = !_originalWordOrder;
      var tilesEl2 = document.getElementById('sw-ptiles');
      if (tilesEl2) tilesEl2.classList.toggle('sw-ptiles--rtl', _originalWordOrder);
      wordOrderBtn.classList.toggle('ws-btn--active', _originalWordOrder);
      wordOrderBtn.title = _originalWordOrder
        ? 'Hebrew runs right to left. Click to lay the words out left to right.'
        : 'Laid out left to right. Click for right to left, as Hebrew is read.';
    });
  }

  // Wire close button
  const closeBtn = document.getElementById('sw-close-passage-btn');
  if (closeBtn) closeBtn.addEventListener('click', function () { _switchToBrowseMode(); });

  // INTENT: Show prev/next verse navigation bar. Verse bounds are checked against
  //   _interData after it loads; the bar is wired now and _updateVerseNavBar() refreshes
  //   disabled state after data resolves.
  // CHANGE? If _interData structure changes (chapter keys as strings), update _navVerse().
  // VERIFY: Study John 1:1 → nav bar visible; click Next → John 1:2 loads; at John 1:51 → John 2:1 loads.
  var verseNavBar = document.getElementById('sw-verse-nav-bar');
  var verseNavLabel = document.getElementById('sw-verse-nav-label');
  if (verseNavBar) {
    verseNavBar.hidden = false;
    if (verseNavLabel) verseNavLabel.textContent = parsed.display || '';
    var prevBtn = document.getElementById('sw-prev-verse-btn');
    var nextBtn = document.getElementById('sw-next-verse-btn');
    if (prevBtn) prevBtn.onclick = function() { _navVerse(-1); };
    if (nextBtn) nextBtn.onclick = function() { _navVerse(1); };
  }

  // INTENT: Load passage-specific notes from localStorage and wire auto-save on input.
  //   Each passage gets its own localStorage key so notes are not overwritten when switching passages.
  // CHANGE? If SK_DECISIONS key scheme changes, update the bsw_ws_notes_ prefix here.
  // VERIFY: Study John 1:1, type a note → reload page, study John 1:1 again → note persists.
  //   Study Romans 1:1 → notes field is empty (different passage key).
  const notesTa  = document.getElementById('sw-passage-notes-ta');
  const noteKey  = 'bsw_ws_notes_' + refStr.trim().toLowerCase().replace(/\s+/g, '_');
  if (notesTa) {
    try { notesTa.value = localStorage.getItem(noteKey) || ''; } catch(e) {}
    notesTa.oninput = function() {
      try { localStorage.setItem(noteKey, notesTa.value); } catch(e) {}
    };
  }

  // SW-N: Show export sheet button and wire it to _exportStudySheet(parsed, noteKey)
  // INTENT: Export button is only shown in passage mode. Click triggers window.print() after
  //   writing a print-only overlay with passage ref + interlinear HTML + active dossier + notes.
  //   Uses @media print CSS to hide the normal UI and show only sw-print-sheet.
  // CHANGE? If the dossier selector (#ws-dossier) changes, update the querySelector below.
  // VERIFY: Study Romans 8:1, click "Export Study Sheet" → print dialog opens; preview shows
  //   passage ref, word tiles, current dossier entry, user notes.
  // The notes and the export bar are shown with the tiles (_showPassageExtras): shown before them,
  // they sat at the top of the column and were pushed 670 px down when the tiles and tabs came.
  const exportBtn = document.getElementById('sw-export-sheet-btn');
  if (exportBtn) {
    exportBtn.onclick = function() { _exportStudySheet(parsed, noteKey); };
  }

  try {
    const lang = NT_BOOKS.has(parsed.bookId) ? 'greek' : 'hebrew';
    // The tiles, their banner and the default tab need only these; the word panel's own data
    // (cognates, quotations, author counts, related words, context: about 300 KB) loads once the
    // tiles are drawn. The word panel and the Intertextual tab wait for theirs, so a quick tap
    // still sees everything. Before, the tiles waited for all thirteen files (LCP about 4 s).
    const [interData, strongsDict, particles, bibleBook, , , , , parsing] = await Promise.all([
      loadInterlinear(parsed.bookId),
      loadStrongsBook(lang, parsed.bookId),
      _loadParticles(lang),
      loadBook(englishVersion(), parsed.bookId).catch(function() { return null; }),
      _loadDebates(),
      _loadLiterary(),
      _loadIdioms(),
      _loadCultural(),
      loadParsing(),
    ]);
    _interData = interData;
    _renderPassageTiles(parsed, interData, strongsDict, particles, bibleBook, parsing);
    _showPassageExtras();
    setTimeout(function () {
      [_loadCognates(lang), _loadOTinNT(), _loadSTContext(), _loadAuthorFreq(lang), _loadSemanticFields(lang)]
        .forEach(function (p) { Promise.resolve(p).catch(function () {}); });
    }, 0);
  } catch (err) {
    if (tilesEl) tilesEl.innerHTML = '<span class="sw-ptile-loading">Could not load interlinear data.</span>';
    _showPassageExtras();
  }
}
function _showPassageExtras() {
  ['sw-passage-notes', 'sw-passage-actions'].forEach(function (id) {
    var el = document.getElementById(id);
    if (el) el.hidden = false;
  });
}

// INTENT: Render the Literary Structure tab content for the current passage.
//   Shows: (1) book genre badge + literary note, (2) structural diagram if a matching
//   structure entry exists for this pericope, (3) literary devices glossary intro.
//   All data comes from the preloaded _literaryCache — no additional fetch needed.
// CHANGE? If literary JSON schemas change (genre fields, structure element fields),
//   update this function. If the tab is renamed in the HTML, update the data-tab value.
// VERIFY: Study John 1:1–18 → Literary Structure tab → "gospel" badge, sub-genres listed,
//   chiasm diagram renders with color-coded element rows and the center highlighted.
function _renderLiteraryTab(parsed) {
  const genre      = (_literaryCache.genre || {})[parsed.bookId] || null;
  const structures = (_literaryCache.structures || []);

  // Find structural entries that overlap with the current passage
  const matchingStructures = structures.filter(function(s) {
    if (s.bookId !== parsed.bookId) return false;
    // Check if the structure range overlaps the current passage range
    const sStart = s.ch_start * 1000 + (s.v_start || 1);
    const sEnd   = s.ch_end   * 1000 + (s.v_end   || 999);
    const pStart = parsed.ch  * 1000 + parsed.v;
    const pEnd   = parsed.endCh * 1000 + parsed.endV;
    return sStart <= pEnd && sEnd >= pStart;
  });

  let html = '<div class="sw-literary-tab">';

  // ── Genre badge
  if (genre) {
    html += '<div class="sw-genre-block">'
      + '<span class="sw-genre-badge sw-genre-badge--' + _esc(genre.genre) + '">' + _esc(genre.genre) + '</span>';
    if (genre.sub && genre.sub.length) {
      html += genre.sub.map(function(s) {
        return '<span class="sw-genre-sub-badge">' + _esc(s) + '</span>';
      }).join('');
    }
    html += '</div>';
    if (genre.literary_note) {
      html += '<p class="sw-literary-note">' + _esc(genre.literary_note) + '</p>';
    }
    if (genre.structure_note) {
      html += '<p class="sw-structure-note"><strong>Structure:</strong> ' + _esc(genre.structure_note) + '</p>';
    }
  }

  // ── Structural diagrams for matching pericopes
  matchingStructures.forEach(function(s) {
    const TYPE_ICONS = {
      'chiasm':       '⊕',
      'hymn':         '♫',
      'narrative':    '◆',
      'discourse':    '→',
      'anaphora':     '≡',
      'parallel':     '∥',
      'lament':       '◐',
      'antithetical': '⟺',
      'intercalation':'⧖',
      'acrostic':     'א',
    };
    const icon = TYPE_ICONS[s.structure_type] || '◇';

    html += '<div class="sw-structure-block">'
      + '<div class="sw-structure-block__header">'
      + '<span class="sw-structure-icon">' + icon + '</span>'
      + '<span class="sw-structure-label">' + _esc(s.label) + '</span>'
      + '<span class="sw-structure-type-badge">' + _esc(s.structure_type) + '</span>'
      + '</div>';

    if (s.note) {
      html += '<p class="sw-structure-note-detail">' + _esc(s.note) + '</p>';
    }

    if (s.elements && s.elements.length) {
      html += '<div class="sw-structure-elements">';
      s.elements.forEach(function(el) {
        const isCenter = el.id === 'X' || el.id.includes('X') || el.label.includes('★');
        html += '<div class="sw-structure-el' + (isCenter ? ' sw-structure-el--center' : '') + '">'
          + '<span class="sw-structure-el__id">' + _esc(el.id) + '</span>'
          + '<span class="sw-structure-el__ref">' + _esc(el.ref) + '</span>'
          + '<span class="sw-structure-el__label">' + _esc(el.label) + '</span>'
          + '</div>';
      });
      html += '</div>';
    }

    html += '</div>'; // .sw-structure-block
  });

  if (!matchingStructures.length && !genre) {
    html += '<p class="sw-tab-stub">No literary structure data for this passage yet. More passages will be added progressively.</p>';
  }

  // ── Literary devices glossary (collapsible reference, always visible)
  const devices = _literaryCache.devices || [];
  if (devices.length) {
    html += '<details class="sw-devices-glossary">'
      + '<summary class="sw-devices-glossary__toggle">Literary Devices Reference (' + devices.length + ' terms)</summary>'
      + '<div class="sw-devices-glossary__body">';
    devices.forEach(function(d) {
      html += '<div class="sw-device-entry">'
        + '<span class="sw-device-entry__name">' + _esc(d.label || '') + '</span>';
      if (d.symbol) {
        html += '<code class="sw-device-entry__sym">' + _esc(d.symbol) + '</code>';
      }
      html += '<span class="sw-device-entry__def">' + _esc(d.plain || '') + '</span>';
      if (d.significance) {
        html += '<span class="sw-device-entry__sig">' + _esc(d.significance) + '</span>';
      }
      if (d.examples && d.examples.length) {
        html += '<span class="sw-device-entry__ex">'
          + d.examples.map(function(ex) {
            return '<strong>' + _esc(ex.ref) + '</strong> — ' + _esc(ex.note);
          }).join('; ')
          + '</span>';
      }
      html += '</div>';
    });
    html += '</div></details>';
  }

  html += '</div>'; // .sw-literary-tab
  return html;
}

// INTENT: Render the Cultural Context tab for the current passage (SW-F).
//   Shows: (1) applicable cultural frameworks for this book (from _culturalCache.frameworks),
//   (2) book-specific context notes (from _culturalCache.bookContext[bookId]),
//   (3) a symbols reference accordion. All data from _culturalCache — no additional fetch.
// CHANGE? If cultural data schema changes (key_cultural_notes, cultural_frameworks fields),
//   update the rendering logic below. If this tab should be depth-gated, add sw-depth-N
//   wrappers around individual sections.
// VERIFY: Study Romans 1:1 → "Cultural Context" tab shows "Honor and Shame" framework primer
//   + Romans-specific context notes about Jewish/Gentile tensions. Study John 1:1 →
//   shows "Second Temple Judaism" and "Temple, Presence..." frameworks.
function _renderCulturalTab(parsed) {
  const bookCtx    = (_culturalCache.bookContext || {})[parsed.bookId] || null;
  const frameworks = _culturalCache.frameworks  || [];
  const symbols    = _culturalCache.symbols     || {};

  let html = '<div class="sw-cultural-tab">';

  // ── Book context section
  if (bookCtx) {
    html += '<div class="sw-cultural-book-ctx">';
    html += '<div class="ws-section-title">' + _esc(parsed.bookId.charAt(0).toUpperCase() + parsed.bookId.slice(1)) + ' — Historical Context</div>';
    if (bookCtx.historical_context) {
      html += '<p class="sw-cultural-book-ctx__hist">' + _esc(bookCtx.historical_context) + '</p>';
    }
    if (bookCtx.key_cultural_notes && bookCtx.key_cultural_notes.length) {
      html += '<div class="sw-cultural-notes">';
      bookCtx.key_cultural_notes.forEach(function(note) {
        html += '<div class="sw-cultural-note">💡 ' + _esc(note) + '</div>';
      });
      html += '</div>';
    }
    html += '</div>';
  }

  // ── Applicable framework primers
  const applicableFrameworks = bookCtx && bookCtx.cultural_frameworks
    ? frameworks.filter(function(fw) {
        return bookCtx.cultural_frameworks.includes(fw.id);
      })
    : [];

  if (applicableFrameworks.length) {
    html += '<div class="ws-section-title" style="margin-top:.8rem;">Relevant Cultural Frameworks</div>';
    applicableFrameworks.forEach(function(fw) {
      html += '<details class="sw-framework-block"><summary class="sw-framework-block__summary">' + _esc(fw.title) + '</summary>';
      html += '<div class="sw-framework-block__body">';
      if (fw.summary) html += '<p class="sw-framework-block__summary-text">' + _esc(fw.summary) + '</p>';
      if (fw.what_it_means_for_reading) {
        html += '<div class="sw-framework-block__reading"><strong>For reading this passage:</strong> ' + _esc(fw.what_it_means_for_reading) + '</div>';
      }
      if (fw.key_concepts && fw.key_concepts.length) {
        html += '<div class="sw-framework-block__concepts">';
        fw.key_concepts.forEach(function(kc) {
          html += '<div class="sw-concept-row">'
            + '<span class="sw-concept-row__term">' + _esc(kc.term) + '</span>'
            + '<span class="sw-concept-row__def">' + _esc(kc.explanation) + '</span>'
            + '</div>';
        });
        html += '</div>';
      }
      if (fw.key_passages && fw.key_passages.length) {
        html += '<div class="sw-framework-block__passages">Key passages: '
          + fw.key_passages.map(function(r) {
              return '<a class="ref" data-ref="' + _esc(r) + '">' + _esc(r) + '</a>';
            }).join(' · ')
          + '</div>';
      }
      html += '</div></details>'; // .sw-framework-block
    });
  }

  // ── Symbols reference (collapsible)
  const symCategories = Object.keys(symbols);
  if (symCategories.length) {
    html += '<details class="sw-symbols-ref"><summary class="sw-symbols-ref__summary">Biblical Symbols Reference</summary>';
    html += '<div class="sw-symbols-ref__body">';
    const catLabels = { numbers: 'Numbers', colors: 'Colors', spatial: 'Spatial', cosmological: 'Light, Elements & Cosmos' };
    symCategories.forEach(function(cat) {
      const items = symbols[cat];
      if (!items || !items.length) return;
      html += '<div class="sw-symbol-cat"><div class="sw-symbol-cat__label">' + _esc(catLabels[cat] || cat) + '</div>';
      items.forEach(function(sym) {
        html += '<div class="sw-symbol-row">'
          + '<span class="sw-symbol-row__sym">' + _esc(sym.symbol) + '</span>'
          + '<div class="sw-symbol-row__info">'
          + '<span class="sw-symbol-row__meaning">' + _esc(sym.meaning) + '</span>'
          + (sym.note ? '<span class="sw-symbol-row__note">' + _esc(sym.note) + '</span>' : '')
          + '</div></div>';
      });
      html += '</div>'; // .sw-symbol-cat
    });
    html += '</div></details>';
  }

  if (!bookCtx && !applicableFrameworks.length) {
    html += '<p class="sw-tab-stub">Cultural context data coming soon for this book.</p>';
  }

  html += '</div>'; // .sw-cultural-tab
  return html;
}

// INTENT: Render a single synthesis pericope card for SW-M.
//   Shows: pericope label, literary note, key terms (clickable code chips), cultural notes,
//   intertextual connections, synthesis paragraph, and tradition map accordion. All sections
//   except key terms and synthesis body are depth-gated so Reader mode sees the essentials.
// CHANGE? If synthesis JSON schema changes (key_terms[], tradition_map fields), update here.
//   Depth gate: cultural_notes + tradition_map hidden at depth-1, revealed at depth 2+.
// VERIFY: Study John 1:1-18 → Synthesis tab → all sections render; click G3056 chip →
//   dossier opens for λόγος. Tradition map accordions open/close. Reader depth hides cultural.
function _renderSynthesisPericope(key, d) {
  var html = '<div class="sw-synthesis-pericope">';

  // ── Header
  html += '<div class="sw-synthesis-header">'
    + '<span class="sw-synthesis-ref">' + _esc(key) + '</span>'
    + '<h3 class="sw-synthesis-label">' + _esc(d.pericope_label || '') + '</h3>'
    + '</div>';

  // ── Literary note (all depths)
  if (d.literary_note) {
    html += '<section class="sw-synthesis-section">'
      + '<div class="sw-synthesis-section-title">Literary Note</div>'
      + '<p class="sw-synthesis-literary">' + _esc(d.literary_note) + '</p>'
      + '</section>';
  }

  // ── Key terms with clickable code chips (all depths)
  if (d.key_terms && d.key_terms.length) {
    html += '<section class="sw-synthesis-section"><div class="sw-synthesis-section-title">Key Terms</div>'
      + '<div class="sw-synthesis-kterm-list">';
    d.key_terms.forEach(function(kt) {
      html += '<div class="sw-synthesis-kterm">'
        + '<button class="sw-synthesis-kterm-chip" data-code="' + _esc(kt.code) + '">' + _esc(kt.code) + '</button>'
        + '<span class="sw-synthesis-kterm-note">' + _esc(kt.note) + '</span>'
        + '</div>';
    });
    html += '</div></section>';
  }

  // ── Synthesis paragraph (all depths — core payoff)
  if (d.synthesis) {
    html += '<section class="sw-synthesis-section sw-synthesis-main">'
      + '<div class="sw-synthesis-section-title">Synthesis</div>'
      + '<p class="sw-synthesis-body">' + _esc(d.synthesis) + '</p>'
      + '</section>';
  }

  // ── Cultural notes (Student+ depth)
  if (d.cultural_notes && d.cultural_notes.length) {
    html += '<section class="sw-synthesis-section" data-depth-min="2">'
      + '<div class="sw-synthesis-section-title">Cultural Background</div>';
    d.cultural_notes.forEach(function(note) {
      html += '<p class="sw-synthesis-note">' + _esc(note) + '</p>';
    });
    html += '</section>';
  }

  // ── Intertextual connections (all depths)
  if (d.intertextual_connections && d.intertextual_connections.length) {
    html += '<section class="sw-synthesis-section">'
      + '<div class="sw-synthesis-section-title">Intertextual Connections</div>'
      + '<ul class="sw-synthesis-connections">';
    d.intertextual_connections.forEach(function(conn) {
      html += '<li class="sw-synthesis-conn">' + _esc(conn) + '</li>';
    });
    html += '</ul></section>';
  }

  // ── Tradition map accordion (Student+ depth)
  if (d.tradition_map) {
    var tm = d.tradition_map;
    html += '<section class="sw-synthesis-section sw-tradition-block" data-depth-min="2">'
      + '<div class="sw-synthesis-section-title">Tradition Map</div>';
    if (tm.patristic) {
      html += '<details class="sw-tradition-details"><summary class="sw-tradition-era">Patristic</summary>'
        + '<p class="sw-tradition-text">' + _esc(tm.patristic) + '</p></details>';
    }
    if (tm.reformation) {
      html += '<details class="sw-tradition-details"><summary class="sw-tradition-era">Reformation</summary>'
        + '<p class="sw-tradition-text">' + _esc(tm.reformation) + '</p></details>';
    }
    if (tm.modern_debates && tm.modern_debates.length) {
      html += '<details class="sw-tradition-details"><summary class="sw-tradition-era">Modern Debates</summary>'
        + '<ul class="sw-tradition-debates">';
      tm.modern_debates.forEach(function(debate) {
        html += '<li class="sw-tradition-debate">' + _esc(debate) + '</li>';
      });
      html += '</ul></details>';
    }
    html += '</section>';
  }

  html += '</div>'; // .sw-synthesis-pericope
  return html;
}

// INTENT: Render the Synthesis tab for the current passage (SW-M).
//   Finds all pericopes in the loaded synthesis file that overlap the current passage
//   range using chapter:verse arithmetic. Shows "no synthesis" message for unmatched passages.
//   Delegates chip clicks to _openWord() so key term codes navigate the dossier.
// CHANGE? If more synthesis files are added (data/synthesis/*.json), they will be picked up
//   automatically — this function only looks at the already-loaded bookId entries.
// VERIFY: Study John 1:1-18 → Synthesis tab → "The Prologue" card renders.
//   Study John 5:1-15 → "no synthesis notes" message + list of available pericopes shows.
function _renderSynthesisTab(parsed) {
  var entries = _synthesisCache[parsed.bookId];
  if (!entries || !entries.length) {
    return '<p class="sw-tab-stub">No synthesis notes for this passage yet.</p>';
  }

  // Find pericopes that overlap the current passage
  var qStart = parsed.ch * 1000 + parsed.v;
  var qEnd   = parsed.endCh * 1000 + parsed.endV;
  var matches = entries.filter(function(e) {
    var pStart = e.ref.ch * 1000 + e.ref.v;
    var pEnd   = e.ref.endCh * 1000 + e.ref.endV;
    return pStart <= qEnd && qStart <= pEnd;
  });

  if (!matches.length) {
    var avail = entries.map(function(e) { return e.key; }).join(' · ');
    return '<p class="sw-tab-stub">No synthesis notes for this passage range. '
      + 'Available pericopes: <em>' + _esc(avail) + '</em>.</p>';
  }

  var html = '<div class="sw-synthesis-tab">';
  matches.forEach(function(e) { html += _renderSynthesisPericope(e.key, e.data); });
  html += '</div>';
  return html;
}

// INTENT: Build the "What to notice here" auto-summary banner (SW-O integration).
//   Scans the set of Strong's codes present in the passage against all pre-loaded caches
//   (particles, idioms, debates, literary) and produces a scannable list of analytical
//   observations the reader might miss. Returns '' if no notable items found.
// CHANGE? If a new cache (second-temple, OT-in-NT) is added to _studyPassage(), add a
//   corresponding detection block here. If the banner should only appear at Student+,
//   add a _depth check before building the html.
// VERIFY: Study Gal 2:16 → notice banner lists discourse markers, πίστις Χριστοῦ debate,
//   faith idiom. Study John 1:1-18 → lists chiasm structure, Logos debate, Son of Man idiom.
function _renderPassageNoticeBanner(parsed, codesInPassage, seenFunctions, particles) {
  const items = [];

  // ── Discourse markers present
  if (seenFunctions.size > 0) {
    const fnLabels = {
      'ground': 'ground/reason (γάρ / כִּי)', 'inference': 'inference (οὖν / לָכֵן)',
      'contrast': 'contrast (ἀλλά)', 'strong-contrast': 'strong contrast',
      'adversative': 'adversative', 'purpose': 'purpose (ἵνα)',
      'result': 'result (ὥστε)', 'condition': 'condition (εἰ)',
      'cause': 'cause', 'negation': 'negation', 'negation-prohibition': 'prohibition (μή)',
      'immediacy': 'immediacy (הִנֵּה)', 'focus': 'focus',
    };
    const uniqueFns = [];
    seenFunctions.forEach(function(fn) { if (fnLabels[fn]) uniqueFns.push(fnLabels[fn]); });
    if (uniqueFns.length) {
      items.push({ icon: '◉', label: 'Discourse markers', detail: uniqueFns.slice(0, 4).join(', ') + (uniqueFns.length > 4 ? '…' : '') });
    }
  }

  // ── Contested interpretations triggered
  if (_debatesByCode) {
    const triggeredDebates = [];
    codesInPassage.forEach(function(code) {
      const debates = _debatesByCode[code];
      if (!debates) return;
      debates.forEach(function(d) {
        const matches = _debateTriggerMatches(d);
        if (matches.length && !triggeredDebates.find(function(x) { return x.id === d.id; })) {
          triggeredDebates.push(d);
        }
      });
    });
    if (triggeredDebates.length) {
      items.push({ icon: '⚑', label: 'Contested interpretation' + (triggeredDebates.length > 1 ? 's' : ''), detail: triggeredDebates.map(function(d) { return d.label.split('—')[0].trim(); }).slice(0, 3).join(' · ') });
    }
  }

  // ── Idioms in passage
  if (_idiomsIndex) {
    const idiomIds = {};
    codesInPassage.forEach(function(code) {
      const ids = _idiomsIndex[code];
      if (ids) ids.forEach(function(id) { idiomIds[id] = true; });
    });
    const count = Object.keys(idiomIds).length;
    if (count) {
      const phrases = Object.keys(idiomIds).slice(0, 3).map(function(id) {
        return _idiomsData && _idiomsData[id] ? _idiomsData[id].phrase.split('(')[0].trim() : id;
      });
      items.push({ icon: '💬', label: count + ' culturally loaded idiom' + (count > 1 ? 's' : ''), detail: phrases.join(' · ') + (count > 3 ? '…' : '') });
    }
  }

  // ── Literary structure match
  if (_literaryCache.structures) {
    const matching = _literaryCache.structures.filter(function(s) {
      if (s.bookId !== parsed.bookId) return false;
      const sStart = s.ch_start * 1000 + (s.v_start || 0);
      const sEnd   = s.ch_end   * 1000 + (s.v_end   || 999);
      const pStart = parsed.ch  * 1000 + (parsed.v   || 0);
      const pEnd   = parsed.endCh * 1000 + (parsed.endV || 999);
      return sStart <= pEnd && sEnd >= pStart;
    });
    if (matching.length) {
      items.push({ icon: '📐', label: 'Literary structure', detail: matching.map(function(s) { return s.label; }).join(' · ') });
    }
  }

  // ── Cultural frameworks applicable to this book
  if (_culturalCache.bookContext && _culturalCache.frameworks) {
    const bookCtx = _culturalCache.bookContext[parsed.bookId];
    if (bookCtx && bookCtx.cultural_frameworks && bookCtx.cultural_frameworks.length) {
      const fwLabels = bookCtx.cultural_frameworks.slice(0, 3).map(function(id) {
        const fw = _culturalCache.frameworks.find(function(f) { return f.id === id; });
        return fw ? fw.title : id;
      });
      items.push({ icon: '🏛', label: 'Cultural lens', detail: fwLabels.join(' · ') });
    }
  }

  if (!items.length) return '';

  // INTENT: Open banner automatically on first study of a passage; collapse it on revisit
  //   so it doesn't push tiles below the fold when the user already knows what's there.
  // CHANGE? If parsed ref format changes, update the sessionStorage key construction below.
  // VERIFY: Study Gal 2:16 → banner opens automatically. Navigate away and re-study Gal 2:16 → banner starts collapsed.
  var refKey = 'bsw_ws_banner_seen_' + (parsed.bookId || '') + '_' + (parsed.ch || '') + '_' + (parsed.v || '');
  var seenBefore = sessionStorage.getItem(refKey);
  sessionStorage.setItem(refKey, '1');

  let html = '<details class="sw-notice-banner"' + (seenBefore ? '' : ' open') + '><summary class="sw-notice-banner__summary">'
    + '<span class="sw-notice-banner__icon">👁</span>'
    + '<span class="sw-notice-banner__title">What to notice in this passage</span>'
    + '<span class="sw-notice-banner__count">' + items.length + ' item' + (items.length !== 1 ? 's' : '') + '</span>'
    + '</summary><ul class="sw-notice-banner__list">';

  items.forEach(function(item) {
    html += '<li class="sw-notice-banner__item">'
      + '<span class="sw-notice-banner__item-icon">' + item.icon + '</span>'
      + '<span class="sw-notice-banner__item-body">'
      + '<span class="sw-notice-banner__item-label">' + _esc(item.label) + '</span>'
      + (item.detail ? '<span class="sw-notice-banner__item-detail">' + _esc(item.detail) + '</span>' : '')
      + '</span></li>';
  });

  html += '</ul></details>';
  return html;
}

// INTENT: Render interlinear token tiles for a passage reference, annotating any
//   discourse particles with a colored left-border and function badge (SW-B).
//   Particles arg may be null/empty — tiles still render without annotation.
// CHANGE? If tile HTML structure changes, update sw-ptile CSS selectors in workshop.css.
//   If particles JSON schema changes (color/function fields), update annotation logic here.
// VERIFY: Study Romans 8:1-11 → οὖν tile (G3767) has blue left-border + "inference" badge.
//   Study Ps 23 → כִּי tiles (H3588) have sienna left-border + "because/that" badge.
// INTENT: Render interlinear tiles for the given passage range. If bibleBook is supplied
//   (the versioned translation data), show the translation text above each verse's tiles so
//   the reader can correlate English rendering with original-language words immediately.
// CHANGE? If bibleBook data shape changes from {ch:{v:"text"}}, update the accessor below.
// VERIFY: Study John 1:1 → translation text "In the beginning was the Word…" appears above
//   the interlinear tiles. Verse number is clickable to open verse-study for that verse.
function _renderPassageTiles(parsed, interData, strongsDict, particles, bibleBook, parsing) {
  const tilesEl  = document.getElementById('sw-ptiles');
  const tabsEl   = document.getElementById('sw-passage-tabs');
  const tabCont  = document.getElementById('sw-tab-content');
  if (!tilesEl || !interData) {
    if (tilesEl) tilesEl.innerHTML = '<span class="sw-ptile-loading">No interlinear data for this passage.</span>';
    return;
  }

  // Build legend showing which particle functions appear in this passage
  const seenFunctions = new Set();
  const startCh = parsed.ch;
  const endCh   = parsed.endCh;

  // First pass: collect which particle functions appear (for legend) and all codes (for idioms)
  const codesInPassage = new Set();
  for (let ch = startCh; ch <= endCh; ch++) {
    const chData = interData[String(ch)];
    if (!chData) continue;
    const vStart = (ch === startCh) ? parsed.v    : 1;
    const vEnd   = (ch === endCh)   ? parsed.endV : 999;
    for (let v = vStart; v <= vEnd; v++) {
      const tokens = chData[String(v)];
      if (!tokens) continue;
      tokens.forEach(function(tok) {
        if (tok.s) codesInPassage.add(tok.s);
        if (particles && tok.s && particles[tok.s]) seenFunctions.add(particles[tok.s].function);
      });
    }
  }

  // Legend bar (only if particles are present in passage)
  const LEGEND_LABELS = {
    'ground': 'ground', 'inference': 'inference', 'contrast': 'contrast',
    'strong-contrast': 'contrast', 'adversative': 'contrast', 'limitation': 'contrast',
    'limitation-assurance': 'contrast', 'exception-contrast': 'contrast',
    'continue': 'continue', 'additive': 'continue', 'additive-temporal': 'continue',
    'additive-intensifier': 'continue', 'temporal-transition': 'continue',
    'contrast-setup': 'continue', 'relative': 'continue', 'entreaty': 'continue',
    'purpose': 'purpose', 'result': 'result', 'manner-result': 'result',
    'condition': 'condition', 'condition-possible': 'condition',
    'cause': 'cause', 'causal-or-means': 'cause', 'content-or-cause': 'cause',
    'negation': 'negation', 'negation-fact': 'negation', 'negation-process': 'negation',
    'negation-prohibition': 'negation', 'immediacy': 'immediacy', 'focus': 'focus',
  };
  const legendGroups = new Set();
  seenFunctions.forEach(function(fn) { if (LEGEND_LABELS[fn]) legendGroups.add(LEGEND_LABELS[fn]); });

  let legendHtml = '';
  if (legendGroups.size > 0) {
    legendHtml = '<div class="sw-markers-bar"><span class="sw-markers-bar__label">Discourse markers:</span>';
    legendGroups.forEach(function(g) {
      legendHtml += '<span class="sw-marker-legend sw-marker-legend--' + g + '">' + g + '</span>';
    });
    legendHtml += '</div>';
  }

  let html = '';
  for (let ch = startCh; ch <= endCh; ch++) {
    const chData = interData[String(ch)];
    if (!chData) continue;
    const vStart = (ch === startCh) ? parsed.v    : 1;
    const vEnd   = (ch === endCh)   ? parsed.endV : 999;

    for (var v = vStart; v <= vEnd; v++) {
      const tokens = chData[String(v)];
      if (!tokens || !tokens.length) continue;

      // Translation text for this verse (from loaded Bible version)
      var verseText = bibleBook && bibleBook[String(ch)] && bibleBook[String(ch)][String(v)];

      html += '<div class="sw-verse-row">';
      html += '<span class="sw-verse-num">' + ch + ':' + v + '</span>';
      if (verseText) {
        html += '<div class="sw-verse-translation">' + _esc(verseText) + '</div>';
      }
      html += '<span class="sw-tiles-wrap">';
      tokens.forEach(function (tok) {
        const sEntry    = strongsDict && tok.s && strongsDict[tok.s];
        const particle  = particles && tok.s && particles[tok.s];
        const lemma     = tok.w || (sEntry && sEntry.lemma)  || '';   // the word as written, in the order written
        const parse     = explainParsing(tok.p, parsing, tok.s ? tok.s.charAt(0) === 'H' : !NT_BOOKS.has(parsed.bookId));
        const gloss     = tok.text || (sEntry && sEntry.gloss) || '';
        const pClass    = particle ? (' sw-particle--' + particle.function) : '';
        const pTitle    = particle ? (' — ' + particle.function_label) : '';
        html += '<span class="sw-ptile' + pClass + '" data-strongs="' + _esc(tok.s || '') + '"'
          + ' data-lemma="' + _esc(lemma) + '" data-gloss="' + _esc(gloss) + '"'
          + ' tabindex="0" role="button"'
          + (tok.s ? ' title="' + _esc(tok.s) + ' ' + _esc((sEntry && sEntry.lemma) || '') + pTitle + (parse ? ' — ' + (tok.a ? 'Aramaic · ' : '') + _esc(parse.line) : '') + '"' : '') + '>'
          + (lemma ? '<span class="sw-ptile__lemma">' + _esc(lemma) + '</span>' : '')
          + '<span class="sw-ptile__eng">' + _esc(gloss) + '</span>'
          + (tok.s ? '<span class="sw-ptile__s">' + _esc(tok.s) + '</span>' : '')
          + (particle ? '<span class="sw-ptile__badge">' + _esc(particle.function_label.split(' ')[0].toLowerCase()) + '</span>' : '')
          + '</span>';
      });
      html += '</span></div>';
    }
  }

  const noticeBanner = _renderPassageNoticeBanner(parsed, codesInPassage, seenFunctions, particles);
  const idiomPanel   = _renderPassageIdioms(codesInPassage);
  tilesEl.innerHTML = (noticeBanner + idiomPanel + legendHtml + html) || '<span class="sw-ptile-loading">No tokens found for this passage.</span>';
  tilesEl.querySelectorAll('.sw-verse-translation').forEach(autoTagTermsWhenReady);

  // Wire tile click → open dossier
  // Shared tooltip element for tile hover previews
  var _hoverTip = document.getElementById('sw-tile-tooltip');
  if (!_hoverTip) {
    _hoverTip = document.createElement('div');
    _hoverTip.id = 'sw-tile-tooltip';
    _hoverTip.className = 'sw-tile-tooltip';
    _hoverTip.hidden = true;   // until a word is pointed at; shown, it was an empty box in the corner
    document.body.appendChild(_hoverTip);
  }
  var _hoverTimer = null;

  tilesEl.querySelectorAll('.sw-ptile[data-strongs]').forEach(function (tile) {
    tile.addEventListener('click', function () {
      const code = tile.dataset.strongs;
      if (code) {
        tilesEl.querySelectorAll('.sw-ptile').forEach(function (t) { t.classList.remove('sw-ptile--active'); });
        tile.classList.add('sw-ptile--active');
        _hoverTip.hidden = true;
        _openWord(code);
      }
    });
    tile.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); tile.click(); }
    });

    // INTENT: Show a micro-tooltip on hover with gloss + lemma — lets users scan
    //   word meanings without opening the full dossier for every word.
    // CHANGE? If tile data attributes change (data-strongs, data-gloss, data-lemma), update below.
    // VERIFY: Hover over a tile for 400ms → small tooltip appears with gloss text; move away → hides.
    tile.addEventListener('mouseenter', function () {
      clearTimeout(_hoverTimer);
      _hoverTimer = setTimeout(function() {
        var gloss = tile.dataset.gloss || '';
        var lemma = tile.dataset.lemma || '';
        if (!gloss && !lemma) return;
        var rect = tile.getBoundingClientRect();
        _hoverTip.innerHTML = (lemma ? '<span class="sw-tile-tooltip__lemma">' + _esc(lemma) + '</span>' : '')
          + (gloss ? '<span class="sw-tile-tooltip__gloss">' + _esc(gloss) + '</span>' : '');
        _hoverTip.hidden = false;
        // Position above the tile, centered
        var tipW = _hoverTip.offsetWidth || 120;
        var left = rect.left + rect.width / 2 - tipW / 2;
        _hoverTip.style.left = Math.max(4, Math.min(left, window.innerWidth - tipW - 4)) + 'px';
        _hoverTip.style.top  = Math.max(4, rect.top - _hoverTip.offsetHeight - 6) + 'px';   // fixed: measured from the screen, not the page
      }, 380);
    });
    tile.addEventListener('mouseleave', function () {
      clearTimeout(_hoverTimer);
      _hoverTip.hidden = true;
    });
  });

  // Show passage tabs once tiles are rendered
  if (tabsEl)  tabsEl.hidden  = false;
  if (tabCont) tabCont.hidden = false;

  // Wire tab buttons — literary tab renders live data (SW-D); others still stub
  // INTENT: Tab click updates active state and renders the appropriate content.
  //   Literary tab is fully implemented (SW-D). Cultural/Intertextual/Synthesis are
  //   stubs until SW-F/K/M are implemented.
  // CHANGE? When implementing SW-F (cultural), replace the 'cultural' stub with a call
  //   to _renderCulturalTab(parsed). Same pattern for SW-K and SW-M.
  // VERIFY: Study John 1:1-18, click "Literary Structure" tab → genre badge + chiasm diagram.
  //   Click "Cultural Context" → stub message shows SW-F placeholder.
  if (tabsEl) {
    tabsEl.querySelectorAll('.sw-tab-btn').forEach(function (btn) {
      btn.addEventListener('click', function () {
        tabsEl.querySelectorAll('.sw-tab-btn').forEach(function (b) { b.classList.remove('sw-tab-btn--active'); });
        btn.classList.add('sw-tab-btn--active');
        if (tabCont) {
          if (btn.dataset.tab === 'literary') {
            tabCont.innerHTML = _renderLiteraryTab(parsed);
          } else if (btn.dataset.tab === 'cultural') {
            tabCont.innerHTML = _renderCulturalTab(parsed);
          } else if (btn.dataset.tab === 'intertextual') {
            // SW-K: Render OT-in-NT panel for the current passage (its file loads after the tiles)
            var showQuotes = function () {
              if (!btn.classList.contains('sw-tab-btn--active')) return;   // another tab since
              var quotations = _findRelevantQuotations();
              if (quotations.length) {
                tabCont.innerHTML = _renderOTinNTPanel(quotations);
                // Re-wire any .ref links the panel introduced
                if (window.wireRefLinks) window.wireRefLinks(tabCont);
              } else {
                tabCont.innerHTML = '<p class="sw-tab-stub">No formal OT quotations identified in this passage. '
                  + 'See the Literary Structure tab for allusions and echoes.</p>';
              }
            };
            if (_otInNtCache) showQuotes();
            else {
              tabCont.innerHTML = '<p class="sw-tab-stub sw-tab-stub--loading">Loading quotations…</p>';
              Promise.resolve(_loadOTinNT()).catch(function () {}).then(showQuotes);
            }
          } else if (btn.dataset.tab === 'synthesis') {
            // SW-M: Load per-book synthesis data lazily, then render
            // INTENT: Synthesis files are per-book and only fetched on first Synthesis tab click.
            //   _loadSynthesis returns immediately if already cached; await ensures render
            //   always sees populated _synthesisCache[bookId].
            // CHANGE? If synthesis becomes eager (pre-warmed in _studyPassage Promise.all),
            //   remove the _loadSynthesis call here and render synchronously.
            // VERIFY: Click Synthesis tab on Romans 1:16 → loading flashes, then pericope card appears.
            tabCont.innerHTML = '<p class="sw-tab-stub sw-tab-stub--loading">Loading synthesis…</p>';
            _loadSynthesis(parsed.bookId).then(function() {
              tabCont.innerHTML = _renderSynthesisTab(parsed);
              // Wire key term code chips → open dossier
              tabCont.querySelectorAll('.sw-synthesis-kterm-chip[data-code]').forEach(function(chip) {
                chip.addEventListener('click', function() { _openWord(chip.dataset.code); });
              });
              if (window.wireRefLinks) window.wireRefLinks(tabCont);

              // SW-N: User synthesis notes textarea — persisted per passage ref
              // INTENT: Appends an editable textarea to the synthesis tab so users can write
              //   their own synthesis alongside the curated content. Saves to localStorage
              //   per-passage on input so notes survive navigation.
              // CHANGE? If the synthesis tab is split across multiple render calls, move this
              //   to a separate function called at the end of each synthesis render.
              // VERIFY: Study John 1:1, click Synthesis, type a note → navigate away → return
              //   → synthesis tab re-renders and user note is pre-populated.
              var synNotesKey = 'bsw_ws_synthesis_' + (parsed.display || '').replace(/\s+/g, '_');
              var synNoteHtml = '<div class="sw-synthesis-user-notes">'
                + '<div class="sw-synthesis-section-title">My Synthesis Notes</div>'
                + '<textarea class="sw-synthesis-notes-ta" rows="4" placeholder="Write your own synthesis for this passage — your reading, applications, questions…"></textarea>'
                + '</div>';
              tabCont.insertAdjacentHTML('beforeend', synNoteHtml);
              var synTa = tabCont.querySelector('.sw-synthesis-notes-ta');
              if (synTa) {
                try { synTa.value = localStorage.getItem(synNotesKey) || ''; } catch(e) {}
                synTa.oninput = function() {
                  try { localStorage.setItem(synNotesKey, synTa.value); } catch(e) {}
                };
              }
            });
          } else if (btn.dataset.tab === 'crossrefs') {
            // INTENT: Load cross-references for each verse in the passage and render them
            //   as clickable ref chips that open a passage study when clicked.
            // CHANGE? If loadCrossRefs data shape changes ({ch_v: [...]}), update accessor below.
            // VERIFY: Study John 3:16 → Cross-refs tab → related verses listed; click one → passage opens.
            tabCont.innerHTML = '<p class="sw-tab-stub sw-tab-stub--loading">Loading cross-references…</p>';
            _renderCrossRefsTab(parsed, tabCont);
          } else if (btn.dataset.tab === 'commentary') {
            // INTENT: Load and display commentaries for individual verses in the passage range.
            //   Uses the same loadCommentary() infrastructure as verse-study.js but scoped
            //   to the passage. Shows one collapsible block per commentary source per verse.
            // CHANGE? If COMMENTARY_SOURCES changes in core.js, update the source list imported here.
            // VERIFY: Study Romans 8:1 → Commentary tab → Ellicott/Matthew Henry text appears.
            tabCont.innerHTML = '<p class="sw-tab-stub sw-tab-stub--loading">Loading commentaries…</p>';
            _renderCommentaryTab(parsed, tabCont);
          } else if (btn.dataset.tab === 'grammar') {
            // INTENT: Show layer-1 particle/morph tokens and layer-2 mkt-original prose notes.
            // CHANGE? If mkt-original JSON schema changes ({ch:{v:html}}), update _renderGrammarTab.
            // VERIFY: Study Romans 1:1 → Grammar tab → particle table + prose commentary appears.
            tabCont.innerHTML = '<p class="sw-tab-stub sw-tab-stub--loading">Loading grammar notes…</p>';
            _renderGrammarTab(parsed, tabCont);
          } else if (btn.dataset.tab === 'dossier') {
            // INTENT: Re-render the last opened word's dossier into the tab content area.
            //   If no word has been opened yet, show a prompt to click a tile.
            // CHANGE? If _lastWordCode variable is renamed, update reference below.
            // VERIFY: Click a tile → Word tab active with dossier. Click Literary → switch back.
            //   Click Word tab again → same word still shown.
            if (_lastWordCode) {
              _renderWordStudyPanel(_lastWordCode, tabCont);
            } else {
              tabCont.innerHTML = '<p class="sw-tab-stub">Tap any word in the passage to see what it means, how it is used and where else it occurs.</p>';
            }
          } else {
            tabCont.innerHTML = '';
          }
        }
      });
    });
    // Auto-render literary tab on first passage load (it's the default active tab)
    if (tabCont) tabCont.innerHTML = _renderLiteraryTab(parsed);
  }
}

// INTENT: Open a word: on the verse page in its "Word" tab, on the word page as the page itself.
// VERIFY: /ol/verse/?ref=John+1:1 → tap a tile → the Word tab shows the same entry as /ol/word/.
function _openWord(code) {
  // P22: feed linked Word Dossier panels (a solo dossier is the receiver,
  // so it does not re-emit — loop guard).
  if (_solo !== 'word') emitDeskWord(code);
  _lastWordCode = code;
  if (_studyMode === 'word') { _renderWordStudyPanel(code); return; }
  var tabCont = document.getElementById('sw-tab-content');
  document.querySelectorAll('#sw-passage-tabs .sw-tab-btn').forEach(function (b) {
    b.classList.toggle('sw-tab-btn--active', b.dataset.tab === 'dossier');
  });
  tabCont.hidden = false;
  _renderWordStudyPanel(code, tabCont).then(function () {   // on a phone the word is below the passage
    if (window.innerWidth < 760) document.getElementById('sw-passage-tabs').scrollIntoView();
  });
}

/* ── SW-N: Vocabulary Flashcard System ────────────────────── */

// INTENT: Load flashcard deck and progress from localStorage on page init.
//   Deck is stored as { greek: [...codes], hebrew: [...codes] }. Progress is
//   { code: { due: ISOdate, interval: days } }. Called once during initWorkshopPage.
// CHANGE? If the deck format adds language auto-detection (by code prefix), update here.
// VERIFY: After adding G3056 to deck and reloading → _fcDeck.greek contains G3056.
function _fcLoadState() {
  try {
    var raw = JSON.parse(localStorage.getItem(SK_FC_DECK) || '{}');
    _fcDeck.greek   = new Set(raw.greek   || []);
    _fcDeck.hebrew  = new Set(raw.hebrew  || []);
  } catch(e) { _fcDeck = { greek: new Set(), hebrew: new Set() }; }
  try {
    _fcProgress = JSON.parse(localStorage.getItem(SK_FC_PROGRESS) || '{}');
  } catch(e) { _fcProgress = {}; }
}

function _fcSaveDeck() {
  try {
    localStorage.setItem(SK_FC_DECK, JSON.stringify({
      greek:  Array.from(_fcDeck.greek),
      hebrew: Array.from(_fcDeck.hebrew),
    }));
  } catch(e) {}
}

function _fcSaveProgress() {
  try { localStorage.setItem(SK_FC_PROGRESS, JSON.stringify(_fcProgress)); } catch(e) {}
}

function _isInDeck(code) {
  return code.startsWith('G') ? _fcDeck.greek.has(code) : _fcDeck.hebrew.has(code);
}

// INTENT: Toggle a word code in/out of the custom flashcard deck.
//   Updates the ★/☆ button state immediately and updates the nav badge count.
//   Saves the updated deck to localStorage.
// CHANGE? If deck has a max size or deduplication rule, add guard here.
// VERIFY: Click ☆ on G3056 → button becomes ★, nav badge count increases by 1.
function _fcToggleDeck(code) {
  var set = code.startsWith('G') ? _fcDeck.greek : _fcDeck.hebrew;
  if (set.has(code)) {
    set.delete(code);
  } else {
    set.add(code);
  }
  _fcSaveDeck();
  _fcUpdateBadge();
  // Re-render the ★/☆ button state in the dossier if it's open for this code
  var btn = document.querySelector('.sw-add-deck-btn[data-code="' + code + '"]');
  if (btn) {
    btn.textContent = _isInDeck(code) ? '★' : '☆';
    btn.title = _isInDeck(code) ? 'Remove from flashcard deck' : 'Add to flashcard deck';
  }
}

function _fcUpdateBadge() {
  var badge = document.getElementById('sw-fc-due-badge');
  if (!badge) return;
  var now = new Date();
  var dueCount = 0;
  var allCodes = [..._fcDeck.greek, ..._fcDeck.hebrew];
  allCodes.forEach(function(code) {
    var p = _fcProgress[code];
    if (!p || new Date(p.due) <= now) dueCount++;
  });
  badge.textContent = dueCount > 0 ? dueCount : '';
  badge.hidden = dueCount === 0;
}

// INTENT: Build the queue of due cards for this flashcard session.
//   A card is due if it has no progress record or its due date is in the past.
//   Shuffled for variety. Then renders the first card.
// CHANGE? If a "cram all" mode is added, bypass the due-date filter.
// VERIFY: After rating a card "Good" → it disappears from queue for 7 days.
function _fcOpenView() {
  var now = new Date();
  var allCodes = [..._fcDeck.greek, ..._fcDeck.hebrew];
  _fcQueue = allCodes.filter(function(code) {
    var p = _fcProgress[code];
    return !p || new Date(p.due) <= now;
  });
  // Shuffle
  for (var i = _fcQueue.length - 1; i > 0; i--) {
    var j = Math.floor(Math.random() * (i + 1));
    var tmp = _fcQueue[i]; _fcQueue[i] = _fcQueue[j]; _fcQueue[j] = tmp;
  }
  _fcIdx      = 0;
  _fcReviewed = 0;

  var view = document.getElementById('sw-flashcard-view');
  var layout = document.getElementById('ws-layout');
  if (view)   view.hidden   = false;
  if (layout) layout.hidden = true;

  var label = document.getElementById('sw-fc-deck-label');
  if (label) label.textContent = allCodes.length + ' words in deck';

  if (_fcQueue.length === 0) {
    _fcShowDone(allCodes.length);
  } else {
    _fcShowCard(_fcQueue[0]);
  }
}

function _fcCloseView() {
  var view   = document.getElementById('sw-flashcard-view');
  var layout = document.getElementById('ws-layout');
  if (view)   view.hidden   = true;
  if (layout) layout.hidden = false;
  _fcUpdateBadge();
}

// INTENT: Render the front face of a flashcard for the given Strong's code.
//   The back face (gloss, freq, samples) is hidden until the user taps "Reveal".
// VERIFY: Open flashcard for G26 → front shows ἀγαπάω; reveal → gloss + 3 verse samples appear.
async function _fcShowCard(code) {
  var front  = document.getElementById('sw-fc-front');
  var back   = document.getElementById('sw-fc-back');
  var done   = document.getElementById('sw-fc-done');
  var prog   = document.getElementById('sw-fc-progress-label');
  if (!front || !back) return;

  front.hidden = false;
  back.hidden  = true;
  if (done) done.hidden = true;

  var remaining = _fcQueue.length - _fcIdx;
  if (prog) prog.textContent = remaining + ' remaining · ' + _fcReviewed + ' reviewed';

  var got = await Promise.all([
    loadStrongsCodes(code.charAt(0) === 'G' ? 'greek' : 'hebrew', [code]).catch(function () { return {}; }),
    _fetchJson('../../data/strongs/refs/' + encodeURIComponent(code.toLowerCase()) + '.json', {})
  ]);
  var entry = got[0][code] || {}, uses = got[1];
  var lemma    = uses.lemma || entry.lemma || code;
  var translit = entry.translit || uses.translit || '';
  var gloss    = entry.gloss || '';
  var freq     = uses.count || 0;
  var samples  = ((await (_studies || (_studies = _fetchJson('../../data/strongs/studies.json', {}))))[code] || {}).see || (uses.refs || []).slice(0, 3);

  document.getElementById('sw-fc-word').textContent    = lemma;
  document.getElementById('sw-fc-translit').textContent = translit;

  // Back side content
  document.getElementById('sw-fc-back-word').textContent = lemma;
  document.getElementById('sw-fc-gloss').textContent     = gloss;
  document.getElementById('sw-fc-freq').textContent      = freq > 0 ? freq.toLocaleString() + '× in scripture' : '';

  var sampEl = document.getElementById('sw-fc-samples');
  if (sampEl && samples.length) {
    sampEl.innerHTML = samples.slice(0, 3).map(function(s) {
      return '<div class="sw-fc-sample">'
        + _wordRefLink(s)
        + '</div>';
    }).join('');
    if (window.wireRefLinks) window.wireRefLinks(sampEl);
  } else if (sampEl) {
    sampEl.innerHTML = '';
  }

  // Update rating button labels to show the actual computed interval for this card.
  var prev  = _fcProgress[code] || {};
  var ease  = prev.ease     || 2.5;
  var previ = prev.interval || 0;
  function _nextDays(r) {
    if (previ === 0) return FC_INTERVALS[r] || 7;
    switch (r) {
      case 'again': return 1;
      case 'hard':  return Math.max(1, Math.round(previ * 1.2));
      case 'good':  return Math.max(1, Math.round(previ * ease));
      case 'easy':  return Math.max(1, Math.round(previ * ease * 1.3));
    }
    return 7;
  }
  function _dayLabel(d) { return d === 1 ? '1 day' : d < 31 ? d + ' days' : Math.round(d / 7) + ' wks'; }
  back.querySelectorAll('.sw-fc-rate-btn[data-rating]').forEach(function(btn) {
    var small = btn.querySelector('small');
    if (small) small.textContent = _dayLabel(_nextDays(btn.dataset.rating));
  });
}

function _fcReveal() {
  var front = document.getElementById('sw-fc-front');
  var back  = document.getElementById('sw-fc-back');
  if (front) front.hidden = true;
  if (back)  back.hidden  = false;
}

// INTENT: Record the user's rating using an SM-2-style ease algorithm. First review
//   uses FC_INTERVALS as seed days; subsequent reviews multiply the prior interval by
//   the entry's ease factor so well-known words graduate beyond the 21-day cap.
// CHANGE? If SRS constants change (ease floor/ceiling, Easy multiplier), update the three
//   numeric literals below and the FC_INTERVALS comment above.
// VERIFY: Rate G3056 "Easy" three consecutive sessions → intervals grow (e.g. 21 → 54 → 140
//   days) rather than capping at 21. Check bsw_ws_fc_progress in DevTools → Application.
function _fcRate(rating) {
  var code  = _fcQueue[_fcIdx];
  var prev  = _fcProgress[code] || {};
  var ease  = prev.ease     || 2.5;
  var previ = prev.interval || 0;   // 0 = first review

  var days;
  if (previ === 0) {
    // First review: use seed interval
    days = FC_INTERVALS[rating] || 7;
  } else {
    switch (rating) {
      case 'again': days = 1;                                       break;
      case 'hard':  days = Math.max(1, Math.round(previ * 1.2));   break;
      case 'good':  days = Math.max(1, Math.round(previ * ease));  break;
      case 'easy':  days = Math.max(1, Math.round(previ * ease * 1.3)); break;
      default:      days = Math.max(1, Math.round(previ * ease));
    }
  }

  // Update ease factor (SM-2 style)
  switch (rating) {
    case 'again': ease = Math.max(1.3, ease - 0.20); break;
    case 'hard':  ease = Math.max(1.3, ease - 0.15); break;
    case 'good':  /* unchanged */                     break;
    case 'easy':  ease = Math.min(3.0, ease + 0.15); break;
  }

  var due = new Date();
  due.setDate(due.getDate() + days);
  _fcProgress[code] = { due: due.toISOString(), interval: days, ease: ease };
  _fcSaveProgress();
  _fcReviewed++;
  _fcIdx++;

  if (_fcIdx >= _fcQueue.length) {
    _fcShowDone(_fcDeck.greek.size + _fcDeck.hebrew.size);
  } else {
    _fcShowCard(_fcQueue[_fcIdx]);
  }
}

function _fcShowDone(totalDeck) {
  var front = document.getElementById('sw-fc-front');
  var back  = document.getElementById('sw-fc-back');
  var done  = document.getElementById('sw-fc-done');
  if (front) front.hidden = true;
  if (back)  back.hidden  = true;
  if (!done) return;
  done.hidden = false;
  var msg = document.getElementById('sw-fc-done-msg');
  if (msg) msg.textContent = _fcReviewed > 0
    ? 'Session complete! Reviewed ' + _fcReviewed + ' card' + (_fcReviewed !== 1 ? 's' : '') + '.'
    : 'All ' + totalDeck + ' cards are up to date — nothing due right now.';
  var stats = document.getElementById('sw-fc-done-stats');
  if (stats) stats.textContent = 'Deck size: ' + totalDeck + ' words';
}

// INTENT: Keyboard shortcut handler for flashcard mode.
//   Space = reveal; 1/2/3/4 = Again/Hard/Good/Easy.
// CHANGE? If more rating levels are added, extend the key→rating map below.
// VERIFY: Study a card, press Space → back revealed; press 3 → "Good" recorded, next card shows.
function _fcKeyHandler(e) {
  var view = document.getElementById('sw-flashcard-view');
  if (!view || view.hidden) return;
  var backHidden = document.getElementById('sw-fc-back') && document.getElementById('sw-fc-back').hidden;
  if (e.key === ' ' || e.key === 'Spacebar') {
    e.preventDefault();
    if (backHidden) _fcReveal();
  } else if (!backHidden) {
    var map = { '1': 'again', '2': 'hard', '3': 'good', '4': 'easy' };
    if (map[e.key]) { e.preventDefault(); _fcRate(map[e.key]); }
  }
}

// INTENT: Generates a print-only study sheet for the current passage by collecting
//   the interlinear tile HTML, active dossier HTML, synthesis tab content, and user notes,
//   then writes them into a dedicated #sw-print-sheet div before calling window.print().
//   A @media print rule in workshop.css hides the normal layout and shows only the print sheet.
//   The print sheet is cleaned up after printing via the afterprint event.
// CHANGE? If passage tile or dossier selectors change, update querySelectorAll paths below.
//   If synthesis tab content should also print, pre-load _loadSynthesis before calling this.
// VERIFY: Study Romans 8:1, export study sheet → print preview shows: ref, tiles, notes.
//   Study John 1:1, open G3056 dossier, export → dossier content appears in print preview.
function _exportStudySheet(parsed, noteKey) {
  var tilesEl   = document.getElementById('sw-ptiles');
  var dossierEl = document.querySelector('#sw-tab-content .sw-ws-detail');   // when the Word tab is open
  var tilesHtml   = tilesEl   ? tilesEl.innerHTML   : '';
  var dossierHtml = dossierEl ? dossierEl.innerHTML  : '';
  var notes = '';
  try { notes = localStorage.getItem(noteKey) || ''; } catch(e) {}

  // Synthesis content if loaded for this book
  var synEntries = _synthesisCache[parsed.bookId];
  var synHtml = '';
  if (synEntries && synEntries.length) {
    synHtml = _renderSynthesisTab(parsed);
  }

  var sheet = document.getElementById('sw-print-sheet') || document.createElement('div');
  sheet.id = 'sw-print-sheet';
  sheet.innerHTML =
    '<div class="swp-ref">' + _esc(parsed.display) + '</div>'
    + '<div class="swp-tiles">' + tilesHtml + '</div>'
    + (dossierHtml ? '<div class="swp-dossier"><h3>Word Study</h3>' + dossierHtml + '</div>' : '')
    + (synHtml     ? '<div class="swp-synthesis"><h3>Passage Synthesis</h3>' + synHtml + '</div>' : '')
    + (notes       ? '<div class="swp-notes"><h3>My Notes</h3><p>' + _esc(notes).replace(/\n/g, '<br>') + '</p></div>' : '');

  if (!document.getElementById('sw-print-sheet')) document.body.appendChild(sheet);

  window.print();
  window.addEventListener('afterprint', function cleanup() {
    window.removeEventListener('afterprint', cleanup);
    sheet.innerHTML = '';
  }, { once: true });
}

/* ── Cross-References Tab ───────────────────────────────────── */
// INTENT: Render cross-references for all verses in the passage. Each verse gets a
//   collapsible group of ref chips sorted by vote count. Clicking any chip calls
//   _studyPassage() to open that reference on the verse page.
// CHANGE? If loadCrossRefs data shape changes from {ch:{v:[[ref,votes],...]}} update accessors.
// VERIFY: Study Psalm 22:1 → Cross-refs tab → Matt 27:46, Heb 2:12 appear as chips.
async function _renderCrossRefsTab(parsed, container) {
  var data = await loadCrossRefs(parsed.bookId);
  if (!data) {
    container.innerHTML = '<p class="sw-tab-stub">No cross-references available for this book.</p>';
    return;
  }

  var html = '<div class="sw-xref-tab">';
  var anyFound = false;

  for (var ch = parsed.ch; ch <= parsed.endCh; ch++) {
    var chData = data[String(ch)];
    if (!chData) continue;
    var vStart = (ch === parsed.ch)    ? parsed.v    : 1;
    var vEnd   = (ch === parsed.endCh) ? parsed.endV : 999;

    for (var v = vStart; v <= vEnd; v++) {
      var entries = chData[String(v)];
      if (!entries || !entries.length) continue;
      anyFound = true;

      // Sort by votes desc, take top 12
      var sorted = entries.slice().sort(function(a, b) {
        return (parseCrossRefEntry(b).votes || 0) - (parseCrossRefEntry(a).votes || 0);
      }).slice(0, 12);

      html += '<div class="sw-xref-verse">'
        + '<div class="sw-xref-verse__ref">' + ch + ':' + v + '</div>'
        + '<div class="sw-xref-chips">';

      sorted.forEach(function(entry) {
        var e = parseCrossRefEntry(entry);
        if (!e.ref) return;
        var score = Math.min(100, Math.round((e.votes || 1) / 400 * 100));
        var intensity = score > 70 ? 'sw-xref-chip--hi' : (score > 35 ? 'sw-xref-chip--mid' : '');
        html += '<span class="sw-xref-chip ' + intensity + '" data-ref="' + _esc(e.ref) + '" role="button" tabindex="0">'
          + _esc(e.ref) + '</span>';
      });

      html += '</div></div>';
    }
  }

  html += '</div>';
  container.innerHTML = anyFound ? html : '<p class="sw-tab-stub">No cross-references for this verse range.</p>';

  // Wire chip clicks → _studyPassage
  container.querySelectorAll('.sw-xref-chip[data-ref]').forEach(function(chip) {
    chip.addEventListener('click', function() { _studyPassage(chip.dataset.ref); });
    chip.addEventListener('keydown', function(e) {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); chip.click(); }
    });
  });
}

/* ── Commentary Tab (passage-level) ────────────────────────── */
// INTENT: Render all available commentary sources for each verse in the passage range.
//   Shows a source selector (persisted to localStorage), then one collapsible block per
//   verse with the commentary text from the selected source. Falls back gracefully when
//   a source has no data for the book.
// CHANGE? If COMMENTARY_SOURCES changes, the selector rerenders automatically. If the
//   commentary data schema changes ({ch:{v:html}}), update the accessor in the render loop.
// VERIFY: Study Romans 8:1 → Commentary tab → select Ellicott → verse 1 text appears.
//   Switch to Matthew Henry → different text replaces it without a page reload.
async function _renderCommentaryTab(parsed, container) {
  var src = getCommentarySource();

  // Source selector
  var selectorHtml = '<div class="sw-comm-selector">'
    + '<label class="sw-comm-selector__label">Commentary:</label>'
    + '<select class="sw-comm-selector__sel" id="sw-comm-src-sel">'
    + COMMENTARY_SOURCES.filter(function(s) { return s.id !== 'mkt' && !s.id.startsWith('mkt-'); })
        .map(function(s) {
          return '<option value="' + _esc(s.id) + '"' + (s.id === src ? ' selected' : '') + '>'
            + _esc(s.label) + '</option>';
        }).join('')
    + '</select></div>';

  container.innerHTML = selectorHtml + '<div id="sw-comm-body" class="sw-comm-body"><p class="sw-tab-stub sw-tab-stub--loading">Loading…</p></div>';

  // Wire source change
  var sel = container.querySelector('#sw-comm-src-sel');
  if (sel) {
    sel.addEventListener('change', function() {
      setCommentarySource(sel.value);
      _loadAndRenderCommentary(parsed, sel.value, container.querySelector('#sw-comm-body'));
    });
  }

  await _loadAndRenderCommentary(parsed, src, container.querySelector('#sw-comm-body'));
}

async function _loadAndRenderCommentary(parsed, srcId, bodyEl) {
  if (!bodyEl) return;
  bodyEl.innerHTML = '<p class="sw-tab-stub sw-tab-stub--loading">Loading…</p>';
  // loadCommentary now fetches one chapter at a time; this tab can span a chapter range, so
  // fetch each chapter in [parsed.ch, parsed.endCh] and merge back to the {ch:{v}} shape.
  var chList = [];
  for (var c = parsed.ch; c <= parsed.endCh; c++) chList.push(c);
  var parts = await Promise.all(chList.map(function (c) { return loadCommentary(parsed.bookId, srcId, c); }));
  var data = {};
  parts.forEach(function (part) { if (part) Object.keys(part).forEach(function (k) { data[k] = part[k]; }); });
  if (!Object.keys(data).length) {
    bodyEl.innerHTML = '<p class="sw-tab-stub">No commentary available for this book in the selected source.</p>';
    return;
  }

  var html = '';
  for (var ch = parsed.ch; ch <= parsed.endCh; ch++) {
    var chData = data[String(ch)];
    if (!chData) continue;
    var vStart = (ch === parsed.ch)    ? parsed.v    : 1;
    var vEnd   = (ch === parsed.endCh) ? parsed.endV : 999;
    for (var v = vStart; v <= vEnd; v++) {
      var text = chData[String(v)];
      if (!text) continue;
      html += '<div class="sw-comm-verse">'
        + '<div class="sw-comm-verse__ref">' + ch + ':' + v + '</div>'
        + '<div class="sw-comm-verse__text">' + (srcId === 'cow' ? decorateCatena(text) : text) + '</div>'
        + '</div>';
    }
  }

  bodyEl.innerHTML = html || '<p class="sw-tab-stub">No commentary for this verse range.</p>';
  if (window.wireRefLinks) window.wireRefLinks(bodyEl);
}

// INTENT: Grammar tab — layer 1: per-verse particle/morphology token rows; layer 2:
//   mkt-original prose notes for the same verse range. Loads particles and mkt-original
//   in parallel; falls back gracefully when either is missing.
// CHANGE? If mkt-original JSON schema changes from {ch:{v:html}}, update accessor below.
//   If _particlesCache or _morphSigCache loading changes, update _loadParticles call.
// VERIFY: Study Romans 1:1 → Grammar tab → token rows show lemma + particle badge or POS hint;
//   prose block shows δοῦλος/ἀφωρισμένος commentary. Study Genesis 1:1 → prose block absent (no mkt-orig).
async function _renderGrammarTab(parsed, container) {
  var lang = NT_BOOKS.has(parsed.bookId) ? 'greek' : 'hebrew';
  var particles = _particlesCache[lang] || {};

  // Load particles if not yet cached
  var particlePromise = _particlesCache[lang]
    ? Promise.resolve(_particlesCache[lang])
    : _loadParticles(lang);

  // Load mkt-original prose notes (may 404 for OT — that's fine)
  var mktUrl = _resolve('../../data/commentary/mkt-original/' + parsed.bookId + '.json');
  var mktPromise = fetch(mktUrl).then(function(r) { return r.ok ? r.json() : null; }).catch(function() { return null; });

  var results = await Promise.all([particlePromise, mktPromise, loadParsing(), loadStrongsBook(lang, parsed.bookId).catch(function () { return {}; })]);
  var parsing = results[2], dict = results[3];
  var particlesData = results[0] || {};
  var mktData       = results[1];

  // Build layer-1: per-verse token rows from already-loaded _interData
  var layer1Html = '';
  if (_interData) {
    for (var ch = parsed.ch; ch <= parsed.endCh; ch++) {
      var chData = _interData[String(ch)];
      if (!chData) continue;
      var vStart = (ch === parsed.ch)    ? parsed.v    : 1;
      var vEnd   = (ch === parsed.endCh) ? parsed.endV : 999;
      for (var v = vStart; v <= vEnd; v++) {
        var tokens = chData[String(v)];
        if (!tokens || !tokens.length) continue;
        layer1Html += '<div class="sw-grammar-verse">'
          + '<div class="sw-grammar-verse__ref">' + ch + ':' + v + '</div>'
          + '<table class="sw-grammar-table"><thead><tr>'
          + '<th>Word</th><th>Meaning here</th><th>Number</th><th>Form</th>'
          + '</tr></thead><tbody>';
        tokens.forEach(function(tok) {
          if (!tok.s && !tok.w) return;
          var entry     = dict[tok.s];
          var lemma     = tok.w || (entry && entry.lemma)  || '';
          var parse     = explainParsing(tok.p, parsing, lang === 'hebrew');
          var gloss     = tok.text || (entry && entry.gloss) || tok.s;
          var particle  = particlesData[tok.s];
          var noteHtml  = particle
            ? '<span class="sw-grammar-particle sw-marker-legend--' + _esc(particle.function) + '">'
              + _esc(particle.function_label) + '</span>'
            : '';
          if (parse) noteHtml = '<span class="sw-grammar-pos">' + (tok.a ? 'Aramaic · ' : '') + _esc(parse.line) + '</span> ' + noteHtml;
          layer1Html += '<tr>'
            + '<td class="sw-grammar-lemma">' + (lemma ? _esc(lemma) : '<span style="opacity:.5">' + _esc(tok.s) + '</span>') + '</td>'
            + '<td class="sw-grammar-gloss">' + _esc(gloss) + '</td>'
            + '<td class="sw-grammar-code">' + _esc(tok.s) + '</td>'
            + '<td class="sw-grammar-note">' + noteHtml + '</td>'
            + '</tr>';
        });
        layer1Html += '</tbody></table></div>';
      }
    }
  }

  // Build layer-2: mkt-original prose
  var layer2Html = '';
  if (mktData) {
    for (var ch2 = parsed.ch; ch2 <= parsed.endCh; ch2++) {
      var chData2 = mktData[String(ch2)];
      if (!chData2) continue;
      var vStart2 = (ch2 === parsed.ch)    ? parsed.v    : 1;
      var vEnd2   = (ch2 === parsed.endCh) ? parsed.endV : 999;
      for (var v2 = vStart2; v2 <= vEnd2; v2++) {
        var prose = chData2[String(v2)];
        if (!prose) continue;
        layer2Html += '<div class="sw-grammar-prose">'
          + '<div class="sw-grammar-prose__ref">' + ch2 + ':' + v2 + ' — Original Language Notes</div>'
          + prose
          + '</div>';
      }
    }
  }

  if (!layer1Html && !layer2Html) {
    container.innerHTML = '<p class="sw-tab-stub">No grammar data available for this passage.</p>';
    return;
  }

  container.innerHTML = (layer1Html || '') + (layer2Html
    ? '<div class="sw-grammar-prose-section">' + layer2Html + '</div>'
    : '<p class="sw-grammar-no-prose">Original language notes not yet available for this book.</p>')
    + _grammarCourseLink(lang, /class="sw-grammar-pos">Aramaic/.test(layer1Html));
}

// Phase 4b: the old grammar primers were not brought back; the site's own courses teach the grammar
// from the beginning, so the Grammar tab points a beginner to the right one.
function _grammarCourseLink(lang, aramaic) {
  var c = aramaic ? ['aramaic', 'Aramaic'] : lang === 'greek' ? ['greek', 'Greek'] : ['hebrew', 'Hebrew'];
  return '<p class="sw-grammar-course">New to ' + c[1] + '? <a href="/learn/' + c[0] + '/">Learn to read '
    + c[1] + ' from the beginning</a>, one short lesson at a time.</p>';
}

/* ── Word Study Dictionary / Glossary ─────────────────────── */
// INTENT: Accent-forgiving full Strong's dictionary searchable by gloss (English),
//   lemma (original script), transliteration, or Strong's code. Loads both Greek and
//   Hebrew lazily on first open; filters are additive chips (all on = show everything).
// CHANGE? If loadStrongs() return shape changes (lemma/gloss/pos fields), update _dictNorm().
// VERIFY: Open Word Study → click Dictionary → type "love" → G25/G26/H157 appear.
//   Type "logos" → G3056 appears. Deselect "Hebrew" chip → only Greek entries show.

var _dictCache = { greek: null, hebrew: null };  // null = not loaded; {} = loaded
var _dictActiveFilters = new Set(['greek', 'hebrew', 'noun', 'verb', 'name', 'other']);
var _dictSearchTimer = null;

// Strip accents / diacritics from a string for accent-forgiving comparison
function _stripAccents(str) {
  return (str || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
}

// Map a POS string to a filter category
function _posToFilter(pos) {
  if (!pos) return 'other';
  var p = pos.toLowerCase();
  if (p.includes('noun') || p.includes('substantive')) return 'noun';
  if (p.includes('verb') || p.includes('participle'))   return 'verb';
  if (p.includes('name') || p.includes('proper'))       return 'name';
  return 'other';
}

// Load dictionaries lazily
async function _ensureDictLoaded(langs) {
  var tasks = [];
  if (langs.includes('greek') && !_dictCache.greek) {
    tasks.push(loadStrongs('greek').then(function(d) { _dictCache.greek = d || {}; }).catch(function() { _dictCache.greek = {}; }));
  }
  if (langs.includes('hebrew') && !_dictCache.hebrew) {
    tasks.push(loadStrongs('hebrew').then(function(d) { _dictCache.hebrew = d || {}; }).catch(function() { _dictCache.hebrew = {}; }));
  }
  if (tasks.length) await Promise.all(tasks);
}

// INTENT: Wire the dictionary toggle button and filter chips. Called once when Word Study
//   mode panel is first shown. Re-calls are safe (idempotent via _dictInited guard).
// CHANGE? If filter chip data-filter values change in HTML, update _dictActiveFilters init and _posToFilter().
// VERIFY: Click "Dictionary" button → dict panel slides in/out. Deselect "Verbs" → verb entries disappear.
var _dictInited = false;
function _initDictPanel() {
  if (_dictInited) return;
  _dictInited = true;

  var toggleBtn  = document.getElementById('sw-ws-dict-toggle');
  var dictCol    = document.getElementById('sw-ws-dict-col');
  var bodyArea   = document.getElementById('sw-ws-body-area');
  var wsInput    = document.getElementById('sw-ws-input');
  var filterBtns = document.querySelectorAll('.sw-ws-filter[data-filter]');

  // Filter chips — additive (all on by default; click toggles off/on)
  filterBtns.forEach(function(btn) {
    btn.addEventListener('click', function() {
      var f = btn.dataset.filter;
      if (_dictActiveFilters.has(f)) {
        _dictActiveFilters.delete(f);
        btn.classList.remove('sw-ws-filter--active');
      } else {
        _dictActiveFilters.add(f);
        btn.classList.add('sw-ws-filter--active');
      }
      _runDictSearch();
    });
  });

  // INTENT: Dictionary toggle opens a 50/50 split: left=dict browser, right=word detail.
  //   Toggling off restores full-width word detail. Runs initial search on first open.
  // CHANGE? If sw-ws-dict-col or sw-ws-body-area IDs change, update selectors here.
  // VERIFY: Click Dictionary → left panel appears with filters + list; word detail stays on right.
  if (toggleBtn && dictCol && bodyArea) {
    toggleBtn.addEventListener('click', function() {
      var open = !dictCol.hidden;
      dictCol.hidden = open;
      bodyArea.classList.toggle('sw-ws-body-area--dict-open', !open);
      toggleBtn.classList.toggle('ws-btn--active', !open);
      if (!open) _runDictSearch();
    });
  }

  // Search input drives both the detail panel AND the dictionary list
  if (wsInput) {
    wsInput.addEventListener('input', function() {
      clearTimeout(_dictSearchTimer);
      _dictSearchTimer = setTimeout(_runDictSearch, 250);
    });
  }
}

// INTENT: Run an accent-forgiving search across both Strong's dictionaries.
//   Query matches against: gloss, lemma, transliteration, Strong's code.
//   Results are filtered by active chip set, then limited to 200 rows for performance.
// CHANGE? If _dictCache structure changes (greek/hebrew keys), update lang loop below.
// VERIFY: Search "agape" → G26 appears. Search "chesed" → H2617 appears.
//   Search "faith" → G4102, H530 both appear (if both lang filters active).
async function _runDictSearch() {
  var dictCol = document.getElementById('sw-ws-dict-col');
  if (!dictCol || dictCol.hidden) return;

  var q = ((document.getElementById('sw-ws-input') || {}).value || '').trim();
  var qStrip = _stripAccents(q);

  // Determine which language dicts to load based on active filters
  var langs = [];
  if (_dictActiveFilters.has('greek'))  langs.push('greek');
  if (_dictActiveFilters.has('hebrew')) langs.push('hebrew');
  if (!langs.length) { _renderDictResults([], q); return; }

  await _ensureDictLoaded(langs);

  var results = [];

  langs.forEach(function(lang) {
    var dict = _dictCache[lang] || {};
    Object.keys(dict).forEach(function(code) {
      var entry = dict[code];
      if (!entry) return;

      // POS filter check
      var posFilter = _posToFilter(entry.pos || entry.part_of_speech || '');
      if (!_dictActiveFilters.has(posFilter)) return;

      // If no query, include all (up to limit)
      if (!q) { results.push({ code: code, entry: entry, lang: lang, score: 0 }); return; }

      // Accent-forgiving matching
      var lemmaStrip   = _stripAccents(entry.lemma || '');
      var glossStrip   = _stripAccents(entry.gloss || entry.meaning || '');
      var translitStrip = _stripAccents(entry.translit || entry.transliteration || '');
      var codeStrip    = (code || '').toLowerCase();

      var score = 0;
      if (codeStrip === qStrip.toUpperCase() || codeStrip === qStrip)       score = 100; // exact code
      else if (codeStrip.startsWith(qStrip))                                 score = 90;
      else if (lemmaStrip.startsWith(qStrip))                                score = 85;
      else if (translitStrip.startsWith(qStrip))                             score = 80;
      else if (glossStrip.split(/\s+/).some(function(w) { return w.startsWith(qStrip); })) score = 75;
      else if (lemmaStrip.includes(qStrip))                                  score = 60;
      else if (translitStrip.includes(qStrip))                               score = 55;
      else if (glossStrip.includes(qStrip))                                  score = 50;
      else return; // no match

      results.push({ code: code, entry: entry, lang: lang, score: score });
    });
  });

  // Sort: exact/prefix matches first, then by score desc, then alphabetically by gloss
  results.sort(function(a, b) {
    if (b.score !== a.score) return b.score - a.score;
    return (a.entry.gloss || '').localeCompare(b.entry.gloss || '');
  });

  _renderDictResults(results.slice(0, 200), q);
}

function _renderDictResults(results, q) {
  var statusEl = document.getElementById('sw-dict-status');
  var listEl   = document.getElementById('sw-dict-list');
  if (!statusEl || !listEl) return;

  statusEl.textContent = results.length === 0 ? (q ? 'No matches' : 'Loading…')
    : results.length + ' entr' + (results.length === 1 ? 'y' : 'ies') + (results.length === 200 ? ' (showing first 200)' : '');

  if (!results.length) { listEl.innerHTML = ''; return; }

  var qStrip = _stripAccents(q);
  function _hi(str) {
    if (!q) return _esc(str || '');
    var s = _esc(str || '');
    var sLow = _stripAccents(str || '');
    var idx = sLow.indexOf(qStrip);
    if (idx < 0) return s;
    return _esc((str || '').slice(0, idx)) + '<em class="sw-dict-hi">' + _esc((str || '').slice(idx, idx + q.length)) + '</em>' + _esc((str || '').slice(idx + q.length));
  }

  var html = '';
  results.forEach(function(r) {
    var posClass = r.lang === 'greek' ? 'sw-dict-meta--greek' : 'sw-dict-meta--hebrew';
    var pos = (r.entry.pos || r.entry.part_of_speech || '').replace(/\b(\w)/g, function(m) { return m.toUpperCase(); });
    html += '<div class="sw-dict-entry" data-code="' + _esc(r.code) + '" role="button" tabindex="0">'
      + '<span class="sw-dict-word">' + _esc(r.entry.lemma || r.code) + '</span>'
      + '<span class="sw-dict-gloss">' + _hi(r.entry.gloss || r.entry.meaning || '') + '</span>'
      + '<span class="sw-dict-meta ' + posClass + '">' + _esc(r.code) + '</span>'
      + '</div>';
  });
  listEl.innerHTML = html;

  // Wire entry clicks → open word study for that code
  listEl.querySelectorAll('.sw-dict-entry[data-code]').forEach(function(row) {
    row.addEventListener('click', function() {
      listEl.querySelectorAll('.sw-dict-entry').forEach(function(r) { r.classList.remove('sw-dict-entry--active'); });
      row.classList.add('sw-dict-entry--active');
      _renderWordStudyPanel(row.dataset.code);
    });
    row.addEventListener('keydown', function(e) {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); row.click(); }
    });
  });
}

/* ── Study Mode Switching ──────────────────────────────────── */
// INTENT: Switch between the three primary study modes (verse/word/book). Each mode
//   shows a different center column panel and adjusts the page CSS class so the dossier
//   column is hidden in word and book modes (giving the center panel full width).
// CHANGE? If new mode panel IDs are added to index.html, add them to the panel map here.
// VERIFY: Click "Word Study" tab → dossier column disappears; Word Study panel fills center.
function _setStudyMode(mode) {
  _studyMode = mode;

  // Toggle page-level CSS classes so grid layout adjusts
  var page = document.querySelector('.ws-page');
  if (page) {
    page.classList.toggle('ws-page--word-study', mode === 'word');
  }

  // Show/hide panels
  var verseMode = document.getElementById('sw-verse-mode');
  var wordMode  = document.getElementById('sw-word-mode');
  if (verseMode) verseMode.hidden = (mode !== 'verse');
  if (wordMode)  wordMode.hidden  = (mode !== 'word');

  if (mode === 'word') _initDictPanel();  // idempotent — safe to call on every entry to word mode
}

/* ── Word Study Panel ──────────────────────────────────────── */
// INTENT: Word Study view. Left: the word, its Strong's definition, then whatever the study files hold for
//   it (grammar, debates, idioms, authors, neighbours, word family, Second Temple context, Septuagint,
//   and the full Thayer or Brown-Driver-Briggs entry from lexicon.js).
//   Right: where it occurs — a bar per book and every reference, from data/strongs/refs/<code>.json.
//   Works for every Strong's number; a section with no data for the word is simply absent.
// CHANGE? The headword comes from the refs file first: it has the correct Hebrew pointing and a
//   transliteration where data/strongs/hebrew.json has neither (H2617). Occurrence numbers must all come
//   from the refs file; the nt_freq/ot_freq/book_freq figures elsewhere count differently.
//   Part of speech is left out on purpose: the only source for it here is wrong too often (G1343 "verb").
// VERIFY: /ol/word/?s=G26 → ἀγάπη, definition, author bars, word family; right column lists references and
//   "Show all" adds the rest. /ol/word/?s=H2617 → חֶסֶד, and the Septuagint section at Scholar depth.
var _WORD_REFS_SHOWN = 60;
var _wordPanelCode = null;   // the word asked for last; a slower earlier request must not overwrite it
var _lxxBridge = null;
var _studies = null;         // data/strongs/studies.json: {code: {mean, note, see: [refs]}} for the key words

function _fetchJson(path, fallback) {
  return fetch(_resolve(path)).then(function (r) { return r.ok ? r.json() : fallback; }).catch(function () { return fallback; });
}

function _bookFreqFromRefs(refs) {
  var out = {};
  refs.forEach(function (r) {
    var p = parseRef(r);
    if (p) out[p.bookId] = (out[p.bookId] || 0) + (p.endV && p.endV > p.v && !p.endCh ? p.endV - p.v + 1 : 1);
  });
  return out;
}

async function _renderWordStudyPanel(code, target) {
  var bodyEl = target || document.getElementById('sw-ws-body');
  if (!bodyEl) return;
  _wordPanelCode = code;
  bodyEl.innerHTML = '<p class="sw-tab-stub sw-tab-stub--loading">Loading…</p>';

  var lang = code.startsWith('G') ? 'greek' : 'hebrew';
  function quiet(p) { return Promise.resolve(p).catch(function () { return null; }); }
  if (!_lxxBridge && lang === 'hebrew') _lxxBridge = _fetchJson('../../data/strongs/lxx-bridge.json', {});

  var loaded = await Promise.all([
    loadStrongsCodes(lang, [code]).catch(function () { return {}; }),
    _fetchJson('../../data/strongs/refs/' + encodeURIComponent(code.toLowerCase()) + '.json', {}),
    lang === 'hebrew' ? _lxxBridge : {},
    quiet(loadBooks()),
    quiet(_loadParticles(lang)), quiet(_loadDebates()), quiet(_loadIdioms()),
    quiet(_loadCognates(lang)), quiet(_loadAuthorFreq(lang)), quiet(_loadSTContext()),
    _depth >= 3 ? quiet(_loadSemanticFields(lang)) : null,
    _studies || (_studies = _fetchJson('../../data/strongs/studies.json', {}))
  ]);
  if (_wordPanelCode !== code || (target && !document.querySelector('.sw-tab-btn--active[data-tab="dossier"]'))) return;   // another word or tab since
  var dict = loaded[0] || {}, refsData = loaded[1] || {}, bridge = (loaded[2] || {})[code];
  // The Semantic Neighborhood names its words by the dictionary: their entries, once the list is known.
  var near = ((_semanticCache[lang] || {})[code] || []).slice(0, 8).map(function (n) { return n.code; });
  if (near.length) {
    dict = (await loadStrongsCodes(lang, near).catch(function () { return dict; })) || dict;
    if (_wordPanelCode !== code) return;
  }
  var sEntry = dict[code];

  if (!sEntry && !refsData.lemma) {
    bodyEl.innerHTML = '<p class="sw-ws-placeholder">No entry found for <strong>' + _esc(code) + '</strong>.</p>';
    return;
  }
  sEntry = sEntry || {};

  var lemma    = refsData.lemma || sEntry.lemma || code;
  var translit = sEntry.translit || refsData.translit || '';
  var gloss    = sEntry.gloss || refsData.gloss || '';
  var refs     = refsData.refs || [];

  // ── Left column: the word and what is known about it ─────────────────
  var leftHtml = '<div class="sw-ws-lemma-card">'
    + '<div class="sw-ws-lemma-word"' + (lang === 'hebrew' ? ' lang="he"' : ' lang="grc"') + '>' + _esc(lemma) + '</div>'
    + (translit ? '<div class="sw-ws-lemma-translit">' + _esc(translit) + '</div>' : '')
    + (gloss ? '<div class="sw-ws-lemma-gloss">' + _esc(gloss) + '</div>' : '')
    + '<div class="sw-ws-lemma-pos">' + (lang === 'greek' ? 'Greek' : /^\(Aramaic\)/.test(sEntry.deriv || '') ? 'Aramaic' : 'Hebrew') + ' · ' + _esc(code) + '</div>'
    + '</div>';

  leftHtml += '<div style="margin-top:0.75rem;margin-bottom:0.5rem">'
    + '<button type="button" class="sw-add-deck-btn ws-btn ws-btn--sm" data-code="' + _esc(code) + '">'
    + (_isInDeck(code) ? '★ In Your Deck' : '☆ Add to Deck')
    + '</button>'
    + '<span class="sw-depth" role="group" aria-label="How much to show">' + ['Reader', 'Student', 'Scholar'].map(function (name, i) {
        return '<button type="button" class="sw-depth-btn' + (_depth === i + 1 ? ' sw-depth-btn--active' : '') + '" data-depth="' + (i + 1) + '" aria-pressed="' + (_depth === i + 1) + '">' + name + '</button>';
      }).join('') + '</span></div>';

  var study = (loaded[11] || {})[code];
  if (study) {
    leftHtml += '<section class="sw-ws-study"><div class="sw-ws-section-head">What it means</div><p>' + _studyProse(study.mean) + '</p>'
      + '<div class="sw-ws-section-head">Good to know</div><p>' + _studyProse(study.note) + '</p>'
      + '<div class="sw-ws-section-head">Read it in</div><p>' + study.see.map(_wordRefLink).join(' · ') + '</p>'
      + '<p class="sw-ws-madeby">Written by an AI model and not reviewed by a language scholar. Check it against the dictionary entries below. <a href="' + _resolve('../../about/') + '">How this is made</a></p></section>';
  }

  if (sEntry.def) {
    leftHtml += '<div class="sw-ws-section-head">Definition (Strong’s)</div>'
      + '<div class="sw-ws-prose">' + _esc(sEntry.def.replace(/[{}]/g, '')) + '</div>';
  }
  if (refsData.renders && refsData.renders.length) {
    leftHtml += '<div class="sw-ws-section-head">How the BSB translates it</div><div class="sw-ws-prose">'
      + refsData.renders.map(function (r) { return _esc(r[0]) + '\u00a0<span class="sw-ws-times">' + r[1].toLocaleString() + '</span>'; }).join(', ') + '</div>';
  }
  if (sEntry.kjv && sEntry.kjv !== gloss) {
    leftHtml += '<div class="sw-ws-section-head">In the King James Version (Strong\'s list)</div><div class="sw-ws-prose">'
      + _esc(sEntry.kjv.replace(/\[(?:idiom|phrase)\]\s*|(^|[\s,])[X+]\s+/g, '$1')) + '</div>';
  }
  if (sEntry.deriv) {
    leftHtml += '<div class="sw-ws-section-head">Origin</div>'
      + '<div class="sw-ws-prose">' + _esc(sEntry.deriv.replace(/;\s*$/, '')) + '</div>';
  }
  leftHtml += _renderGrammarSection(code, lang)
    + _renderDebateSection(code)
    + _renderIdiomAlertSection(code)
    + _renderAuthorFreqSection(code, lang)
    + _renderCognateSection(code)
    + _renderSemanticSection(code, lang, dict)
    + _renderSTContext(code)
    + _renderLxxBridge(bridge);

  leftHtml += lexSlot(code);   // the real Thayer or Brown-Driver-Briggs entry

  // ── Right column: where it occurs ─────────────────────────────────────
  var total = refsData.count || refs.length;
  var rightHtml = '<div class="sw-ws-section-head">Where it occurs</div>';
  if (refs.length) {
    rightHtml += '<p class="sw-ws-prose">' + total.toLocaleString() + (total === 1 ? ' time' : ' times') + ' in the '
      + (lang === 'greek' ? 'New Testament' : 'Old Testament') + '</p>'
      + _renderBookDistribution(_bookFreqFromRefs(refs), lang)
      + '<div class="sw-ws-refs" id="sw-ws-refs">' + refs.slice(0, _WORD_REFS_SHOWN).map(_wordRefLink).join('') + '</div>'
      + (refs.length > _WORD_REFS_SHOWN
          ? '<button type="button" class="ws-btn ws-btn--sm" id="sw-ws-refs-more">Show all ' + refs.length.toLocaleString() + ' references</button>' : '');
  } else {
    rightHtml += '<p class="sw-ws-prose">No references are listed for this word.</p>';
  }

  bodyEl.innerHTML = '<div class="sw-ws-detail"><div class="sw-ws-detail-left">' + leftHtml + '</div>'
    + '<div class="sw-ws-detail-right">' + rightHtml + '</div></div>';
  fillLexicon(bodyEl);

  // On the word page a reference opens the verse like anywhere else on the site; on the verse page
  // it opens that passage right there (the override set in initWorkshopPage).
  function wire() {
    var root = bodyEl.querySelector('.sw-ws-detail');
    if (_solo === 'word') wireRefLinks(root);
    else if (window.wireRefLinks) window.wireRefLinks(root);
  }
  wire();
  var moreBtn = bodyEl.querySelector('#sw-ws-refs-more');
  if (moreBtn) moreBtn.addEventListener('click', function () {
    bodyEl.querySelector('#sw-ws-refs').innerHTML = refs.map(_wordRefLink).join('');
    moreBtn.remove();
    wire();
  });

  bodyEl.querySelectorAll('.sw-depth-btn').forEach(function (b) {
    b.addEventListener('click', function () { _applyDepth(parseInt(b.dataset.depth, 10)); _renderWordStudyPanel(code, target); });
  });

  var deckBtn = bodyEl.querySelector('.sw-add-deck-btn[data-code]');
  if (deckBtn) deckBtn.addEventListener('click', function () {
    _fcToggleDeck(deckBtn.dataset.code);
    deckBtn.textContent = _isInDeck(deckBtn.dataset.code) ? '★ In Your Deck' : '☆ Add to Deck';
  });

  // Word-family and neighbour chips open that word here
  bodyEl.querySelectorAll('[data-code]').forEach(function (chip) {
    if (chip === deckBtn) return;
    function go(e) {
      var c = chip.dataset.code;
      if (c && c !== code) { e.preventDefault(); e.stopPropagation(); _lastWordCode = c; _renderWordStudyPanel(c, target); }
    }
    chip.addEventListener('click', go);
    chip.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') go(e); });
  });
}

// Study prose: *word* is a transliterated word, and a verse named in the text opens like any reference.
function _studyProse(text) {
  return _esc(text).replace(/\*([^*]+)\*/g, '<i>$1</i>')
    .replace(/(?:[123] )?[A-Z][a-z]+ \d+:\d+(?:-\d+)?/g, function (r) { return '<a class="ref" data-ref="' + r.replace('Psalm ', 'Psalms ') + '">' + r + '</a>'; });
}
function _wordRefLink(r) { return '<a class="ref" data-ref="' + _esc(r) + '">' + _esc(r) + '</a>'; }

/* ── Init ──────────────────────────────────────────────────── */
// P22 (docs/plans/OL-DESK-PLAN.md Phase 2): the /ol/word/ and /ol/verse/ routes reuse
// this whole app as solo facades — one mode, shell chrome hidden via CSS.
var _solo = location.pathname.indexOf('/ol/word') === 0 ? 'word'
          : location.pathname.indexOf('/ol/verse') === 0 ? 'verse' : null;

export async function initWorkshopPage() {
  if (_solo) document.body.classList.add('sw-solo', 'sw-solo-' + _solo);
  $layout = document.getElementById('ws-layout');
  if (_solo === 'word') _setStudyMode('word');

  // Wire word study search input
  var $wsInput = document.getElementById('sw-ws-input');
  if ($wsInput) {
    var _wsTimer;
    $wsInput.addEventListener('input', function() {
      clearTimeout(_wsTimer);
      _wsTimer = setTimeout(function() {
        var val = ($wsInput.value || '').trim();
        if (/^[GH]\d+$/i.test(val)) {
          // Exact Strong's code — render detail directly
          _renderWordStudyPanel(val.toUpperCase());
        } else if (val.length >= 2) {
          // Text search — run dict search if dictionary is open, otherwise just show detail hint
          _runDictSearch();
        }
      }, 300);
    });
    $wsInput.addEventListener('keydown', function(e) {
      if (e.key === 'Enter') {
        var val = ($wsInput.value || '').trim();
        if (val) _renderWordStudyPanel(val.startsWith('G') || val.startsWith('H') ? val.toUpperCase() : val);
      }
    });
  }

  // INTENT: Initialize depth from localStorage and wire all SW-A controls (passage study,
  //   translation mode toggle, depth selector) so they are live before any phase data loads.
  // CHANGE? If SK_DEPTH key changes, update _initDepth and _applyDepth. If new topbar buttons
  //   are added, wire them here in the same block.
  // VERIFY: Reload the verse page — depth buttons show correct active state. Typing a ref and clicking
  //   "Study Passage" switches the queue column to passage view; "browse vocabulary →" returns to it.
  _initDepth();

  // Passage entry — study button and Enter key
  const $studyBtn  = document.getElementById('sw-study-btn');
  const $refInput  = document.getElementById('sw-ref-input');

  // ── Version selector — populate from versions.json, re-study on change
  // INTENT: Lets users switch translation (BSB/KJV/ESV etc.) without leaving the verse page.
  //   On change, setVersion() persists the choice and _studyPassage() re-renders the tiles
  //   with the new translation text shown alongside interlinear.
  // CHANGE? If passage entry bar HTML structure changes, update getElementById('sw-version-sel').
  // VERIFY: Study John 1:1 in BSB → switch to KJV → passage re-renders with KJV translation text.
  var $versionSel = document.getElementById('sw-version-sel');
  if ($versionSel) {
    loadVersions().then(function(versions) {
      var current = englishVersion();   // the tiles are the Hebrew or Greek; the line above them is English
      versions.filter(function (v) { return v.id !== ORIGINAL; }).forEach(function(v) {
        var opt = document.createElement('option');
        opt.value = v.id;
        opt.textContent = v.id + (v.name ? ' — ' + v.name.replace(/^The /, '') : '');
        if (v.id === current) opt.selected = true;
        $versionSel.appendChild(opt);
      });
    }).catch(function() {
      var opt = document.createElement('option'); opt.value = 'BSB'; opt.textContent = 'BSB'; $versionSel.appendChild(opt);
    });
    $versionSel.addEventListener('change', function() {
      setVersion($versionSel.value);
      if (_passageRef) _studyPassage(_passageRef.raw || _passageRef.display);
    });
  }

  function _doStudy() {
    const ref = ($refInput.value || '').trim();
    if (ref) _studyPassage(ref);
  }
  $studyBtn.addEventListener('click', _doStudy);
  $refInput.addEventListener('keydown', function(e) {
    if (e.key === 'Enter') _doStudy();
  });

  // SW-N: Flashcard system init — load state, wire buttons, keyboard handler
  // INTENT: Load deck + progress on init; wire the nav button to open flashcard view;
  //   wire "Add to deck" clicks delegated from dossier; wire rating and reveal buttons
  //   delegated from the flashcard view; wire keyboard shortcuts.
  // CHANGE? If flashcard view HTML IDs change, update getElementById calls in _fcOpenView.
  // VERIFY: Click ★ on G3056 in dossier → nav badge shows 1; click "Flashcards" → view opens.
  _fcLoadState();
  _fcUpdateBadge();

  // INTENT: Override window.wireRefLinks with a verse-page version that routes .ref
  //   link clicks to _studyPassage() instead of the main-site Bible Gateway popup.
  //   Every passage tab and flashcard that calls wireRefLinks(el) benefits automatically.
  // CHANGE? If main wire.js changes the wireRefLinks API, update only this adapter.
  // VERIFY: Click any verse-sample link in the dossier or Synthesis tab → verse page
  //   passage study opens for that reference; no Bible Gateway popup appears.
  window.wireRefLinks = function(root) {
    (root || document).querySelectorAll('a.ref[data-ref], span.ref[data-ref]').forEach(function(el) {
      el.style.cursor = 'pointer';
      el.removeAttribute('href');
      el.addEventListener('click', function(e) {
        e.preventDefault();
        var ref = el.dataset.ref;
        if (ref) _studyPassage(ref);
      });
    });
  };

  var fcNavBtn = document.getElementById('sw-flashcard-nav-btn');
  if (fcNavBtn) fcNavBtn.addEventListener('click', _fcOpenView);

  var fcCloseBtn = document.getElementById('sw-fc-close-btn');
  if (fcCloseBtn) fcCloseBtn.addEventListener('click', _fcCloseView);

  var fcDoneClose = document.getElementById('sw-fc-done-close');
  if (fcDoneClose) fcDoneClose.addEventListener('click', _fcCloseView);

  var fcRevealBtn = document.getElementById('sw-fc-reveal-btn');
  if (fcRevealBtn) fcRevealBtn.addEventListener('click', _fcReveal);

  // Rating buttons
  var fcView = document.getElementById('sw-flashcard-view');
  if (fcView) {
    fcView.querySelectorAll('.sw-fc-rate-btn[data-rating]').forEach(function(btn) {
      btn.addEventListener('click', function() { _fcRate(btn.dataset.rating); });
    });
  }

  document.addEventListener('keydown', _fcKeyHandler);

  // SW-N: Auto-open word from URL param ?s=G3056 (set by the "Link to this word" button)
  // INTENT: If the page is loaded with ?s=<StrongsCode>, open the dossier for that code
  //   so sharing/bookmarking a direct word link works. Also supports ?ref=John+1:1 to
  //   pre-load a passage.
  // CHANGE? If URL scheme changes from ?s= to ?word=, update the key name here.
  // VERIFY: Navigate to /ol/word/?s=G3056 → page loads, λόγος dossier opens (the old
  //   /translation/workshop/?s=G3056 forwards here).
  //   Navigate with ?ref=Romans+8:1 → passage study loads automatically.
  var params = new URLSearchParams(location.search);
  var autoCode = params.get('s');
  var autoRef  = params.get('ref');
  if (params.get('fc') === '1') {
    // Deep link from Disciplines: straight into flashcard review.
    _fcOpenView();
  }
  if (autoCode) {
    await loadBooks();
    if (_solo === 'word') _renderWordStudyPanel(autoCode.toUpperCase());
    else _openWord(autoCode);
  } else if (autoRef) {
    await loadBooks();
    if ($refInput) $refInput.value = autoRef;
    _studyPassage(autoRef);
  }

  // P19: verse lock — a link-toggled verse page panel in the Desk follows the
  // linked reader's navigation (desk-frame.js dispatches bsw:desk-goto).
  // A solo Word Dossier panel ignores passage navigation — it follows words.
  window.addEventListener('bsw:desk-goto', async function (e) {
    if (_solo === 'word') return;
    var ref = e.detail && e.detail.ref;
    if (!ref) return;
    if (ref.indexOf(':') === -1) ref += ':1';
    await loadBooks();
    if ($refInput) $refInput.value = ref;
    _studyPassage(ref);
  });

  // P22 word lock: word taps in linked panels (reader word-tap, interlinear
  // tiles, another OL panel) drive this dossier.
  window.addEventListener('bsw:desk-word', async function (e) {
    var code = e.detail && e.detail.code;
    if (!code || !/^[GH]\d+$/i.test(code)) return;
    await loadBooks();
    if (_studyMode === 'word') _renderWordStudyPanel(code.toUpperCase());
    else _openWord(code.toUpperCase());
  });
}
