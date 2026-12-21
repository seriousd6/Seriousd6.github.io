/* entries/notebook.js — My Study entry (notes/). */
import { boot } from '../core-boot.js';
import { initNotebook } from '../notebook.js';
import { initMyStudyHome } from '../my-study-home.js';

boot(function () {
  initMyStudyHome();
  initNotebook();
});
