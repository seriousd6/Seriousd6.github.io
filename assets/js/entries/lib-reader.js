/* entries/lib-reader.js — Library document reader entry (library/read/). */
import { boot } from '../core-boot.js';
import { initLibReaderPage } from '../lib-reader.js';
import { initLibNotes } from '../lib-notes.js';

boot(function () {
  document.addEventListener('kbs:work-open', initLibNotes, { once: true });
  initLibReaderPage();
});
