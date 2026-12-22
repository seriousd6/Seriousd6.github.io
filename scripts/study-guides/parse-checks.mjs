#!/usr/bin/env node
// parse-checks.mjs: make sure every check in tools/check-pages.mjs is valid JavaScript, in seconds (Step 6b lane).
//
// INTENT: each check's `ready` and `test` is JavaScript in a template string, run later inside the page. `node --check`
//   cannot see inside those strings, so a slip such as an unescaped apostrophe in a message ('God's') shows up only
//   as "the check itself failed: SyntaxError" at the end of a 25-minute push-when-green run (Exodus, 2026-12-21).
//   This builds the CHECKS list as check-pages does and compiles every `ready` and `test` string.
// USE: node scripts/study-guides/parse-checks.mjs [tools/check-pages.mjs]
//   Prints "N checks, 0 bad" and exits 0, or names each bad check and exits 1. Run it before every push.
//   In a message inside a test, write an apostrophe as \\' (see "the leader\\'s page"), or reword it.
import fs from 'node:fs';

const file = process.argv[2] || 'tools/check-pages.mjs';
const src = fs.readFileSync(file, 'utf8').split(/\r?\n/);
// From the first constant the checks use (MAP_READY) to just before Chrome is started ('const exe =').
const a0 = src.findIndex((l) => l.startsWith('const MAP_READY'));
const end = src.findIndex((l, i) => i > a0 && l.startsWith('const exe ='));
if (a0 < 0 || end < 0) { console.log(`cannot find the CHECKS block in ${file} (MAP_READY ... const exe =)`); process.exit(1); }
const body = 'const SITE = ""; const serveOnly = false;\n' + src.slice(a0, end).join('\n');
let CHECKS;
try { CHECKS = new Function(body + '\nreturn CHECKS;')(); } catch (e) { console.log('the CHECKS block itself does not run:', e.message); process.exit(1); }
let bad = 0;
for (const c of CHECKS) {
  for (const k of ['ready', 'test']) {
    if (typeof c[k] !== 'string') continue;
    try { new Function('return (' + c[k] + ')'); } catch (e) { bad++; console.log(`BAD ${k}: ${c.name}: ${e.message}`); }
  }
}
console.log(`${CHECKS.length} checks, ${bad} bad`);
process.exit(bad ? 1 : 0);
