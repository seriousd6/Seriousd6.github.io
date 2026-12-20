/* entries/learn.js — the language lessons at /learn/greek/, /learn/hebrew/ and /learn/aramaic/ (data-lang on #ll-root says which).
 *
 * Home (no #): the lessons in order, what is due for review. #<lesson id>: one lesson on one page, in the
 * order words → idea → story → practice → Bible; the last ones are Bible chapters to read, each fetched when
 * opened. #review: cards for the words due today. #letters: the alphabet. #tables: every table in the course.
 *
 * What the reader has done is one flat record in localStorage (bsw_lessons), so two devices merge key by key:
 *   "greek:done:<lesson>" = date finished,  "greek:w:<word>" = [step 0–5, date next due]
 * A word known goes one step on (1, 3, 7, 16, 35, 90 days); a word missed starts again tomorrow.
 *
 * CHANGE? The lesson text is in scripts/lessons/greek*.py (then scripts/build-lessons.py --write) and hebrew*.py
 *   (then scripts/build-hebrew-lessons.py --write), aramaic*.py (scripts/build-aramaic-lessons.py --write).
 *   What differs between the languages on the page is in LANGS below.
 *   Keep the key in STORE_KEYS (store.js), or backups and Drive sync lose it.
 * VERIFY: /learn/greek/#dog-and-bread → tap κύων in the story: a card says "dog", KÜ-ohn, nominative.
 *   /learn/hebrew/#dog-and-bread → the same story runs right to left, and כֶּלֶב says "dog", KE-lev.
 */
'use strict';

import { boot } from '../core-boot.js';
import { _resolve } from '../core.js';
import { loadParsing, explainParsing } from '../parsing.js';
import { picture } from '../lesson-pictures.js';

var KEY = 'bsw_lessons', STEPS = [1, 3, 7, 16, 35, 90];
var root, tip, lang, data, L, names = {}, rec = {};
var LANGS = {
  greek: {
    name: 'Greek', code: 'grc', dir: 'ltr', letters: 'Ͱ-Ͽἀ-῿̀-ͯ', joins: ' ,', order: 'ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ',
    lead: 'Read the New Testament in the language it was written in. You start with the letters, read picture stories from the third lesson, and by the end you read the whole of 1 John.',
    foot: 'Pronunciation is the one taught in most Bible colleges (Erasmian). The stories are written for this course unless one says otherwise: some retell a Gospel story or one of Aesop’s fables in easy Greek. Nearly every Greek form in them is in the New Testament; the few that are not are made by the regular rules. Every Bible line is word for word. Grammar follows J. G. Machen, <i>New Testament Greek for Beginners</i> (1923). Your progress is kept with your other notes, on this device.',
    alphabet: 'All 24 letters, in order: the capital, the small letter, and its sound.', pairs: 'Pairs that make one sound',
    bible: 'From the New Testament', grammar: 'Machen, ', keep: 'John uses each of these more than once in the letter.'
  },
  hebrew: {
    name: 'Hebrew', code: 'he', dir: 'rtl', letters: '\u0590-\u05ff', joins: ' ', order: 'אבגדהוזחטיכלמנסעפצקרשת',
    lead: 'Read the Old Testament in the language it was written in. You start with the letters, read picture stories from the fourth lesson, and by the end you read the whole of Jonah and of Ruth.',
    foot: 'Pronunciation is the one used in Israel today; the syllable to lean on is in capitals. The stories are written for this course unless one says otherwise: many retell a Bible story or one of Aesop’s fables in easy Hebrew. Nearly every Hebrew form in them is in the Old Testament; the few that are not are made by the regular rules. Every Bible line is word for word. Grammar follows A. B. Davidson, <i>An Introductory Hebrew Grammar</i>. Your progress is kept with your other notes, on this device.',
    alphabet: 'All 22 letters, in order, and the vowel signs. Hebrew runs from right to left and has no capitals.', pairs: '',
    bible: 'From the Old Testament', grammar: 'Davidson, ', keep: 'The books of Jonah and Ruth use each of these more than once.'
  },
  aramaic: {
    name: 'Aramaic', code: 'arc', dir: 'rtl', letters: '\u0590-\u05ff', joins: ' ', order: 'אבגדהוזחטיכלמנסעפצקרשת',
    lead: 'Read the Aramaic chapters of the Bible, Daniel 2 to 7, in the language they were written in. Aramaic uses the Hebrew letters: learn them first in <a href="/learn/hebrew/">the first three Hebrew lessons</a>. The stories retell Daniel, and by the end you read the six chapters themselves.',
    foot: 'Pronunciation is the one the Hebrew course uses; the syllable to lean on is in capitals. The stories are written for this course: they retell Daniel 2 to 7 in easy Aramaic. Every Aramaic form in them is in the Aramaic chapters of the Old Testament, or made by the regular rules. Every Bible line is word for word. The grammar is drawn from Daniel and Ezra themselves; for more, W. Riggs, <i>A Manual of the Chaldee Language</i> (1858), is free to read. Your progress is kept with your other notes, on this device.',
    alphabet: '', pairs: '',
    bible: 'From Daniel', grammar: 'Riggs, ', keep: 'Daniel 2 to 7 use each of these more than once.'
  }
};

