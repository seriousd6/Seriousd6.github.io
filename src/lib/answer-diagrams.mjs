// Which diagrams an answers page carries, read at build time from data/biblepedia/diagrams/index.json ("answers",
// written by scripts/build-biblepedia-diagrams.py). A page with none gets no mount, no diagram CSS and no diagram code.
import fs from 'node:fs';
let ix = null;
export function answerDiagrams(slug) {
  if (!ix) ix = JSON.parse(fs.readFileSync('./data/biblepedia/diagrams/index.json', 'utf8'));
  return (ix.answers || {})[slug] || [];
}
