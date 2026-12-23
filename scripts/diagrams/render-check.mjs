// Render Biblepedia diagrams outside the site and check them; optionally screenshot them.
//   node scripts/diagrams/render-check.mjs                 every diagram: fail on "undefined" or "NaN" in the output
//   node scripts/diagrams/render-check.mjs ID [ID...]      only these
//   node scripts/diagrams/render-check.mjs --shots ID      also write PNGs (light, dark, phone 390 px) with headless Edge
//   ... --slug ARTICLE                                     draw as that article shows it (a book's own group, its band)
// Output goes to %TEMP%/kbs-diagrams/. Look at the PNGs before pushing.
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const DIR = path.join(ROOT, 'data/biblepedia/diagrams');
const OUT = path.join(os.tmpdir(), 'kbs-diagrams');
fs.mkdirSync(OUT, { recursive: true });

const args = process.argv.slice(2);
const shots = args.includes('--shots');
const si = args.indexOf('--slug'), slug = si >= 0 ? args.splice(si, 2)[1] : '';   // draw as on this article (e.g. a book's own group)
let ids = args.filter(a => !a.startsWith('--'));
if (!ids.length) ids = fs.readdirSync(DIR).filter(f => f.endsWith('.json') && f !== 'index.json').map(f => f.slice(0, -5));

// The module imports three helpers; stand them in, then pull out _figureHtml.
const src = fs.readFileSync(path.join(ROOT, 'assets/js/biblepedia-diagrams.js'), 'utf8')
  .replace(/^import .*$/mg, '').replace(/^export (default )?/mg, '');
const figure = new Function('_resolve', 'escHtml', 'BIBLEPEDIA_URL', 'wireRefLinks', src + '\nreturn _figureHtml;')(
  x => x, s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'), '/biblepedia/', () => 0);

const css = 'file:///' + path.join(ROOT, 'assets/css/biblepedia.css').replace(/\\/g, '/');
const EDGE = ['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe'].find(fs.existsSync);
let bad = 0;
for (const id of ids) {
  const d = JSON.parse(fs.readFileSync(path.join(DIR, id + '.json'), 'utf8'));
  const html = figure(d, true, slug);
  const ok = html && !/undefined|NaN/.test(html);
  if (!ok) bad++;
  console.log((ok ? 'ok   ' : 'BAD  ') + id + '  ' + html.length + ' chars');
  if (!shots) continue;
  for (const [name, theme, w] of [['light', 'light', 1300], ['dark', 'dark', 1300], ['phone', 'light', 390]]) {
    const page = path.join(OUT, `${id}${slug ? '-' + slug : ''}-${name}.html`);
    fs.writeFileSync(page, `<!doctype html><html data-theme="${theme}"><meta name=viewport content="width=device-width">` +
      `<link rel=stylesheet href="${css}"><body style="margin:8px;${theme === 'dark' ? 'background:#1b1b1b;color:#ddd' : ''}">${html}</body></html>`);
    if (!EDGE) { console.log('  no Edge found; HTML only'); continue; }
    // headless Edge will not make a window narrower than about 500 px, so the phone page is shot inside a 390 px frame
    let shoot = page;
    if (w < 500) {
      shoot = page.replace(/\.html$/, '-frame.html');
      fs.writeFileSync(shoot, `<!doctype html><body style="margin:0"><iframe src="${path.basename(page)}" style="width:${w}px;height:1400px;border:0"></iframe>`);
    }
    execFileSync(EDGE, ['--headless', '--disable-gpu', '--allow-file-access-from-files', `--window-size=${Math.max(w, 600)},1400`, `--screenshot=${page.replace(/\.html$/, '.png')}`, 'file:///' + shoot.replace(/\\/g, '/')], { stdio: 'ignore' });
    console.log('  ' + page.replace(/\.html$/, '.png'));
  }
}
process.exit(bad ? 1 : 0);
