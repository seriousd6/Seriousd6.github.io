/* entries/generic.js — Default page entry (Phase 2 per-page JS split).
 *
 * For every page with no page-specific feature module: home cards, topics,
 * study guides, search, library documents, about, etc. Runs the shared boot
 * only — theme, PWA, Bible metadata, tooltip/modal/ref wiring, version
 * picker, sidebar Search button. See core-boot.js for the full sequence.
 */
import { boot } from '../core-boot.js';

boot();

// An answers page that carries diagrams (data/biblepedia/diagrams/index.json "answers") has a mount;
// the diagram code loads only then, as a lazy chunk.
var dgMount = document.querySelector('.bp-diagrams[data-answer]');
if (dgMount) {
  import('../biblepedia-diagrams.js').then(function (m) { return m.renderAnswerDiagrams(dgMount, dgMount.getAttribute('data-answer')); })
    .catch(function () { dgMount.remove(); });
}

// A book's infographic (/biblepedia/books/<book>/) draws its zoom and its poster, each into its own mount.
var dgOnes = document.querySelectorAll('.bp-diagrams[data-diagram]');
if (dgOnes.length) {
  import('../biblepedia-diagrams.js').then(function (m) {
    dgOnes.forEach(function (el) {
      m.renderDiagram(el, el.getAttribute('data-diagram')).then(function (ok) { if (!ok) el.remove(); });
    });
  }).catch(function () { dgOnes.forEach(function (el) { el.remove(); }); });
}

// The cross-reference explorer (/biblepedia/crossrefs/<book>/) draws into its mount; the written-out links below it
// stay for print and for a reader without the script.
var xrMount = document.querySelector('.xr[data-book]');
if (xrMount) {
  import('../crossref-explorer.js').then(function (m) { m.mountExplorer(xrMount); })
    .catch(function () { xrMount.innerHTML = '<p class="xr-status">The drawing could not load. The strongest links are written out below.</p>'; });
}

// A Question page (/biblepedia/q/<slug>/) shows what a linked Biblepedia page is while the pointer rests on it.
var qMain = document.querySelector('main[data-question]');
if (qMain && document.getElementById('bp-peek-data')) {
  import('../question-peek.js').then(function (m) { m.wirePeeks(qMain); }).catch(function () { /* links still work */ });
}

// The Biblepedia search bar on a Question page (src/components/BpSearchBar.astro): its dropdown code
// loads on the bar's first focus or keystroke. Until then Enter still submits to /biblepedia/?q=.
var bpBar = document.getElementById('bp-bar-q');
if (bpBar && !document.getElementById('bp-container')) {
  var bpBarLoad = function () {
    bpBar.removeEventListener('focus', bpBarLoad);
    bpBar.removeEventListener('input', bpBarLoad);
    import('../biblepedia.js').then(function (m) { m.wireBpBar(); }).catch(function () { /* the form still submits */ });
  };
  bpBar.addEventListener('focus', bpBarLoad);
  bpBar.addEventListener('input', bpBarLoad);
}
