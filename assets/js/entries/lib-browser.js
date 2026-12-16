/* entries/lib-browser.js — Library opening page (library/): subjects, search, and the full list. */
import { boot } from '../core-boot.js';
import { initLibBrowserPage } from '../lib-browser.js';
import { initLibraryHome } from '../library-home.js';

boot(function () {
  initLibraryHome();
  initLibBrowserPage();
});
