#!/usr/bin/env python3
"""Build the lines of our own map background: coast, lakes, rivers and sea names in data/maps/base/base.json.

The relief is now drawn as tiles by scripts/build-map-tiles.py, and place names by scripts/build-map-names.py;
the four relief pictures this script also draws ({globe,world,levant,jerusalem}.webp) are no longer drawn by the site's
maps, but tools/make-guide-maps.mjs still cuts the study guides' printed maps from them, so they stay.

Why: CARTO stopped serving its free tiles without a key on 2026-09-25 and every map on the site broke.
This background needs no key, no server but ours, works offline, and shows no modern roads or borders.

Sources, all public domain:
  Relief    ETOPO1 (NOAA), GMTED2010 and SRTM (USGS), read through the Terrain Tiles open data set on AWS.
            Each tile names its sources in a response header; the build stops if any other source appears.
  Coast, lakes, rivers   Natural Earth 1:10m, https://www.naturalearthdata.com

Reservoirs, canals and other modern waters are left out.

Usage: python scripts/build-map-base.py <cache folder holding the ne_10m_*.geojson files> [--write]
Needs numpy and Pillow.
"""
import json, math, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'data/maps/base'
TILES = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'
ALLOWED = ('etopo1/', 'gmted/', 'srtm/')
#        name        west   south  east   north  zoom  vertical exaggeration
SHEETS = [('globe',   -180.0, -58.0, 180.0, 75.0,  3, 14.0),  # under the others, for maps beyond the Bible lands
          ('world',     -12.0,  8.0, 75.0, 50.0,  6, 9.0),
          ('levant',     33.8, 29.3, 36.8, 34.2, 10, 2.6),
          ('jerusalem',  35.17, 31.73, 35.30, 31.82, 13, 1.5)]
SEA = (190, 211, 219)
# Lakes made, or wholly reshaped, by modern dams (Natural Earth does not class all of them as reservoirs).
MODERN = ('nasser', 'assad', 'atat', 'qadis', 'mosul', 'tharthar', 'razaz', 'habban', 'toshka', 'keban', 'karakaya',
          'hirfan', 'saddam', 'dukan', 'darband', 'reservoir', 'rybinsk', 'kuybyshev', 'tsimly', 'kakhov', 'krem',
          'volgograd', 'saratov', 'mingä', 'minga', 'nubia', 'roseires', 'sennar', 'jebel aulia')
LABELS = [  # text, lat, lon, first zoom, last zoom
    ['The Great Sea', 34.2, 27.5, 4, 7], ['Black Sea', 43.2, 34.5, 4, 7], ['Caspian Sea', 41.5, 50.6, 4, 7],
    ['Red Sea', 22.6, 37.0, 4, 7], ['Persian Gulf', 27.6, 51.2, 5, 7], ['Adriatic Sea', 42.6, 16.0, 5, 7],
    ['Aegean Sea', 38.6, 25.1, 6, 8], ['Salt Sea', 31.45, 35.48, 8, 12], ['Jordan', 32.2, 35.6, 9, 12],
    ['Nile', 26.9, 31.6, 6, 9], ['Euphrates', 34.6, 40.8, 5, 8], ['Tigris', 34.9, 43.7, 5, 8],
    ['The Great Sea', 32.2, 34.3, 8, 11]]


