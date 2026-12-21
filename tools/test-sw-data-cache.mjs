/* test-sw-data-cache.mjs: runs sw.js against a stand-in Cache API and checks that a new data
 * version keeps readers' offline copies (sw.js "Old copies of a dataset").
 *   node tools/test-sw-data-cache.mjs        exit 0 = all checks passed
 */
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const SRC = fs.readFileSync(path.join(ROOT, 'sw.js'), 'utf8').replace(/\r\n/g, '\n');
const ORIGIN = 'https://site.test';

// ── Stand-ins ──────────────────────────────────────────────────────────────
class Resp {
  constructor(body, status = 200) { this.body = body; this.status = status; this.ok = status >= 200 && status < 300; }
  clone() { return new Resp(this.body, this.status); }
  static error() { return new Resp(null, 0); }
}
const store = new Map();                       // cache name -> Map(url -> Resp)
const keyOf = (r) => new URL(typeof r === 'string' ? r : r.url, ORIGIN).href;
const caches = {
  keys: async () => [...store.keys()],
  delete: async (n) => store.delete(n),
  open: async (n) => {
    if (!store.has(n)) store.set(n, new Map());
    const m = store.get(n);
    return {
      match: async (r) => { const v = m.get(keyOf(r)); return v ? v.clone() : undefined; },
      put: async (r, v) => { m.set(keyOf(r), v); },
      delete: async (r) => m.delete(keyOf(r)),
      keys: async () => [...m.keys()],
    };
  },
};
const net = { online: true, body: {} };       // url path -> body served when online
const fetchStub = async (r) => {
  if (!net.online) throw new TypeError('offline');
  const p = new URL(keyOf(r)).pathname;
  return p in net.body ? new Resp(net.body[p]) : new Resp('missing', 404);
};

function loadWorker(versions) {
  const src = SRC.replace(/var DATA_VERSIONS = \{[\s\S]*?\n\};\n/,
    'var DATA_VERSIONS = ' + JSON.stringify(versions) + ';\n');
  if (src === SRC) throw new Error('DATA_VERSIONS block not found in sw.js');
  const handlers = {};
  const self = {
    location: { origin: ORIGIN },
    addEventListener: (t, f) => { handlers[t] = f; },
    skipWaiting: async () => {}, clients: { claim: async () => {}, matchAll: async () => [] },
  };
  vm.runInNewContext(src, { self, caches, fetch: fetchStub, Response: Resp, URL, setTimeout, Promise, console });
  return {
    activate: async () => { let p; handlers.activate({ waitUntil: (x) => { p = x; } }); await p; },
    get: async (urlPath) => {
      let p;
      handlers.fetch({ request: { method: 'GET', mode: 'cors', url: ORIGIN + urlPath }, respondWith: (x) => { p = x; } });
      const r = await p;
      await new Promise((res) => setTimeout(res, 5));   // let background puts/retires settle
      return r;
    },
    message: async (data) => { handlers.message({ data, source: { postMessage() {} } }); await new Promise((res) => setTimeout(res, 50)); },
  };
}

let failed = 0;
function check(name, cond) { console.log((cond ? 'ok   ' : 'FAIL ') + name); if (!cond) failed++; }
const has = (bucket, p) => !!(store.get(bucket) && store.get(bucket).has(ORIGIN + p));

// ── Scenario ───────────────────────────────────────────────────────────────
const GEN = '/data/bible/KJV/Gen.json', EXO = '/data/bible/KJV/Exo.json', RL = '/data/red-letter.json';
store.set('bsw-app-old', new Map()); store.set('foreign-cache', new Map());

let w = loadWorker({ bible: 'v3', 'red-letter': 'v2' });
await w.activate();
net.body = { [GEN]: 'Gen 1', [EXO]: 'Exo 1', [RL]: 'RL 1' };
await w.get(GEN); await w.get(EXO); await w.get(RL);
check('first version stores files in bsw-data-bible-v3', has('bsw-data-bible-v3', GEN) && has('bsw-data-bible-v3', EXO));
check('root file stem bucket bsw-data-red-letter-v2', has('bsw-data-red-letter-v2', RL));
check('old app cache deleted, foreign cache kept', !store.has('bsw-app-old') && store.has('foreign-cache'));

// New build: bible changed (stamped hash version), red-letter unchanged.
w = loadWorker({ bible: 'v1a2b3c4d5e', 'red-letter': 'v2' });
await w.activate();
check('old bible bucket kept on activate (not empty)', store.has('bsw-data-bible-v3'));
check('unchanged dataset untouched', has('bsw-data-red-letter-v2', RL));

net.online = false;
check('offline: Gen served from the old copy', (await w.get(GEN)).body === 'Gen 1');
check('offline: unknown file is a network error', (await w.get('/data/bible/KJV/Lev.json')).status === 0);

net.online = true; net.body[GEN] = 'Gen 2';
check('online: Gen fetched fresh', (await w.get(GEN)).body === 'Gen 2');
check('fresh Gen stored in the new bucket', has('bsw-data-bible-v1a2b3c4d5e', GEN));
check('old copy of Gen removed', !has('bsw-data-bible-v3', GEN));
check('old copy of Exo still there', has('bsw-data-bible-v3', EXO));

net.online = false;
check('offline: Gen from the new bucket', (await w.get(GEN)).body === 'Gen 2');
check('offline: Exo still from the old copy', (await w.get(EXO)).body === 'Exo 1');

net.online = true;
await w.message({ type: 'OFFLINE_DOWNLOAD', group: 'g', urls: [ORIGIN + EXO] });
check('offline download stores Exo fresh and empties the old copy', has('bsw-data-bible-v1a2b3c4d5e', EXO) && !has('bsw-data-bible-v3', EXO));
await w.activate();
check('empty old bucket deleted on next activate', !store.has('bsw-data-bible-v3'));

// Purge reaches old copies too.
store.set('bsw-data-bible-v0old', new Map([[ORIGIN + '/data/bible/KJV/Num.json', new Resp('Num 0')]]));
await w.message({ type: 'OFFLINE_PURGE', group: 'g', urls: [ORIGIN + '/data/bible/KJV/Num.json', ORIGIN + GEN] });
check('purge removes from current and old buckets', !has('bsw-data-bible-v0old', '/data/bible/KJV/Num.json') && !has('bsw-data-bible-v1a2b3c4d5e', GEN));

console.log(failed ? `\n${failed} check(s) FAILED` : '\nall checks passed');
process.exit(failed ? 1 : 0);
