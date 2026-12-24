/* entries/reader.js — Bible reader entry (read/).
 *
 * The heaviest page family: chapter rendering, compare, study desk, audio,
 * interlinear, parallels, and the full toggle set. Uses boot()'s `early`
 * option so reader init runs BEFORE autoTagRefs/wireInlineVerses — the same
 * order the app.js dispatch used.
 */
import { boot } from '../core-boot.js';
import {
  initReaderPage, initCompareToggle,
  initViewToggle, initStudyToolsToggle, initFontSizeControls,
  initSidebarToggle, initXrefNotesToggle, initCommModeToggle,
  initColumnsToggle, initReaderModeToggle, initNotesPanelToggle,
  initParaViewToggle
} from '../reader.js';
import { initReaderAudio } from '../reader-audio.js';
import { initInterlinearToggle, initBookInfoToggle } from '../interlinear.js';
import { initEchoToggle } from '../parallels.js';
import { initParallelsToggle } from '../synoptic.js';
import { _injectShortcutsBtn } from '../modal.js';
import { initReaderRail } from '../reader-rail.js';
import { initWordTap } from '../reader-wordtap.js';
import { initPlacePopup } from '../reader-place.js';
import { initBibleNotes } from '../bible-notes.js';

// The study desk (study-desk.js, the reader's largest module) is not needed to show the chapter. Loaded with the
// page it shared a slow line with the chapter and reader.js, so the text came later. Its button is drawn now, in
// its place in the bar; the module loads once the page has loaded, or at once when the button is pressed, and
// takes the button over (initStudyDesk adopts #reader-study-btn).
function initStudyDeskLater() {
  var bar = document.querySelector('.reader-browse-bar');
  if (!bar || !document.querySelector('.reader-layout') || document.getElementById('reader-study-btn')) return;
  var btn = document.createElement('button');
  btn.id = 'reader-study-btn';
  btn.className = 'reader-study-btn';
  btn.type = 'button';
  btn.textContent = 'Study this chapter';
  btn.title = 'Outline, key words and your own notes, beside the text';
  btn.setAttribute('aria-pressed', 'false');
  bar.insertBefore(btn, bar.querySelector('.reader-studytools-wrap') || bar.querySelector('.reader-browse-hint') || null);
  var loading = null;
  function load() {
    return loading || (loading = import('../study-desk.js').then(function (m) {
      btn.removeEventListener('click', early);
      m.initStudyDesk();
    }));
  }
  function early(e) { e.stopImmediatePropagation(); load().then(function () { btn.click(); }); }
  btn.addEventListener('click', early);
  var idle = function () { if (window.requestIdleCallback) window.requestIdleCallback(load, { timeout: 1500 }); else setTimeout(load, 300); };
  if (document.readyState === 'complete') idle(); else window.addEventListener('load', idle, { once: true });
}

boot(function () {
  initReaderPage();
  initCompareToggle();
  // Build the two popovers first so their member toggles route into them:
  // ⚙ View (layout) and 📖 Study Tools (study/reading features). The six study
  // toggles below look up #reader-studytools-popover, so it must exist first.
  initViewToggle();
  initStudyToolsToggle();
  initInterlinearToggle();
  initBookInfoToggle();
  initCommModeToggle();
  initNotesPanelToggle();
  initSidebarToggle();
  initFontSizeControls();
  initXrefNotesToggle();
  initEchoToggle();
  initParallelsToggle();
  initColumnsToggle();
  initReaderModeToggle();
  initParaViewToggle();
  initReaderAudio();
  initStudyDeskLater();
  _injectShortcutsBtn();
  initReaderRail();
  initWordTap();
  initPlacePopup();
  initBibleNotes();
}, { early: true });