def px(lon, lat, z):
    n = 256 * 2 ** z
    s = math.sin(math.radians(lat))
    return (lon + 180) / 360 * n, (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * n


def tile(z, x, y, cache):
    f = cache / f'{z}-{x}-{y}.png'
    src = f.with_suffix('.txt')
    if not src.exists():
        for k in range(4):
            try:
                with urllib.request.urlopen(TILES.format(z=z, x=x, y=y), timeout=60) as r:
                    f.write_bytes(r.read()); src.write_text(r.headers.get('x-amz-meta-x-imagery-sources') or '')
                break
            except OSError:
                if k == 3: raise
                time.sleep(2)
    used = [s.strip() for s in src.read_text().split(',') if s.strip()]
    a = np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
    return used, a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768


def elevation(w, s, e, n, z, cache):
    x0, y0 = px(w, n, z); x1, y1 = px(e, s, z)
    x0, y0, x1, y1 = int(x0), int(y0), math.ceil(x1), math.ceil(y1)
    todo = [(x, y) for x in range(x0 // 256, (x1 - 1) // 256 + 1) for y in range(y0 // 256, (y1 - 1) // 256 + 1)]
    with ThreadPoolExecutor(8) as ex:
        got = list(ex.map(lambda t: tile(z, *t, cache), todo))
    ox, oy = x0 // 256 * 256, y0 // 256 * 256
    big = np.zeros(((y1 - 1) // 256 * 256 + 256 - oy, (x1 - 1) // 256 * 256 + 256 - ox), np.float32)
    used = set(); blank = 0
    for (x, y), (u, a) in zip(todo, got):
        used.update(s.split('/')[0] + '/' for s in u); blank += not u
        big[y * 256 - oy:y * 256 - oy + 256, x * 256 - ox:x * 256 - ox + 256] = a
    if blank or used - set(ALLOWED): sys.exit(f'sources not all public domain: {used}, {blank} tiles name none')
    print(f'  {len(todo)} tiles, sources {sorted(used)}')
    return big[y0 - oy:y1 - oy, x0 - ox:x1 - ox], x0, y0


def unpx(x, y, z):
    n = 256 * 2 ** z
    return x / n * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / n))))


def polys(g):
    return [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates'] if g['type'] == 'MultiPolygon' else []


def lines(g):
    return [g['coordinates']] if g['type'] == 'LineString' else g['coordinates'] if g['type'] == 'MultiLineString' else []


def land_mask(land, shape, x0, y0, z):
    h, w = shape; k = 2 if w * h < 5e6 else 1
    im = Image.new('L', (w * k, h * k), 0); d = ImageDraw.Draw(im)
    for rings in land:
        for i, ring in enumerate(rings):
            p = [((a - x0) * k, (b - y0) * k) for a, b in (px(c[0], max(-85, min(85, c[1])), z) for c in ring)]
            if max(a for a, _ in p) < 0 or min(a for a, _ in p) > w * k or len(p) < 3: continue
            d.polygon(p, fill=0 if i else 255)
    return np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255


def relief(el, z, lat, boost):
    m = 156543.03 * math.cos(math.radians(lat)) / 2 ** z
    gy, gx = np.gradient(el * boost, m)
    slope = np.arctan(np.hypot(gx, gy)); aspect = np.arctan2(-gx, gy)
    az, alt = math.radians(315), math.radians(45)
    shade = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
    stops = [(-430, (226, 219, 190)), (0, (225, 226, 198)), (250, (235, 230, 204)), (700, (238, 228, 200)),
             (1300, (228, 211, 180)), (2200, (212, 194, 168)), (3500, (238, 234, 228))]
    xs = [s[0] for s in stops]
    rgb = np.stack([np.interp(el, xs, [s[1][c] for s in stops]) for c in range(3)], -1)
    flat = math.sin(alt)
    return rgb * np.clip(1 + (shade[..., None] - flat) * 0.62, 0.45, 1.14)


def simplify(p, tol):
    """Douglas-Peucker, iterative."""
    if len(p) < 3: return p
    keep = [False] * len(p); keep[0] = keep[-1] = True; st = [(0, len(p) - 1)]
    while st:
        a, b = st.pop(); ax, ay = p[a]; bx, by = p[b]; dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy); best, bi = tol, None
        for i in range(a + 1, b):
            d = abs(dy * (p[i][0] - ax) - dx * (p[i][1] - ay)) / L if L else math.hypot(p[i][0] - ax, p[i][1] - ay)
            if d > best: best, bi = d, i
        if bi: keep[bi] = True; st += [(a, bi), (bi, b)]
    return [q for q, k in zip(p, keep) if k]


def near(c):  # finer detail in and around the land of Israel
    return 31 <= c[0] <= 38 and 27.5 <= c[1] <= 35


def clip(coords, box):
    """Pieces of a line inside the box."""
    out, cur = [], []
    for c in coords:
        if box[0] <= c[0] <= box[2] and box[1] <= c[1] <= box[3]: cur.append((c[0], c[1]))
        elif cur: out.append(cur); cur = []
    if cur: out.append(cur)
    return [p for p in out if len(p) > 1]


def pack(line, closed=False):
    """[lat, lon, dlat, dlon, ...] in ten-thousandths of a degree."""
    tol = 0.0015 if any(near(c) for c in line) else 0.012
    s = simplify(line, tol)
    if len(s) < (4 if closed else 2): return None
    out, a, b = [], 0, 0
    for lon, lat in s:
        y, x = round(lat * 1e4), round(lon * 1e4); out += [y - a, x - b]; a, b = y, x
    return out


def main():
    cache, write = Path(sys.argv[1]), '--write' in sys.argv
    tiles = cache / 'tiles'; tiles.mkdir(exist_ok=True)
    ne = lambda n: json.loads((cache / f'ne_10m_{n}.geojson').read_text(encoding='utf-8'))['features']
    land = [p for n in ('land', 'minor_islands') for f in ne(n) for p in polys(f['geometry'])]
    OUT.mkdir(exist_ok=True) if write else None
    sheets = []
    for name, w, s, e, n, z, boost in SHEETS:
        print(name)
        el, x0, y0 = elevation(w, s, e, n, z, tiles)
        rgb = relief(el, z, (s + n) / 2, boost)
        if name != 'jerusalem':
            mask = land_mask(land, el.shape, x0, y0, z)[..., None]
            deep = np.clip(-el / 4000, 0, 1)[..., None] * (-34, -24, -18)
            rgb = rgb * mask + (np.array(SEA) + deep) * (1 - mask)
        im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
        west, north = unpx(x0, y0, z); east, south = unpx(x0 + im.width, y0 + im.height, z)
        sheets.append({'file': f'{name}.webp', 'bounds': [[round(south, 5), round(west, 5)], [round(north, 5), round(east, 5)]],
                       'from': {'globe': 0, 'world': 0, 'levant': 7, 'jerusalem': 12}[name]})
        if write:   # no longer drawn by the site, but tools/make-guide-maps.mjs still cuts study-guide maps from them
            im.save(OUT / f'{name}.webp', quality=72, method=6)
            print(f'  {im.width}x{im.height}, {(OUT / (name + ".webp")).stat().st_size // 1024} KB')
    W = next(x for x in SHEETS if x[0] == 'world'); box = (W[1], W[2], W[3], W[4])
    coast = [q for p in land for ring in p for c in clip(ring, box) if (q := pack(c))]
    lakes = []
    for f in ne('lakes'):
        pr = f['properties']; nm = ' '.join(str(pr.get(k) or '') for k in ('name', 'name_alt', 'name_en')).lower()
        if pr.get('featurecla') == 'Reservoir' or any(m in nm for m in MODERN): continue
        for p in polys(f['geometry']):
            c = p[0]
            if not (box[0] <= c[0][0] <= box[2] and box[1] <= c[0][1] <= box[3]): continue
            span = max(q[0] for q in c) - min(q[0] for q in c) + max(q[1] for q in c) - min(q[1] for q in c)
            if (near(c[0]) or span > 0.35) and (q := pack([(a[0], a[1]) for a in c], True)): lakes.append(q)
    rivers = []
    for f in ne('rivers_lake_centerlines'):
        pr = f['properties']; rank = pr.get('scalerank') or 9
        if not f['geometry'] or 'Canal' in (pr.get('featurecla') or '') or 'canal' in str(pr.get('name') or '').lower(): continue
        for l in lines(f['geometry']):
            for c in clip(l, box):
                if (rank <= 7 or near(c[0])) and (q := pack(c)): rivers.append([rank, q])
    data = {'sheets': sheets, 'coast': coast, 'lakes': lakes, 'rivers': rivers, 'labels': LABELS,
            'credit': 'Relief: NOAA, USGS · Coast and rivers: Natural Earth'}
    txt = json.dumps(data, separators=(',', ':'), ensure_ascii=False)
    if write:
        old = OUT / 'base.json'   # keep what the other two scripts write: tiles (build-map-tiles.py) and names (build-map-names.py)
        keep = {k: v for k, v in json.loads(old.read_text(encoding='utf-8')).items() if k in ('tiers', 'tiles', 'places', 'credit')} if old.exists() else {}
        txt = json.dumps({**data, **keep}, separators=(',', ':'), ensure_ascii=False)
        old.write_text(txt, encoding='utf-8', newline='\n')
    print(f'base.json {len(txt) // 1024} KB: {len(coast)} coast lines, {len(lakes)} lakes, {len(rivers)} rivers')


if __name__ == '__main__':
    main()
