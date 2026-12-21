#!/usr/bin/env python3
"""Build our own map tiles: data/maps/tiles/{z}/{x}/{y}.webp, and the tier list in data/maps/base/base.json.

Why: the background used to be four fixed pictures (scripts/build-map-base.py), sharp only to zoom 6 outside the
land of Israel and stretched 8 times by zoom 9. Tiles are drawn for each zoom, so the map stays sharp as it zooms.
Detail goes where the Bible's story happens; elsewhere the last level is stretched, as before.

Same sources as build-map-base.py, all public domain: relief from ETOPO1 (NOAA), GMTED2010 and SRTM (USGS) through
the Terrain Tiles open data set (the build stops if a tile names any other source); land from Natural Earth 1:10m.
Coast, lakes, rivers and names stay as lines and text drawn by assets/js/base-map.js, so they are sharp at any zoom.

Usage: python scripts/build-map-tiles.py <cache folder holding ne_10m_land/minor_islands.geojson> [--write] [--only NAME] [--sample N]
  --sample N   build only N blocks per zoom and report sizes, without writing the tiles into the site
Needs numpy and Pillow. Rebuild after changing TIERS, then run scripts/build-offline-manifest.py.
"""
import importlib.util, json, math, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('mapbase', ROOT / 'scripts/build-map-base.py')
mb = importlib.util.module_from_spec(spec); spec.loader.exec_module(mb)

OUT = ROOT / 'data/maps/tiles'
#        name         west    south   east    north  zooms
TIERS = [('globe',    -180.0, -85.0, 180.0,  85.0,   0, 3),
         ('world',     -12.0,   8.0,  75.0,  56.0,   4, 6),   # Spain to India: every map's widest view
         ('lands',       8.0,  20.0,  60.0,  46.0,   7, 9),   # Rome to Persia, the Black Sea to Upper Egypt
         ('core',       22.0,  24.0,  48.0,  40.0,  10, 10),  # Greece to Susa, Egypt to Asia Minor
         ('levant',     33.8,  29.3,  36.8,  34.2,  11, 12),  # the land of Israel and its neighbours
         ('jerusalem',  35.17, 31.73, 35.30, 31.82, 13, 15)]
# Vertical exaggeration by zoom: wide views need more to show the mountains at all.
BOOST = {0: 14, 1: 14, 2: 14, 3: 14, 4: 12, 5: 10.5, 6: 9, 7: 6.5, 8: 4.8, 9: 3.6, 10: 2.6, 11: 2.2, 12: 1.9, 13: 1.5, 14: 1.4, 15: 1.3}
BLOCK = 8   # tiles per side drawn together, so hill shading runs on across tile edges


