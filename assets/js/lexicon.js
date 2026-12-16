// lexicon.js — the full Thayer (Greek) and Brown-Driver-Briggs (Hebrew) entries for a word.
// INTENT: lexSlot(code) leaves an empty place in a page's HTML; fillLexicon(root) loads the one small
//   file that holds the word and fills it. A word with no entry leaves the place empty, so a page
//   never claims a lexicon it does not have (these names once sat over Strong's text).
// CHANGE? The short markup (<a r>, <bdi>, <u>, <s>) is written by scripts/import-lexicons.py.
// VERIFY: /ol/word/?s=H2617 shows "Brown-Driver-Briggs (1906)"; ?s=G26 shows "Thayer (1889)".
import { _resolve, escHtml } from './core.js';
import { wireRefLinks } from './wire.js';

var ROOT = _resolve('../../data/lexicons');
var BOOKS = ('Genesis,Exodus,Leviticus,Numbers,Deuteronomy,Joshua,Judges,Ruth,1 Samuel,2 Samuel,1 Kings,2 Kings,' +
  '1 Chronicles,2 Chronicles,Ezra,Nehemiah,Esther,Job,Psalms,Proverbs,Ecclesiastes,Song of Solomon,Isaiah,Jeremiah,' +
  'Lamentations,Ezekiel,Daniel,Hosea,Joel,Amos,Obadiah,Jonah,Micah,Nahum,Habakkuk,Zephaniah,Haggai,Zechariah,Malachi,' +
  'Matthew,Mark,Luke,John,Acts,Romans,1 Corinthians,2 Corinthians,Galatians,Ephesians,Philippians,Colossians,' +
  '1 Thessalonians,2 Thessalonians,1 Timothy,2 Timothy,Titus,Philemon,Hebrews,James,1 Peter,2 Peter,1 John,2 John,' +
  '3 John,Jude,Revelation').split(',');
var _shards = Object.create(null);

// Shown above every Thayer entry. Quotes checked against the entries for G2316 and G4151.
var CAUTION = '<p class="lex__caution"><b>Use with care on doctrine.</b> Thayer revised a German lexicon by C. L. W. Grimm, and some ' +
  'entries carry more theology than word meaning. Under “God” (G2316) it calls Christ’s deity “still in dispute among ' +
  'theologians”; under “spirit” (G4151) it says the Holy Spirit is “rhetorically represented as a Person.” Compare ' +
  '<a class="ref" data-ref="John 1:1">John 1:1</a>, <a class="ref" data-ref="John 20:28">John 20:28</a> and ' +
  '<a class="ref" data-ref="Acts 5:3-4">Acts 5:3–4</a>.</p>';

var ABOUT = {
  bdb: 'Verse labels follow the Hebrew numbering; the links open the matching English verse. […] marks a word in ' +
    'Arabic, Syriac or another script that this text leaves out. Text: <a href="https://github.com/unfoldingWord/' +
    'Brown-Driver-Briggs-Enhanced" target="_blank" rel="noopener">unfoldingWord</a> (CC BY), layout adapted.',
  thayer: 'A machine reading of the printed pages, checked by program against a second scan but not proofread by hand. ' +
    'Where that reading was damaged or missing, an AI copied the entry from a picture of the printed page. ' +
    'The verse links were added by program: Psalms open at the English verse, and where a reference is unclear, or Hebrew ' +
    'and English numbering differ, it is left unlinked. ' +
    'Text: <a href="https://github.com/nigelmsipa/thayers-greek-lexicon-dataset" target="_blank" rel="noopener">' +
    'Thayer’s Greek Lexicon dataset</a> (CC0).'
};

export function lexSlot(code) {
  return /^[GH]\d+$/.test(code || '') ? '<div class="lex-slot" data-lex="' + code + '"></div>' : '';
}

function _load(code) {
  var name = code.charAt(0) === 'G' ? 'thayer' : 'bdb';
  var key = name + '/' + Math.floor(parseInt(code.slice(1), 10) / 100);
  if (!_shards[key]) {
    _shards[key] = fetch(ROOT + '/' + key + '.json')
      .then(function (r) {
        if (r.status === 404) return {};
        return r.ok ? r.json() : Promise.reject(r.status);
      })
      .catch(function () { delete _shards[key]; return {}; });
  }
  return _shards[key].then(function (d) { return { name: name, entries: d[code] || [] }; });
}

function _expand(h) {
  return h
    .replace(/<a r="(\d+)\.([\d:-]+)">/g, function (_, b, rest) {
      return '<a class="ref" data-ref="' + BOOKS[b - 1] + ' ' + rest + '">';
    })
    .replace(/<bdi>/g, '<bdi class="lex-he" lang="he" dir="rtl">')
    .replace(/<u>/g, '<b class="lex-stem">').replace(/<\/u>/g, '</b>')
    .replace(/<s><\/s>/g, '<span class="lex-gap">[…]</span>');
}

export function fillLexicon(root) {
  (root || document).querySelectorAll('.lex-slot[data-lex]:empty').forEach(function (slot) {
    _load(slot.dataset.lex).then(function (res) {
      if (!slot.isConnected || slot.firstChild || !res.entries.length) return;
      slot.innerHTML = '<details class="lex"><summary>' +
        (res.name === 'bdb' ? 'Brown-Driver-Briggs (1906)' : 'Thayer (1889)') + ' <span>full entry</span></summary>' +
        (res.name === 'thayer' ? CAUTION : '') +
        res.entries.map(function (e) {
          return '<div class="lex__entry">' +
            (res.name === 'thayer' && e.h.indexOf('<div>' + escHtml(e.l.split(',')[0])) !== 0 ? '<p class="lex__head" lang="grc">' + escHtml(e.l) + '</p>'
              : e.l === 'Aramaic' ? '<p class="lex__head">Aramaic</p>' : '') + _expand(e.h) + '</div>';
        }).join('') +
        '<p class="lex__about">' + ABOUT[res.name] + '</p></details>';
      wireRefLinks(slot);
    });
  });
}
