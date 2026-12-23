// The Berean Standard Bible text of a reference, read at build time (the topic and Question pages show their key
// verses written out). Books are read once each.
import fs from 'node:fs';
import path from 'node:path';

const bookCache = new Map();
const bookFile = (name) => name.toLowerCase().replace(/[^a-z0-9]/g, '');
function loadBook(name) {
  const id = bookFile(name);
  if (!bookCache.has(id)) {
    const p = path.join('./data/bible/BSB', `${id}.json`);
    bookCache.set(id, fs.existsSync(p) ? JSON.parse(fs.readFileSync(p, 'utf8')) : null);
  }
  return bookCache.get(id);
}
const REF_RE = /^((?:[1-3] )?[A-Za-z. ]+?) (\d+)(?::(\d+)(?:-(\d+))?)?$/;

// "John 1:1-3" → the verses' text, at most six of them; null for a whole chapter or a reference not found.
export function verseText(ref) {
  const m = REF_RE.exec(ref.trim());
  if (!m || !m[3]) return null;
  const book = loadBook(m[1]);
  const ch = book && book.chapters && book.chapters[m[2]];
  const out = [];
  for (let v = +m[3]; v <= +(m[4] || m[3]); v++) if (ch && ch[v]) out.push(String(ch[v]).replace(/<[^>]+>/g, ''));
  return out.length ? out.slice(0, 6).join(' ') + (out.length > 6 ? ' …' : '') : null;
}

// The first `max` references of `refs` that have text, each with it.
export function versePreview(refs, max) {
  const out = [];
  for (const ref of refs) {
    if (out.length >= max) break;
    const text = verseText(ref);
    if (text) out.push({ ref, text });
  }
  return out;
}
