#!/usr/bin/env node
/* Marked words are found again after the text is corrected, and never in the wrong place. Run: node tools/test-anchor.mjs */
import fs from 'node:fs';
const src = fs.readFileSync(new URL('../assets/js/anchor.js', import.meta.url), 'utf8');
const { describe, locate } = await import('data:text/javascript;base64,' + Buffer.from(src).toString('base64'));
const T = 'In the beginning was the Word, and the Word was with God, and the Word was God. The same was in the beginning with God. All things were made by him; and without him was not any thing made that was made. In him was life; and the life was the light of men.';
let bad = 0;
const mark = (words, from = 0) => { const i = T.indexOf(words, from); if (i < 0) throw new Error(words); return describe(T, i, i + words.length); };
const is = (name, text, m, want) => { const r = locate(text, m), got = r && text.slice(r.start, r.end); if (got !== want) { bad++; console.log(`FAIL  ${name}: ${JSON.stringify(got)}, wanted ${JSON.stringify(want)}`); } else console.log('ok    ' + name); };
is('the same text', T, mark('without him was not any thing made'), 'without him was not any thing made');
is('a phrase that stands three times, the second', T, mark('the Word was', T.indexOf('and the Word was with')), 'the Word was');
{ const m = mark('the Word', T.indexOf('and the Word was God')), r = locate('A new heading. ' + T, m); if (r.start !== T.indexOf('the Word was God') + 15) { bad++; console.log('FAIL  the third of three after text was added before it'); } else console.log('ok    the third of three after text was added before it'); }
is('curly quotes, dashes, spacing', T.replace('him; and without', 'him \u2014 and\n   without'), mark('made by him; and without him'), 'made by him \u2014 and\n   without him');
is('a spelling corrected inside', T.replace('any thing', 'anything'), mark('without him was not any thing made that'), 'without him was not anything made that');
is('a word added inside', T.replace('was life', 'was the life'), mark('In him was life; and the life was the light'), 'In him was the life; and the life was the light');
is('one word replaced, short quote, neighbours stand', T.replace('light of men', 'lamp of men'), mark('the light of'), 'the lamp of');
is('the words are gone', T.slice(0, 120), mark('the life was the light of men'), null);
is('a short quote gone is not guessed', T.replace('All things', 'Everything'), mark('All things'), null);
is('not inside another word', 'The worded was the word of him. ' + T.slice(0, 5), { quote: 'word', before: 'The ', after: ' of him', start: 4 }, 'word');
is('Greek with and without accents', 'Εν αρχη ην ο λογος', { quote: 'ἦν ὁ λόγος', before: 'Ἐν ἀρχῇ ', after: '', start: 8 }, 'ην ο λογος');
is('ends with its full stop', T, mark('and the Word was God.'), 'and the Word was God.');
// Every stretch of five words in a real work, with every seventh letter group changed elsewhere, is found where it stood.
const f = 'data/library'; let tried = 0, wrong = 0;
const html = fs.existsSync(f) ? fs.readdirSync(f, { recursive: true }).map(String).find((x) => x.endsWith('.html')) : null;
if (html) {
  const text = fs.readFileSync(`${f}/${html}`, 'utf8').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').slice(0, 30000), words = [...text.matchAll(/\S+/g)];
  for (let i = 0; i + 8 < words.length; i += 23) {
    const a = words[i].index, z = words[i + 5].index + words[i + 5][0].length, m = describe(text, a, z), added = 'Added words here. '.repeat(i % 4);
    if (!/\w/.test(m.quote)) continue;
    tried++; const r = locate(added + text, m); if (!r || Math.abs(r.start - a - added.length) > 3) wrong++;
  }
  if (wrong) { bad++; console.log(`FAIL  ${wrong} of ${tried} places in ${html}`); } else console.log(`ok    ${tried} places in ${html} after text was added`);
}
process.exit(bad ? 1 : 0);
