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

// A Question page (/biblepedia/q/<slug>/) shows what a linked Biblepedia page is while the pointer rests on it.
var qMain = document.querySelector('main[data-question]');
if (qMain && document.getElementById('bp-peek-data')) {
  import('../question-peek.js').then(function (m) { m.wirePeeks(qMain); }).catch(function () { /* links still work */ });
}
