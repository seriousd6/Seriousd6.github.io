#!/usr/bin/env node
// crlf.mjs: give files the CRLF line endings this clone keeps in its working tree (Step 6b lane).
//
// INTENT: on this Windows clone the working tree is CRLF; a file written with LF shows every line as changed in
//   git diff. Run this on any file you wrote or rewrote whole before you commit.
// USE: node scripts/study-guides/crlf.mjs data/study-guides/isaiah.json src/components/study/GuideSession.astro
import fs from 'node:fs';

for (const f of process.argv.slice(2)) fs.writeFileSync(f, fs.readFileSync(f, 'utf8').replace(/\r?\n/g, '\r\n'));
