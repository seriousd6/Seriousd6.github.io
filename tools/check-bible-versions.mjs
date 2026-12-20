// Stops a build that contains a Bible version not approved for the public site.
// Runs first in `npm run build`, so a deploy fails before anything is published.
//
// INTENT: some homes keep licensed versions on a private copy of this site. Those texts must
//   never be published from here. This is an allowlist, so an unknown version fails by default.
// CHANGE? Add an id only when its licence allows public redistribution, and record that licence
//   in data/SOURCES.md. Open the same folder in .gitignore.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = process.argv[2] || path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const TEXTS = {
  'data/bible': ['KJV', 'BSB', 'WEB', 'ASV', 'MSB', 'LSV', 'HEB-GRK',
    // Other languages (David approved 2026-12-20; licences in data/SOURCES.md)
    'RV1909', 'VBL', 'CCB', 'TLULB', 'VIE1934', 'AVD', 'LSG', 'KRV', 'SYNOD', 'BSA', 'BLIVRE', 'HINIRV', 'LUT1912', 'UCV', 'JFB', 'BUNGO', 'BENIRV'],
  'data/bible-apocrypha': ['DR', 'WEB-CE', 'KJV-APO', 'BRENTON'],
};
const LISTED = [...Object.values(TEXTS).flat(),
  'YLT', 'DBY', 'GNV', 'AKJV', 'WEBBE', 'MKT-L', 'MKT-M', 'MKT-T'];

const problems = [];
for (const [dir, allowed] of Object.entries(TEXTS)) {
  for (const entry of fs.readdirSync(path.join(ROOT, dir), { withFileTypes: true })) {
    if (!entry.isDirectory()) {
      if (entry.name !== 'books.json') problems.push(`${dir}/${entry.name}: unexpected file`);
      continue;
    }
    if (!allowed.includes(entry.name)) {
      problems.push(`${dir}/${entry.name}: version not approved for the public site`);
      continue;
    }
    for (const file of fs.readdirSync(path.join(ROOT, dir, entry.name))) {
      if (!file.endsWith('.json')) continue;
      const { version } = JSON.parse(fs.readFileSync(path.join(ROOT, dir, entry.name, file), 'utf8'));
      if (version && version !== entry.name) {
        problems.push(`${dir}/${entry.name}/${file}: holds the text of ${version}`);
      }
    }
  }
}
for (const v of JSON.parse(fs.readFileSync(path.join(ROOT, 'data/versions/versions.json'), 'utf8'))) {
  if (v.private || !LISTED.includes(v.id)) problems.push(`data/versions/versions.json: ${v.id} is not approved for the public site`);
}

if (problems.length) {
  console.error('Bible version check FAILED. Nothing was built.\n  ' + problems.join('\n  '));
  process.exit(1);
}
console.log('Bible version check passed: only approved versions are present.');