// ── the reader's record ──────────────────────────────────────────────────────
function load() { try { rec = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { rec = {}; } }
function save() { try { localStorage.setItem(KEY, JSON.stringify(rec)); } catch (e) {} }
function day(plus) { var d = new Date(); d.setDate(d.getDate() + (plus || 0)); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }
function isDone(id) { return !!rec[lang + ':done:' + id]; }

function cards() {                                       // every word card, by its key
  var out = {};
  data.lessons.forEach(function (l) {
    (l.words || []).concat(l.also || [], (l.bible || {}).words || []).forEach(function (w) { out[w.k] = w; });
  });
  return out;
}
function due() {
  var all = cards(), t = day(), pre = lang + ':w:';
  return Object.keys(rec).filter(function (k) { return k.indexOf(pre) === 0 && rec[k][1] <= t && all[k.slice(pre.length)]; })
    .map(function (k) { return all[k.slice(pre.length)]; });
}

// ── small helpers ────────────────────────────────────────────────────────────
function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
/* Plain lesson prose: **bold**, and Greek or Hebrew marked as such. Bold can stop inside a word (οἴκ**ῳ**), so it is set first. */
function prose(s) {
  var ls = L.letters, run = new RegExp('([' + ls + ']+(?:[' + L.joins + ']+[' + ls + ']+)*)', 'g'), open = '<span' + langAttr() + '>';
  var mark = function (x) { return x.replace(run, open + '$1</span>'); };
  s = esc(s).replace(/\*\*(.+?)\*\*/g, '\u0001$1\u0002');
  if (L.dir === 'rtl') {                                  // the hyphen of an ending, and the dots of a beginning, run right to left with it
    ls += '\ue000\ue001';
    s = s.replace(/-(?=[\u0001\u0002]?[\u0591-\u05ea])|([\u0591-\u05ea][\u0001\u0002]?)-/g, '$1\ue000').replace(/([\u0591-\u05ea][\u0001\u0002]?)…/g, '$1\ue001');
    run = new RegExp('([' + ls + ']+(?:[' + L.joins + ']+[' + ls + ']+)*)', 'g');
  }
  return s
    .replace(new RegExp('[\u0001\u0002' + ls + ']+', 'g'), function (x) {   // one word, bold or part bold, is one piece
      return /^[^\u0001\u0002]*(\u0001[^\u0001\u0002]+\u0002[^\u0001\u0002]*)*$/.test(x) && x.replace(/[\u0001\u0002]/g, '') ? open + x + '</span>' : mark(x);
    }).replace(/\u0001/g, '<b>').replace(/\u0002/g, '</b>').replace(/\ue000/g, '-').replace(/\ue001/g, '…');
}
/* The language of a piece of text, and its direction where that is not the page's. */
function langAttr() { return ' lang="' + L.code + '"' + (L.dir === 'rtl' ? ' dir="rtl"' : ''); }
function gr(s) { return '<span' + langAttr() + '>' + esc(s) + '</span>'; }
function shuffle(a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
function wordButtons(words, skip) {
  return words.map(function (w, i) {
    var stop = w[5].replace(/\s+—\s*$/, '');
    var dots = esc(stop.replace(/\s+$/, '')), one = function (h) { return dots && dots !== '־' ? '<span class="ll-nb">' + h + dots + '</span>' : h + dots; };     // a stop never starts a line
    if (i === skip) return one('<span class="ll-gap" data-gap> </span>') + (/־$/.test(w[5]) ? '' : ' ');
    return one('<button type="button" class="ll-w' + (w[6] ? ' is-new' : '') + '" data-w=\'' + esc(JSON.stringify(w)).replace(/'/g, '&#39;') + '\'>' + esc(w[0]) + '</button>') + (/ —/.test(w[5]) ? '<br>' : /־$/.test(w[5]) ? '' : ' ');
  }).join('');
}

// ── the card under a tapped word ─────────────────────────────────────────────
function showTip(btn) {
  var w = JSON.parse(btn.dataset.w), g = w[1] in data.dict ? data.dict[w[1]] : w[1], x = explainParsing(w[2], names, lang === 'greek' ? false : lang);
  document.querySelectorAll('.ll-w.is-on').forEach(function (b) { b.classList.remove('is-on'); });
  btn.classList.add('is-on');
  var line = x ? x.line : '';
  tip.innerHTML = '<button type="button" class="ll-tip__x" aria-label="Close">×</button>' +
    '<p class="ll-tip__top">' + gr(w[0]) + ' <span class="ll-say">' + esc(w[4]) + '</span></p>' +
    '<p class="ll-tip__en">' + esc(w[3]) + '</p>' +
    (line ? '<p class="ll-tip__form">' + esc(line) + '</p>' : '') +
    (g ? '<p class="ll-tip__more"><a href="/ol/word/?s=' + encodeURIComponent(g) + '" target="_blank" rel="noopener">Everything about this word</a></p>' : '');
  tip.hidden = false;
}
function hideTip() { tip.hidden = true; document.querySelectorAll('.ll-w.is-on').forEach(function (b) { b.classList.remove('is-on'); }); }

// ── home ─────────────────────────────────────────────────────────────────────
function home() {
  var n = due().length, next = data.lessons.filter(function (l) { return !isDone(l.id); })[0];
  var learnt = Object.keys(rec).filter(function (k) { return k.indexOf(lang + ':w:') === 0; }).length;
  document.title = 'Learn ' + L.name + ' — Kingdom Bible Study';
  root.innerHTML = '<h1>Learn ' + L.name + '</h1>' +
    '<p class="ll-lead">' + L.lead + '</p>' +
    '<div class="ll-now">' +
      (next ? '<a class="ll-btn" href="#' + next.id + '">' + (learnt || isDone(data.lessons[0].id) ? 'Go on: ' : 'Start: ') + esc(next.title) + '</a>' : '<p class="ll-fin">You have finished every lesson.</p>') +
      (learnt ? (n ? '<a class="ll-btn ll-btn--2" href="#review">Review ' + n + (n === 1 ? ' word' : ' words') + '</a>' : '<span class="ll-quiet">No words to review today.</span>') : '') +
      '<a class="ll-link" href="' + (L.alphabet ? '#letters' : '/learn/hebrew/#letters') + '">The alphabet</a><a class="ll-link" href="#tables">All the tables</a>' +
    '</div>' + parts(next ? next.n : 1) +
    '<p class="ll-small">' + L.foot + '</p>';
}
/* The course in its parts; the one the reader has got to stands open. */
function parts(now) {
  var starts = data.parts.map(function (p) { return data.lessons.filter(function (l) { return l.id === p[0]; })[0].n; }).concat(data.lessons.length + 1);
  return data.parts.map(function (p, i) {
    var ls = data.lessons.slice(starts[i] - 1, starts[i + 1] - 1), fin = ls.filter(function (l) { return isDone(l.id); }).length;
    return '<details class="ll-part"' + (now >= starts[i] && now < starts[i + 1] ? ' open' : '') + '><summary><h2>' + esc(p[1]) + '</h2><span class="ll-part__n">' + (fin ? fin + ' of ' + ls.length + ' finished' : 'Lessons ' + starts[i] + ' to ' + (starts[i + 1] - 1)) + '</span><span class="ll-part__sub">' + esc(p[2]) + '</span></summary>' +
    '<ol class="ll-list">' + ls.map(function (l) {
      return '<li><a href="#' + l.id + '"' + (isDone(l.id) ? ' class="is-done"' : '') + '><span class="ll-list__n">' + (isDone(l.id) ? '<span role="img" aria-label="Finished">✓</span>' : l.n) + '</span>' +
        '<span><b>' + esc(l.title) + '</b><span class="ll-list__sub">' + esc(l.sub) + '</span></span></a></li>';
    }).join('') + '</ol></details>';
  }).join('');
}

// ── every table in one place ─────────────────────────────────────────────────
function tables() {
  document.title = 'All the tables — Learn ' + L.name;
  root.innerHTML = back() + '<h1>All the tables</h1><p class="ll-lead">The forms, in the order the course teaches them. Each links to the lesson that explains it.</p>' + data.lessons.filter(function (l) { return l.table; }).map(function (l) {
    return '<section class="ll-one">' + tableHtml(l.table) + '<a class="ll-link" href="#' + l.id + '">Lesson ' + l.n + ': ' + esc(l.title) + '</a></section>';
  }).join('');
}

// ── the alphabet ─────────────────────────────────────────────────────────────
function letterTable(ls) {
  return '<div class="ll-letters">' + ls.map(function (x) {
    return '<div class="ll-letter"><span class="ll-letter__g">' + gr(x[0]) + (x[1] ? ' ' + gr(x[1]) : '') + '</span><span class="ll-letter__s">' + esc(x[3]) + '</span><span class="ll-letter__n">' + esc(x[2]) + ', as in ' + esc(x[4]) + '</span></div>';
  }).join('') + '</div>';
}
function pairTable(ps, title) {
  return '<h3>' + esc(title || L.pairs) + '</h3><div class="ll-letters">' + ps.map(function (x) {
    return '<div class="ll-letter"><span class="ll-letter__g">' + gr(x[0]) + '</span><span class="ll-letter__s">' + esc(x[1]) + '</span><span class="ll-letter__n">as in ' + esc(x[2]) + '</span></div>';
  }).join('') + '</div>';
}
function alphabet() {
  var ls = data.lessons.filter(function (l) { return l.letters; });
  var all = ls.reduce(function (a, l) { return a.concat(l.letters); }, []).sort(function (a, b) { return L.order.indexOf(a[0][0]) - L.order.indexOf(b[0][0]); });
  document.title = 'The alphabet — Learn ' + L.name;
  root.innerHTML = back() + '<h1>The ' + L.name + ' alphabet</h1><p class="ll-lead">' + L.alphabet + '</p>' + letterTable(all) + ls.map(function (l) { return l.pairs ? pairTable(l.pairs, l.pairsTitle) : ''; }).join('');
}

// ── a lesson ─────────────────────────────────────────────────────────────────
function back() { return '<p class="ll-back"><a href="#">← All lessons</a></p>'; }
function wordCards(ws) {
  return '<ul class="ll-words">' + ws.map(function (w) {
    return '<li><span class="ll-words__g">' + gr(w.show) + '</span><span class="ll-say">' + esc(w.say) + '</span><span class="ll-words__en">' + esc(w.en) + '</span></li>';
  }).join('') + '</ul>';
}
function tableHtml(t) {
  return '<div class="ll-scroll"><table class="ll-table"><caption>' + esc(t.title) + '</caption><thead><tr>' + t.cols.map(function (c) { return c ? '<th scope="col">' + esc(c) + '</th>' : '<td></td>'; }).join('') + '</tr></thead><tbody>' +
    t.rows.map(function (r) { return '<tr><th scope="row">' + prose(r[0]) + '</th>' + r.slice(1).map(function (c) { return '<td' + langAttr() + '>' + esc(c) + '</td>'; }).join('') + '</tr>'; }).join('') + '</tbody></table></div>';
}
function bookName(b) { return b.replace(/^(\d?)(.)/, function (x, n, c) { return (n ? n + ' ' : '') + c.toUpperCase(); }); }
function refLink(r) {
  var ref = bookName(r[0]) + ' ' + r[1] + (r[2] ? ':' + r[2] : '');
  return '<a class="ll-link" href="/read/?ref=' + encodeURIComponent(ref) + '&amp;v=HEB-GRK">' + ref + '</a>';
}

function lesson(l) {
  document.title = l.title + ' — Learn ' + L.name;
  var h = back() + '<p class="ll-n">Lesson ' + l.n + ' of ' + data.lessons.length + '</p><h1>' + esc(l.title) + '</h1><p class="ll-lead">' + esc(l.sub) + '</p>';
  var idea = '<section><h2>' + (l.letters ? 'How they work' : 'The idea') + '</h2>' + l.idea.map(function (p) { return '<p>' + prose(p) + '</p>'; }).join('') + (l.table ? tableHtml(l.table) : '') + '</section>';
  if (l.letters) {
    h += '<section><h2>The letters</h2>' + letterTable(l.letters) + (l.pairs ? pairTable(l.pairs, l.pairsTitle) : '') + '</section>' + idea +
      '<section><h2>Read</h2><p>' + esc(l.readIntro) + '</p><ul class="ll-read">' + l.read.map(function (r, i) {
        return '<li><button type="button" data-read="' + i + '" aria-expanded="false">' + gr(r[0]) + '</button><span hidden><span class="ll-say">' + esc(r[3]) + '</span> ' + esc(r[1]) + (r[2] !== r[1] ? '. Think of ' + esc(r[2]) : '') + '.</span></li>';
      }).join('') + '</ul></section>';
  } else {
    h += '<section><h2>New words</h2>' + wordCards(l.words) + (l.also.length ? '<h3>New forms of words you know</h3>' + wordCards(l.also) : '') + '</section>' + idea +
      '<section><h2>' + wordLine(l.story.title) + '</h2><p class="ll-story-en">' + esc(l.story.en) + (/[.?!]$/.test(l.story.en) ? '' : '.') + ' Read it aloud. Tap any word you are not sure of; ask for the English last.</p>' +
      '<ol class="ll-story">' + l.story.frames.map(function (f) {
        return '<li>' + picture(f.pic) + '<p class="ll-line"' + langAttr() + '>' + wordButtons(f.w) + '</p><button type="button" class="ll-en-btn" data-en aria-expanded="false">English</button><p class="ll-en" hidden>' + esc(f.en) + '</p></li>';
      }).join('') + '</ol><p class="ll-small">' + esc(l.story.note) + '</p></section>';
  }
  h += '<section id="ll-practice"><h2>Practice</h2><div id="ll-quiz"></div></section>';
  if (l.bible) {
    h += '<section class="ll-bible"><h2>' + L.bible + '</h2>' + (l.bible.words.length ? wordCards(l.bible.words) : '') +
      l.bible.lines.map(function (b) { return '<blockquote><p class="ll-line"' + langAttr() + '>' + wordButtons(b.w) + '</p><button type="button" class="ll-en-btn" data-en aria-expanded="false">English</button><p class="ll-en" hidden>' + esc(b.en) + '</p><footer>' + (b.whole ? '' : 'From ') + refLink(b.ref) + '</footer></blockquote>'; }).join('') +
      '<p>' + prose(l.bible.note) + '</p></section>';
  }
  h += '<div class="ll-end" id="ll-end"></div>' + (l.machen ? '<p class="ll-small">More on this: ' + (/^section/.test(l.machen) ? L.grammar : '') + esc(l.machen) + '.</p>' : '');
  root.innerHTML = h;
  quiz(l);
  ending(l);
}

// ── a chapter to read ────────────────────────────────────────────────────────
function reading(l) {
  document.title = l.title + ' — Learn ' + L.name;
  var name = bookName(l.ref[0]) + ' ' + l.ref[1];
  root.innerHTML = back() + '<p class="ll-n">Lesson ' + l.n + ' of ' + data.lessons.length + '</p><h1>' + esc(l.title) + '</h1><p class="ll-lead">' + esc(l.sub) + '</p>' +
    '<section><h2>Before you read</h2>' + l.idea.map(function (p) { return '<p>' + prose(p) + '</p>'; }).join('') + '</section>' +
    (l.words.length ? '<section><h2>New words worth keeping</h2><p>' + L.keep + ' They will come back for review.</p>' + wordCards(l.words) + '</section>' : '') +
    (l.once.length ? '<section><h2>Words used only here</h2><p>No need to learn these now. They are underlined in the text, and a tap gives the meaning.</p>' + wordCards(l.once) + '</section>' : '') +
    '<section><h2>' + esc(name) + '</h2><p class="ll-story-en">Read it aloud. Tap any word you are not sure of; ask for the English last.</p><div id="ll-chapter"><p class="ll-wait">Opening the chapter…</p></div><p class="ll-small">English: Berean Standard Bible. ' + refLink(l.ref) + '</p></section>' +
    '<div class="ll-end" id="ll-end"></div>';
  ending(l);
  var box = document.getElementById('ll-chapter');
  fetch(_resolve('../../data/lessons/' + lang + '-' + l.id + '.json')).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(function (d) {
    box.innerHTML = '<ol class="ll-verses">' + d.verses.map(function (v) {
      return '<li><p class="ll-line"' + langAttr() + '><span class="ll-v" lang="en">' + v.v + '</span> ' + wordButtons(v.w) + '</p><button type="button" class="ll-en-btn" data-en aria-expanded="false" aria-label="English of verse ' + v.v + '">English</button><p class="ll-en" hidden>' + esc(v.en) + '</p></li>';
    }).join('') + '</ol>';
  }).catch(function () { box.innerHTML = '<p>The chapter could not be opened. Check your connection and reload the page.</p>'; });
}
function wordLine(ws) { return '<span' + langAttr() + '>' + ws.map(function (w) { return esc(w[0] + w[5].replace(/\s+$/, '')) + (/־$/.test(w[5]) ? '' : ' '); }).join('').trim() + '</span>'; }

function ending(l) {
  var next = data.lessons[l.n], box = document.getElementById('ll-end');
  box.innerHTML = isDone(l.id)
    ? '<p class="ll-fin">✓ Finished.' + (l.words ? ' Its words will come back for review.' : '') + '</p>' + (next ? '<a class="ll-btn" href="#' + next.id + '">Next: ' + esc(next.title) + '</a>' : '<a class="ll-btn" href="#">All lessons</a>')
    : '<button type="button" class="ll-btn" data-done="' + l.id + '">I have finished this lesson</button>';
}
function finish(id) {
  var l = data.lessons.filter(function (x) { return x.id === id; })[0];
  rec[lang + ':done:' + id] = day();
  (l.words || []).concat(l.also || [], (l.bible || {}).words || []).forEach(function (w) { var k = lang + ':w:' + w.k; if (!rec[k]) rec[k] = [0, day(1)]; });
  save(); ending(l);
}

// ── practice ─────────────────────────────────────────────────────────────────
function questions(l) {
  if (!l.letters) {
    var qs = l.practice.slice();
    if (l.table && l.table.fill) qs.push({ t: 'table' });
    // a few of the lesson's own words first, so the gaps do not rest on guessing
    var ws = shuffle(l.words.concat(l.also)).slice(0, 4), pool = Object.values(cards());
    return ws.map(function (w) {
      var wrong = shuffle(pool.filter(function (x) { return x.en !== w.en && x.en.split(/[ ,]/)[0] !== w.en.split(/[ ,]/)[0]; })).slice(0, 3).map(function (x) { return x.en; });
      return { t: 'word', g: w.show, opts: [w.en].concat(wrong), why: '' };
    }).concat(qs);
  }
  var all = data.lessons.filter(function (x) { return x.letters && x.n <= l.n; }).reduce(function (a, x) { return a.concat(x.letters); }, []);
  return shuffle(l.letters).slice(0, 8).map(function (x) {
    var small = (x[1] || x[0]).split(' ')[0];
    return { t: 'word', ask: 'What sound is this?', g: small, opts: [x[3]].concat(shuffle(all.filter(function (y) { return y[3] !== x[3]; })).slice(0, 3).map(function (y) { return y[3]; })), why: 'This is ' + x[2] + ', as in ' + x[4] + '.' };
  });
}
function quiz(l) {
  var box = document.getElementById('ll-quiz'), qs = questions(l), at = 0, right = 0;
  function step() {
    if (at >= qs.length) {
      box.innerHTML = '<p class="ll-q__sum" tabindex="-1">' + right + ' of ' + qs.length + ' right the first time.</p><button type="button" class="ll-btn ll-btn--2" data-again>Practise again</button>';
      box.querySelector('[data-again]').onclick = function () { qs = questions(l); at = right = 0; step(); };
      return;
    }
    var q = qs[at], first = true;
    var head = '<p class="ll-q__n">' + (at + 1) + ' of ' + qs.length + '</p>';
    if (q.t === 'table') { table(head); return; }
    var body = q.t === 'word' ? '<p class="ll-q__ask">' + (q.ask || 'What does this mean?') + '</p><p class="ll-q__big"' + langAttr() + '>' + esc(q.g) + '</p>'
      : q.t === 'mean' ? '<p class="ll-q__ask">What does this say?</p><p class="ll-line"' + langAttr() + '>' + wordButtons(q.w) + '</p>'
      : '<p class="ll-q__ask">Which word fits? <span class="ll-q__en">“' + esc(q.en) + '”</span></p><p class="ll-line"' + langAttr() + '>' + wordButtons(q.w, q.at) + '</p>';
    var greek = q.t === 'gap';
    box.innerHTML = '<div class="ll-q">' + head + body + '<div class="ll-q__opts">' + shuffle(q.opts).map(function (o) { return '<button type="button"' + (greek ? langAttr() : '') + ' data-o="' + esc(o) + '">' + esc(o) + '</button>'; }).join('') + '</div><div class="ll-q__say" role="status"></div></div>';
    var say = box.querySelector('.ll-q__say');
    box.querySelector('.ll-q__opts').onclick = function (e) {
      var b = e.target.closest('button'); if (!b || b.disabled) return;
      if (b.dataset.o !== q.opts[0]) { b.disabled = true; b.classList.add('is-no'); first = false; say.innerHTML = '<p>Not that one. Try again.</p>'; return; }
      if (first) right++;
      b.classList.add('is-yes');
      box.querySelectorAll('.ll-q__opts button').forEach(function (x) { x.disabled = true; });
      var gap = box.querySelector('[data-gap]'); if (gap) { gap.textContent = q.opts[0]; gap.classList.add('is-full'); }
      next(say, q.why);
    };
  }
  function next(say, why) {
    say.innerHTML = '<p><b>Yes.</b> ' + prose(why || '') + '</p><button type="button" class="ll-btn ll-btn--2">' + (at + 1 < qs.length ? 'Next' : 'Finish practice') + '</button>';
    var n = say.querySelector('button'); n.onclick = function () { at++; step(); }; n.focus({ preventScroll: true });
  }
  function table(head) {                                 // fill the lesson's table from its own forms
    var t = l.table, want = [], clean = true, cur = 0;
    t.rows.forEach(function (r) { r.slice(1).forEach(function (c) { want.push(c); }); });
    var i = 0, rows = t.rows.map(function (r) { return '<tr><th scope="row">' + prose(r[0]) + '</th>' + r.slice(1).map(function () { return '<td' + langAttr() + ' data-c="' + (i++) + '"></td>'; }).join('') + '</tr>'; }).join('');
    box.innerHTML = '<div class="ll-q">' + head + '<p class="ll-q__ask">Fill in the table. Choose the form for the marked box.</p><div class="ll-scroll"><table class="ll-table"><thead><tr>' + t.cols.map(function (c) { return c ? '<th scope="col">' + esc(c) + '</th>' : '<td></td>'; }).join('') + '</tr></thead><tbody>' + rows + '</tbody></table></div><div class="ll-q__opts">' +
      shuffle(want.map(function (w, k) { return k; })).map(function (k) { return '<button type="button"' + langAttr() + ' data-k="' + k + '">' + esc(want[k]) + '</button>'; }).join('') + '</div><div class="ll-q__say" role="status"></div></div>';
    var say = box.querySelector('.ll-q__say');
    function mark() { box.querySelectorAll('[data-c]').forEach(function (c) { c.classList.toggle('is-now', +c.dataset.c === cur); }); }
    mark();
    box.querySelector('.ll-q__opts').onclick = function (e) {
      var b = e.target.closest('button'); if (!b || b.disabled) return;
      if (b.textContent !== want[cur]) { clean = false; b.classList.remove('is-no'); void b.offsetWidth; b.classList.add('is-no'); say.innerHTML = '<p>Not that one. Try again.</p>'; return; }
      say.innerHTML = ''; b.disabled = true; b.hidden = true;
      box.querySelectorAll('.ll-q__opts .is-no').forEach(function (x) { x.classList.remove('is-no'); });
      box.querySelector('[data-c="' + cur + '"]').textContent = want[cur]; cur++; mark();
      if (cur === want.length) { if (clean) right++; next(say, 'The whole table is right.'); }
    };
  }
  step();
}

// ── review ───────────────────────────────────────────────────────────────────
function review() {
  var list = shuffle(due()), total = list.length, at = 0;
  function step() {
    if (at >= total) {
      root.innerHTML = back() + '<h1>Review</h1><p class="ll-lead">' + (total ? 'Done: ' + total + (total === 1 ? ' word.' : ' words.') + ' The ones you knew will wait longer before they return.' : 'No words to review today. Finish a lesson and its words will come back the next day.') + '</p><a class="ll-btn" href="#">All lessons</a>';
      return;
    }
    var w = list[at];
    root.innerHTML = back() + '<h1>Review</h1><p class="ll-q__n">' + (at + 1) + ' of ' + total + '</p><div class="ll-card"><p class="ll-q__big"' + langAttr() + '>' + esc(w.show) + '</p><div data-face><button type="button" class="ll-btn">Show the meaning</button></div></div>';
    var face = root.querySelector('[data-face]');
    face.firstChild.onclick = function () {
      face.innerHTML = '<p class="ll-say">' + esc(w.say) + '</p><p class="ll-card__en">' + esc(w.en) + '</p><div class="ll-card__btns"><button type="button" class="ll-btn ll-btn--2" data-v="0">Not yet</button><button type="button" class="ll-btn" data-v="1">I knew it</button></div>';
      face.querySelectorAll('[data-v]').forEach(function (b) {
        b.onclick = function () {
          var k = lang + ':w:' + w.k, s = b.dataset.v === '1' ? Math.min((rec[k] || [0])[0] + 1, STEPS.length - 1) : 0;
          rec[k] = [s, day(STEPS[s])]; save(); at++; step();
        };
      });
      face.querySelector('[data-v="1"]').focus({ preventScroll: true });
    };
  }
  step();
}

// ── moving about ─────────────────────────────────────────────────────────────
function route() {
  hideTip();
  var id = decodeURIComponent(location.hash.slice(1)), l = data.lessons.filter(function (x) { return x.id === id; })[0];
  if (l) { if (l.ref) reading(l); else lesson(l); } else if (id === 'tables') tables(); else if (id === 'review') review(); else if (id === 'letters') alphabet(); else home();
  window.scrollTo(0, 0);
}

boot(function () {
  root = document.getElementById('ll-root'); tip = document.getElementById('ll-tip');
  lang = root.dataset.lang; L = LANGS[lang]; load();
  root.addEventListener('click', function (e) {
    var b = e.target.closest('.ll-w'); if (b) { b.classList.contains('is-on') ? hideTip() : showTip(b); return; }
    b = e.target.closest('[data-en]'); if (b) { var p = b.nextElementSibling, open = p.hidden; p.hidden = !open; b.setAttribute('aria-expanded', open); b.textContent = open ? 'Hide English' : 'English'; b.removeAttribute('aria-label'); return; }
    b = e.target.closest('[data-read]'); if (b) { var s = b.nextElementSibling; s.hidden = !s.hidden; b.setAttribute('aria-expanded', !s.hidden); return; }
    b = e.target.closest('[data-done]'); if (b) finish(b.dataset.done);
  });
  tip.addEventListener('click', function (e) { if (e.target.closest('.ll-tip__x')) hideTip(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') hideTip(); });
  fetch(_resolve('../../data/lessons/' + lang + '.json')).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(function (d) {
    data = d; window.addEventListener('hashchange', route); route();
    loadParsing().then(function (n) { names = n; });
  }).catch(function () { root.innerHTML = '<h1>Learn ' + L.name + '</h1><p>The lessons could not be opened. Check your connection and reload the page.</p>'; });
});
