/* parsing.js — says what a parsing code means in plain words.
 *
 * "V-AIA-3S" becomes "Verb · aorist indicative active · 3rd person singular", with a sentence for each
 * feature a reader can use ("Aorist: the action seen as a whole, usually a simple past").
 *
 * CHANGE? The codes and their names come from data/grammar/parsing.json (scripts/build-interlinear.py).
 *   The plain sentences are the two lists below, tried in order against the full name of each part.
 * VERIFY: /read/?ref=John+3:16 with Interlinear on → tap ἠγάπησεν: aorist, indicative, active explained.
 *   Genesis 1:1 → tap the first word: "in, by, with" + noun, feminine singular.
 */
'use strict';

import { _resolve } from './core.js';

var _names = null;
export function loadParsing() {
  if (!_names) {
    _names = fetch(_resolve('../../data/grammar/parsing.json'))
      .then(function (r) { return r.ok ? r.json() : {}; })
      .catch(function () { _names = null; return {}; });
  }
  return _names;
}

var GREEK = [
  [/^Verb.*Pluperfect/, 'Pluperfect', 'already finished, with its result standing, at a moment in the past'],
  [/^Verb.*(?:^|[^u])Perfect/, 'Perfect', 'done in the past, with a result that still stands'],
  [/^Verb.*Imperfect/, 'Imperfect', 'going on, or done again and again, in the past'],
  [/^Verb.*Aorist Indicative/, 'Aorist', 'the action seen as a whole, usually a simple past'],
  [/^Verb.*Aorist/, 'Aorist', 'the action seen as a whole, without saying how long it took'],
  [/^Verb.*Present/, 'Present', 'the action seen as going on or repeated'],
  [/^Verb.*Future/, 'Future', 'still to come'],
  [/^Verb.*Indicative/, 'Indicative', 'stated as a fact, or asked about as one'],
  [/^Verb.*Subjunctive/, 'Subjunctive', 'what may happen, is intended, or is urged'],
  [/^Verb.*Imperative/, 'Imperative', 'a command or a request'],
  [/^Verb.*Optative/, 'Optative', 'a wish, or a remote possibility'],
  [/^Verb.*Infinitive/, 'Infinitive', '“to do” the action; often gives a purpose or result'],
  [/^Verb.*Participle/, 'Participle', 'a verb used to describe: “loving”, “having loved”, “the one who loves”'],
  [/^Verb.*Middle or Passive/, 'Middle or passive', 'this form can be either; the sentence decides. Many such verbs are simply active in English'],
  [/^Verb.*Passive/, 'Passive', 'the subject receives the action'],
  [/^Verb.*Middle/, 'Middle', 'the subject acts on or for itself. Many such verbs are simply active in English'],
  [/^Verb.*Active/, 'Active', 'the subject does the action'],
  [/Nominative/, 'Nominative', 'the subject, or what the subject is said to be'],
  [/Genitive/, 'Genitive', 'most often “of”: belonging, source or kind'],
  [/Dative/, 'Dative', '“to”, “for”, “in”, “with” or “by”'],
  [/Accusative/, 'Accusative', 'what the action is done to, or where it is headed'],
  [/Vocative/, 'Vocative', 'the person spoken to'],
  [/Comparative/, 'Comparative', '“more” or “-er”'],
  [/Superlative/, 'Superlative', '“most” or “-est”']
];
var HEBREW = [
  [/^Preposition-b/, 'Beginning b-', '“in”, “by”, “with”'], [/^Preposition-l/, 'Beginning l-', '“to”, “for”'],
  [/^Preposition-k/, 'Beginning k-', '“like”, “as”'], [/^Preposition-m/, 'Beginning m-', '“from”'],
  [/^Conjunctive waw/, 'Beginning w-', '“and”, “but”, “then”'],
  [/Article$/, 'Article', '“the”'],
  [/^Direct object marker/, 'Object marker', 'shows what the action is done to; it has no English word'],
  [/ Qal /, 'Qal', 'the simple form of the verb'],
  [/ Nifal /, 'Nifal', 'passive, or done to oneself: “was seen”, “hid himself”'],
  [/ Piel /, 'Piel', 'often stronger, or bringing about a state: “broke to pieces”, “made holy”'],
  [/ Pual /, 'Pual', 'the passive of the Piel'],
  [/ Hifil /, 'Hifil', 'causes the action: “made to go out”, “brought”'],
  [/ Hofal /, 'Hofal', 'the passive of the Hifil: “was brought”'],
  [/ (?:Hitpael|Nithpael) /, 'Hitpael', 'done to oneself or to one another, or again and again'],
  [/QalPass/, 'Passive', 'the subject receives the action'],
  [/Consecutive imperfect/, 'Consecutive imperfect', 'carries the story on: “and then he…”'],
  [/Conjunctive perfect/, 'Perfect with “and”', 'often what will follow, or should follow: “and you shall…”'],
  [/Jussive/, 'Jussive', 'a wish or command about someone: “let him…”, “may it…”'],
  [/Cohortative/, 'Cohortative', 'the speaker’s own resolve: “let me…”, “let us…”'],
  [/- Perfect/, 'Perfect', 'a finished action or a settled state, usually past'],
  [/mperfect/, 'Imperfect', 'not finished: future, repeated, or possible'],
  [/Imperative/, 'Imperative', 'a command or a request'],
  [/Infinitive absolute/, 'Infinitive absolute', 'beside its own verb it adds force: “surely”'],
  [/Infinitive/, 'Infinitive', '“to do” the action, or “when” it is done'],
  [/Participle/i, 'Participle', 'a verb used to describe: “the one who keeps”, “is keeping”'],
  [/^(?:Noun|Adjective|Number|Verb).*construct/, 'Construct', 'tied to the next word: “… of”'],
  [/determinate/, 'Determinate', '“the” (Aramaic puts it at the end of the word)']
];
// Aramaic (Daniel 2-7, Ezra 4-7): the data tags its stems with the Hebrew names; the lessons write the Aramaic ones.
var ARAMAIC_TAG = { Peal: 'Qal', Peil: 'Nifal', Pael: 'Piel', Pual: 'Pual', Haphel: 'Hifil', Aphel: 'Hifil', Shaphel: 'Hifil', Hithpeel: 'Hitpael', Hithpaal: 'Hitpael', Hophal: 'Hofal' };
var ARAMAIC = [
  [/ Peal /, 'Peal', 'the simple form of the verb'],
  [/ Peil /, 'Peil', 'the old passive of the simple verb: “was revealed”, “was given”'],
  [/ Pael /, 'Pael', 'the middle letter doubled: often stronger, or simply this verb’s own form: “praised”, “blessed”'],
  [/ Pual /, 'Passive of the Pael', 'the subject receives the action'],
  [/ (?:Haphel|Aphel) /, 'Haphel', 'causes the action: “made known”, “set up”'],
  [/ Shaphel /, 'Shaphel', 'causes the action, with sh- in front: “rescued”, “finished”'],
  [/ Hithpeel /, 'Hithpeel', 'passive of the simple verb, or done to oneself: “will be thrown”, “was found”'],
  [/ Hithpaal /, 'Hithpaal', 'passive of the Pael, or done to oneself or one another'],
  [/ Hophal /, 'Hophal', 'the passive of the Haphel: “was brought”']
];
function _aramaicName(part, table) {
  var m = /^V-([A-Za-z]+)-/.exec(part), tag = m && ARAMAIC_TAG[m[1]];
  if (!tag) return table[part];
  var name = table[part.replace(m[1], tag)];
  return name && name.replace(' - ' + tag + ' - ', ' - ' + m[1] + ' - ');
}