def trange(w, s, e, n, z):
    m = 2 ** z
    x0, y0 = (int(v // 256) for v in mb.px(w, n, z)); x1, y1 = (int(v // 256) for v in mb.px(e, s, z))
    return max(0, x0), max(0, y0), min(m - 1, x1), min(m - 1, y1)


FALLBACK = [0]


def elevation_pd(w, s, e, n, z, cache):
    """Elevation on the zoom-z pixel grid from public-domain sources only. Where Terrain Tiles mixes in another source
    (EU-DEM over Europe and Turkey from zoom 9, which asks for attribution), the whole area is read one zoom lower and
    enlarged, so the relief stays continuous across tile edges."""
    x0, y0 = mb.px(w, n, z); x1, y1 = mb.px(e, s, z)
    x0, y0, x1, y1 = int(x0), int(y0), math.ceil(x1), math.ceil(y1)
    todo = [(x, y) for x in range(x0 // 256, (x1 - 1) // 256 + 1) for y in range(y0 // 256, (y1 - 1) // 256 + 1)]
    with ThreadPoolExecutor(8) as ex:
        got = list(ex.map(lambda t: mb.tile(z, *t, cache), todo))
    used = {u.split('/')[0] + '/' for g in got for u in g[0]}
    if any(not g[0] for g in got): sys.exit(f'z{z}: a relief tile names no source')
    if used - set(mb.ALLOWED):
        FALLBACK[0] += len(todo)
        lo, _, _ = elevation_pd(w, s, e, n, z - 1, cache)
        return np.asarray(Image.fromarray(lo).resize((x1 - x0, y1 - y0), Image.BICUBIC)), x0, y0
    ox, oy = x0 // 256 * 256, y0 // 256 * 256
    big = np.zeros(((y1 - 1) // 256 * 256 + 256 - oy, (x1 - 1) // 256 * 256 + 256 - ox), np.float32)
    for (x, y), (_, a) in zip(todo, got):
        big[y * 256 - oy:y * 256 - oy + 256, x * 256 - ox:x * 256 - ox + 256] = a
    return big[y0 - oy:y1 - oy, x0 - ox:x1 - ox], x0, y0


def block(z, bx0, by0, bx1, by1, land, cache):
    """Tiles bx0..bx1 x by0..by1 at zoom z, drawn with a one-tile margin for the shading, as {(x, y): Image}."""
    m = 2 ** z
    mx0, my0, mx1, my1 = max(0, bx0 - 1), max(0, by0 - 1), min(m - 1, bx1 + 1), min(m - 1, by1 + 1)
    w0, n0 = mb.unpx(mx0 * 256, my0 * 256, z); e0, s0 = mb.unpx((mx1 + 1) * 256 - 0.5, (my1 + 1) * 256 - 0.5, z)
    el, x0, y0 = elevation_pd(w0, s0, e0, n0, z, cache)
    lat = mb.unpx(0, (by0 + by1 + 1) * 128, z)[1]
    rgb = mb.relief(el, z, lat, BOOST[z])
    mask = mb.land_mask(land, el.shape, x0, y0, z)[..., None]
    deep = np.clip(-el / 4000, 0, 1)[..., None] * (-34, -24, -18)
    rgb = rgb * mask + (np.array(mb.SEA) + deep) * (1 - mask)
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    out = {}
    for x in range(bx0, bx1 + 1):
        for y in range(by0, by1 + 1):
            l, t = x * 256 - x0, y * 256 - y0
            out[(x, y)] = im.crop((l, t, l + 256, t + 256))
    return out


def main():
    cache = Path(sys.argv[1]); write = '--write' in sys.argv
    only = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None
    sample = int(sys.argv[sys.argv.index('--sample') + 1]) if '--sample' in sys.argv else 0
    tiles = cache / 'tiles'; tiles.mkdir(exist_ok=True)
    ne = lambda n: json.loads((cache / f'ne_10m_{n}.geojson').read_text(encoding='utf-8'))['features']
    land = [p for n in ('land', 'minor_islands') for f in ne(n) for p in mb.polys(f['geometry'])]
    total_n = total_b = 0
    for name, w, s, e, n, z0, z1 in TIERS:
        if only and name != only: continue
        for z in range(z0, z1 + 1):
            x0, y0, x1, y1 = trange(w, s, e, n, z)
            blocks = [(bx, by) for bx in range(x0, x1 + 1, BLOCK) for by in range(y0, y1 + 1, BLOCK)]
            if sample: blocks = blocks[len(blocks) // 2: len(blocks) // 2 + sample]
            cnt = size = 0
            for bx, by in blocks:
                got = block(z, bx, by, min(bx + BLOCK - 1, x1), min(by + BLOCK - 1, y1), land, tiles)
                for (x, y), im in got.items():
                    f = (OUT if write and not sample else cache / 'sample') / str(z) / str(x) / f'{y}.webp'
                    f.parent.mkdir(parents=True, exist_ok=True)
                    im.save(f, quality=70, method=6)
                    cnt += 1; size += f.stat().st_size
            total_n += cnt; total_b += size
            print(f'{name} z{z}: {cnt} tiles, {size // 1024} KB, {size // max(cnt, 1) // 1024} KB each', flush=True)
    print(f'all: {total_n} tiles, {total_b / 1e6:.1f} MB; {FALLBACK[0]} relief tiles read one zoom lower (public domain only)')
    if write and not sample and not only:
        bj = ROOT / 'data/maps/base/base.json'
        d = json.loads(bj.read_text(encoding='utf-8'))
        d['tiers'] = [{'name': t[0], 'bounds': [[t[2], t[1]], [t[4], t[3]]], 'zooms': [t[5], t[6]]} for t in TIERS]
        d['tiles'] = '../tiles/{z}/{x}/{y}.webp'
        bj.write_text(json.dumps(d, separators=(',', ':'), ensure_ascii=False), encoding='utf-8', newline='\n')
        print('base.json: tiers written')


if __name__ == '__main__':
    main()
