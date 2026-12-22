// Make the browse page's thumbnails: a small light and dark picture of each diagram's drawing.
//   node scripts/diagrams/thumbs.mjs            every diagram that has no thumbnail yet, or whose data is newer than its thumbnail
//   node scripts/diagrams/thumbs.mjs --all      every diagram
//   node scripts/diagrams/thumbs.mjs ID ...     these diagrams
// Writes data/biblepedia/diagrams/thumbs/<id>.webp and <id>-dark.webp (320 x 200, about 5-15 KB each), so they go into the
// offline list with the rest of Biblepedia. Commit them with the diagram. Needs headless Edge (as render-check) and sharp.
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';
import sharp from 'sharp';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const DIR = path.join(ROOT, 'data/biblepedia/diagrams');
const THUMBS = path.join(DIR, 'thumbs');
const TMP = path.join(os.tmpdir(), 'kbs-diagram-thumbs');
fs.mkdirSync(THUMBS, { recursive: true });
fs.mkdirSync(TMP, { recursive: true });
const W = 320, H = 200;

const args = process.argv.slice(2);
const all = args.includes('--all');
let ids = args.filter(a => !a.startsWith('--'));
const every = fs.readdirSync(DIR).filter(f => f.endsWith('.json') && f !== 'index.json').map(f => f.slice(0, -5));
if (!ids.length) {
  ids = all ? every : every.filter(id => {
    const t = path.join(THUMBS, id + '.webp');
    return !fs.existsSync(t) || fs.statSync(path.join(DIR, id + '.json')).mtimeMs > fs.statSync(t).mtimeMs;
  });
}

// The renderer module, as render-check loads it: stand in its three imports, pull out _figureHtml.
const src = fs.readFileSync(path.join(ROOT, 'assets/js/biblepedia-diagrams.js'), 'utf8')
  .replace(/^import .*$/mg, '').replace(/^export (default )?/mg, '');
const figure = new Function('_resolve', 'escHtml', 'BIBLEPEDIA_URL', 'wireRefLinks', src + '\nreturn _figureHtml;')(
  x => x, s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'), '/biblepedia/', () => 0);
const href = f => 'file:///' + path.join(ROOT, 'assets/css', f).replace(/\\/g, '/');
// style.css holds the site's colour variables, light and dark; biblepedia.css the diagram rules.
const links = ['style.css', 'biblepedia.css'].map(f => `<link rel=stylesheet href="${href(f)}">`).join('');
const EDGE = ['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe'].find(fs.existsSync);
if (!EDGE) { console.error('No Edge found'); process.exit(1); }

// Only the drawing: hide the heading, caption, legend, key, "in words" list and footer.
const HIDE = '.bp-diagram__kicker,.bp-diagram__caption,.bp-diagram__legend,.bp-diagram__key,.bp-dg-words,.bp-diagram--barcode .bp-diagram__table-wrap,.bp-dg-tl-notes,' +
  '.bp-diagram__foot,.bp-diagram > summary,.bp-diagram > p,.bp-diagram > footer{display:none!important}' +
  '.bp-diagram{border:0!important;margin:0!important;padding:0!important;box-shadow:none!important}' +
  '.bp-diagram__scroll{overflow:visible!important}';

let made = 0;
for (const id of ids) {
  const d = JSON.parse(fs.readFileSync(path.join(DIR, id + '.json'), 'utf8'));
  const html = figure(d, true, '');
  for (const [theme, bg, suffix] of [['light', '#ffffff', ''], ['dark', '#1e221c', '-dark']]) {
    const page = path.join(TMP, `${id}${suffix}.html`), png = page.replace(/\.html$/, '.png');
    fs.writeFileSync(page, `<!doctype html><html data-theme="${theme}"><meta name=viewport content="width=device-width">` +
      `${links}<style>${HIDE}</style><body style="margin:0;padding:12px;background:${bg}">${html}</body></html>`);
    execFileSync(EDGE, ['--headless', '--disable-gpu', '--hide-scrollbars', '--window-size=1100,800', `--screenshot=${png}`,
      'file:///' + page.replace(/\\/g, '/')], { stdio: 'ignore' });
    // Trim the empty margin, then fit the drawing into 320 x 200: a tall diagram shows its top.
    // A drawing wider than the frame is shrunk to fit whole, on the card colour.
    const trimmed = await sharp(png).trim({ background: bg, threshold: 12 }).toBuffer();
    const { width, height } = await sharp(trimmed).metadata();
    const wide = width / height > W / H;
    await sharp(trimmed).resize(W, H, wide ? { fit: 'contain', background: bg } : { fit: 'cover', position: 'top' })
      .flatten({ background: bg }).webp({ quality: 72 }).toFile(path.join(THUMBS, `${id}${suffix}.webp`));
  }
  made++;
  console.log('thumb ' + id);
}
console.log(made + ' diagrams, ' + made * 2 + ' thumbnails in ' + path.relative(ROOT, THUMBS));
