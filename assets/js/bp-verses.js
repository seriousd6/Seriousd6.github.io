// An article's Verses section (plan Step 14, piece 2): "What the Bible says about X", the topic's main verses written
// out, then each topic's full list of references. The data is the page data's "verses" (src/lib/topic-verses.mjs
// versesFor), so the static page and the article view draw the same section. The old topic pages, /answers/<slug>/,
// forward here (/biblepedia/<id>/#verses; src/lib/topic-fold.mjs).
//
// Each topic's list is shown whole (up to 400 references): the article's Nave's section shows at most 60 of each. A
// topic with a written answer (q: 1) links its Question as well.

function esc(s) {
  return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; });
}

// v: { key: [{ ref, text }], n, generated, lists: [{ slug, title, n, q, refs }] }; term: the article's name;
// readerUrl: the reader's address ('/read/').
export function versesHtml(v, term, readerUrl) {
  if (!v || !v.lists || !v.lists.length) return '';
  var read = function (r) { return readerUrl + '?ref=' + encodeURIComponent(r); };
  var ref = function (r) { return '<a class="ref" data-ref="' + esc(r) + '" href="' + esc(read(r)) + '">' + esc(r) + '</a>'; };
  var h = '<h2 class="bp-verses__h">What the Bible says about ' + esc(term) + '</h2>' +
    '<p class="bp-q-src">' + (v.key.length ? 'The main verses, Berean Standard Bible' : 'The verses') +
    (v.generated ? ', chosen by the words of the verses' : ", from Nave's Topical Bible") + ' · tap any verse for study tools</p>';
  (v.key || []).forEach(function (k) {
    h += '<div class="bp-q-verse"><blockquote>“' + esc(k.text) + '”</blockquote><cite>— ' + ref(k.ref) +
      ' <span class="bp-verses__bsb">BSB</span></cite></div>';
  });
  var shown = {};
  (v.key || []).forEach(function (k) { shown[k.ref] = 1; });
  v.lists.forEach(function (t) {
    // A list whose every verse is written out above (a name met once) adds nothing.
    if (v.lists.length === 1 && t.refs.length === t.n && t.refs.every(function (r) { return shown[r]; })) {
      if (t.q) h += '<p class="bp-verses__more"><a class="bp-verses__q" href="/biblepedia/q/' + esc(t.slug) + '/">The Question →</a></p>';
      return;
    }
    var name = v.lists.length > 1 ? esc(t.title) + ': ' : '';
    var q = t.q ? ' <a class="bp-verses__q" href="/biblepedia/q/' + esc(t.slug) + '/">The Question →</a>' : '';
    h += '<details class="bp-q-all"><summary>' + name + 'All ' + (t.refs.length < t.n ? t.refs.length + ' of ' + t.n : t.n) +
      (t.n === 1 ? ' reference' : ' references') + '</summary><div class="bp-q-reflist">' + t.refs.map(ref).join('') + '</div></details>' +
      (q ? '<p class="bp-verses__more">' + q + '</p>' : '');
  });
  return h;
}

// Shows the section when the address asks for it (an old topic address arrives with #verses): the article view draws
// it after the page has loaded, so the browser's own jump has missed it. Diagrams and cards above it load later and
// push it down, so it is shown again twice, unless the reader has started to scroll or tap.
export function wireVerses(section) {
  if (location.hash !== '#verses') return;
  var stop = false, quit = function () { stop = true; };
  ['wheel', 'touchstart', 'keydown', 'pointerdown'].forEach(function (e) { window.addEventListener(e, quit, { once: true, passive: true }); });
  var go = function () { if (!stop && document.contains(section)) section.scrollIntoView({ block: 'start' }); };
  requestAnimationFrame(go); setTimeout(go, 600); setTimeout(go, 1600);
}
