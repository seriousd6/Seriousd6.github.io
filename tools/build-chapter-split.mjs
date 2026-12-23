/**
 * tools/build-chapter-split.mjs — per-book data a chapter at a time, for pages that show one chapter.
 *
 * data/interlinear/<book>.json (John 178 KB compressed), its align/<book>.json, data/echoes/<book>.json
 * (John 208 KB) and data/crossrefs/<book>.json (John 66 KB) are keyed by chapter, yet were loaded whole by
 * pages that show one: Passage Study (452 KB of them for John 3), the verse page, the reader's interlinear
 * row, word taps, a verse's cross-references. This writes
 *   dist/assets/ch/<set>/<book>/<ch>.json — one chapter, the same shape as data[ch] in the whole file;
 *   dist/assets/ch/<set>/chapters.json    — { book: [chapters that have data] }, so nothing absent is asked for.
 * Read by core.js loadChapters(set, book, chapters), which falls back to the whole file. Pages that need a
 * whole book (the cross-reference explorer, parallels, the reader's cross-reference mode) still load it.
 *
 * Built, not kept in the repository. Run by build-assets.mjs; build-offline-pages.mjs adds the pieces to
 * the offline category that holds the whole files. `node tools/build-chapter-split.mjs` runs it alone.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT = path.join(ROOT, 'dist', 'assets', 'ch');
export const CHAPTER_SETS = { interlinear: 'data/interlinear', align: 'data/interlinear/align', echoes: 'data/echoes', crossrefs: 'data/crossrefs' };

export function buildChapterSplit() {
  fs.rmSync(OUT, { recursive: true, force: true });
  let files = 0;
  for (const [set, rel] of Object.entries(CHAPTER_SETS)) {
    const dir = path.join(ROOT, rel);
    const index = {};
    for (const f of fs.readdirSync(dir).filter((f) => f.endsWith('.json')).sort()) {
      let data;
      try { data = JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8')); } catch { continue; }
      if (!data || typeof data !== 'object' || Array.isArray(data)) continue;
      const book = f.slice(0, -5);
      const chs = Object.keys(data).filter((k) => /^\d+$/.test(k) && data[k] && typeof data[k] === 'object').map(Number).sort((a, b) => a - b);
      if (!chs.length) continue;
      fs.mkdirSync(path.join(OUT, set, book), { recursive: true });
      for (const ch of chs) { fs.writeFileSync(path.join(OUT, set, book, ch + '.json'), JSON.stringify(data[ch])); files++; }
      index[book] = chs;
    }
    fs.mkdirSync(path.join(OUT, set), { recursive: true });
    fs.writeFileSync(path.join(OUT, set, 'chapters.json'), JSON.stringify(index));
  }
  console.log(`[chapter-split] ${files} chapter files for ${Object.keys(CHAPTER_SETS).join(', ')}`);
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) buildChapterSplit();