var ENDINGS = [
  [/^first person common singular/, 'me, my'], [/^first person common plural/, 'us, our'],
  [/^second person .* singular/, 'you, your (one person)'], [/^second person .* plural/, 'you, your (more than one)'],
  [/^third person masculine singular/, 'him, his, it'], [/^third person feminine singular/, 'her, it'], [/^third person .* plural/, 'them, their']
];

function _tidy(name) {
  if (name === 'Conjunctive waw') return 'w- (“and”)';
  return name.replace('QalPassParticiple', 'passive participle').replace('QalPass', 'passive')
    .replace('Personal / Possessive Pronoun', 'Pronoun').replace('Personal / Relative Pronoun', 'Relative pronoun').replace('Personal / Reciprocal Pronoun', 'Reciprocal pronoun')
    .replace('Interrogative / Indefinite Pronoun', 'Question or indefinite pronoun').replace(/^Preposition-([a-z])(.*)/, 'Preposition $1-$2')
    .split(' - ').map(function (p, i) {
      p = p.trim();
      if (p === 'proper') return 'name';
      return i && !/^(Qal|Nifal|Piel|Pual|Hifil|Hofal|Hit|Nit|Peal|Peil|Pael|Haphel|Aphel|Shaphel|Hophal)/.test(p) ? p.charAt(0).toLowerCase() + p.slice(1).replace(/\b(Indicative|Subjunctive|Imperative|Optative|Infinitive|Participle|Active|Middle|Passive|Masculine|Feminine|Neuter|Singular|Plural|Person|Jussive|Cohortative|Nominative|Genitive|Dative|Accusative|Vocative)\b/g, function (w) { return w.toLowerCase(); }) : p;
    }).join(' · ');
}

/* names = the result of loadParsing(). lang: true or 'hebrew' for Hebrew, 'aramaic' for Aramaic with its own stem names,
   anything else for Greek. Returns { line, notes: [[name, meaning], …] } or null. */
export function explainParsing(code, names, lang) {
  var aramaic = lang === 'aramaic', isHebrew = lang === true || lang === 'hebrew' || aramaic;
  var table = names && names[isHebrew ? 'hebrew' : 'greek'];
  if (!code || !table) return null;
  var parts = code.split(' | '), lines = [], notes = [], seen = {};
  parts.forEach(function (part, i) {
    var name = aramaic ? _aramaicName(part, table) : table[part];
    if (!name) return;
    var ending = isHebrew && i > 0 && /person/.test(name) && !/^(Verb|Pronoun)/.test(name) &&
      ENDINGS.filter(function (e) { return e[0].test(name); })[0];
    if (ending) { lines.push('ending “' + ending[1] + '”'); return; }
    lines.push(_tidy(name));
    var tense = false, hasEnding = isHebrew && i < parts.length - 1 && /person/.test(table[parts[i + 1]] || '');
    (aramaic ? ARAMAIC.concat(HEBREW) : isHebrew ? HEBREW : GREEK).forEach(function (f) {
      if (!f[0].test(name) || seen[f[1]]) return;
      if (f[1] === 'Construct' && hasEnding) return;      // tied to its own ending, which is named
      // one tense per word: "Consecutive imperfect" must not also be explained as "Imperfect"
      var isTense = /erfect|Aorist|Present|Future|Jussive|Cohortative|Infinitive/.test(f[1]);
      if (isHebrew && isTense) { if (tense) return; tense = true; }
      if (/^(Middle|Passive|Active)/.test(f[1]) && !isHebrew) { if (seen.voice) return; seen.voice = 1; }
      seen[f[1]] = 1;
      notes.push([f[1], f[2]]);
    });
  });
  return lines.length ? { line: lines.join(' + '), notes: notes } : null;
}
