// @ts-check
import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import fs from 'node:fs';
import rootStatics from './tools/root-statics.mjs';
import { handedToBiblepedia } from './src/lib/answers-handover.mjs';
import { movedSlugs } from './src/lib/questions.mjs';
import { foldTarget } from './src/lib/topic-fold.mjs';

// One-verse name pages under /answers/ point to Biblepedia (answers-handover.mjs) and stay out of the sitemap, as do the
// old addresses of the written answers, which are Questions in Biblepedia now (src/lib/questions.mjs), and of the topics
// whose verses are in a Biblepedia article now (src/lib/topic-fold.mjs).
const _handed = new Set([...handedToBiblepedia(), ...movedSlugs]);

// The runtime data tree (data/, fonts, icons) stays at the repo root so the
// hourly data auto-sync keeps working untouched; rootStatics() serves those
// root paths during `astro dev`. Production assets are built by
// tools/build-assets.mjs after `astro build` (see `npm run build`), and
// scripts/ci/copy-statics.sh copies data/ + verbatim HTML into dist/.
export default defineConfig({
  site: 'https://kingdombiblestudy.com',
  // Phase 5: whitespace-compressed markup. (compressHTML:false existed only
  // for the Phase-1 acceptance of DOM-diffing dist/ against the legacy
  // hand-authored HTML, which is long retired.)
  compressHTML: true,
  build: {
    // Mirror the source tree exactly: src/pages/foo/index.astro -> /foo/index.html,
    // src/pages/topics/prayer/deep-dive.astro -> /topics/prayer/deep-dive.html.
    format: 'preserve',
  },
  integrations: [
    rootStatics(),
    // ~4.6k static pages (biblepedia articles, library docs) are worth
    // surfacing to crawlers; robots.txt at the repo root points here.
    sitemap({
      filter: (page) => { const m = /\/answers\/([^/]+)\/?$/.exec(page); return !(m && (_handed.has(m[1]) || foldTarget(m[1]))); },
      // GitHub Pages answers a folder address without its closing slash with a 301, so every
      // sitemap entry cost crawlers a redirect. A page built from src/pages/x.astro is x.html;
      // everything else is a folder (x/index.html) and gets its slash.
      serialize: (item) => {
        const u = new URL(item.url);
        if (!u.pathname.endsWith('/') && !/\.[a-z]+$/.test(u.pathname)) {
          const src = 'src/pages' + decodeURIComponent(u.pathname);
          u.pathname += ['.astro', '.md', '.html'].some((x) => fs.existsSync(src + x)) ? '.html' : '/';
          item.url = u.href;
        }
        return item;
      },
    }),
  ],
});
