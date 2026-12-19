/* entries/settings.js — Settings entry (settings/) — Sync folder section. */
import { boot } from '../core-boot.js';
import { initFolderSyncSection } from '../folder-sync.js';

boot(function () {
  initFolderSyncSection();
});
