#!/usr/bin/env node
// serve.mjs: a preview of the built site on http://127.0.0.1:PORT (Step 6b lane).
//
// INTENT: look at a guide's pages, maps and charts in a browser before pushing. Serves dist/ (run `npm run build`
//   first); a path not in dist falls back to the repo itself, so /assets and /data still answer.
// USE: node scripts/study-guides/serve.mjs [PORT]     (default 8765; leave it running in the background)
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';

const ROOT = process.cwd();
const PORT = +(process.argv[2] || 8765);
const TYPES = { html: 'text/html; charset=utf-8', js: 'text/javascript', mjs: 'text/javascript', css: 'text/css', json: 'application/json',
  svg: 'image/svg+xml', webp: 'image/webp', png: 'image/png', jpg: 'image/jpeg', woff2: 'font/woff2', txt: 'text/plain' };

http.createServer((req, res) => {
  let p;
  try { p = path.posix.normalize(decodeURIComponent(new URL(req.url, 'http://x').pathname)); } catch { res.writeHead(400).end(); return; }
  if (p.includes('..')) { res.writeHead(400).end(); return; }
  for (const base of [path.join(ROOT, 'dist'), ROOT]) {
    let f = path.join(base, p);
    if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html');
    if (fs.existsSync(f) && fs.statSync(f).isFile()) {
      res.writeHead(200, { 'content-type': TYPES[path.extname(f).slice(1)] || 'application/octet-stream', 'cache-control': 'no-store' });
      fs.createReadStream(f).pipe(res);
      return;
    }
  }
  res.writeHead(404).end('not found');
}).listen(PORT, '127.0.0.1', () => console.log(`preview on http://127.0.0.1:${PORT}/`));
