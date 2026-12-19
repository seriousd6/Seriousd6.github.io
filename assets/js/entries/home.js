/* entries/home.js — Home page (/) entry: the daily reading plan (#daily-plan-select).
 * A first visit never gets here: the page sends it to /start/.
 */
import { boot } from '../core-boot.js';
import { initDailyPage } from '../daily.js';

boot(function () {
  initDailyPage();
});
