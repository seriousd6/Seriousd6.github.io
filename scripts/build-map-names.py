#!/usr/bin/env python3
"""Put place names on our map background: the "places" list in data/maps/base/base.json.

Why: the background named only seas and rivers, so Rome, Babylon or even Jerusalem were unnamed unless a map
pinned them. Every name here comes from our own place data:
  data/maps/places.json        the 95 places the site's maps are built round (always shown first)
  data/maps/place-coords.json  the 900 located Biblepedia places; only those marked "identified" are used, so a
                               disputed site is never shown as if it were known
A place shows from the zoom its rank allows: the great cities of the Bible world from the widest view, the
others as one zooms in, ranked by how often the BSB names them. assets/js/base-map.js then drops any name that
would overlap a more important one, so the map never crowds.

Each entry: [name, lat, lon, first zoom, last zoom, kind, rank], kind one of city, region, mount, site.
Usage: python scripts/build-map-names.py [--write]
"""
import json, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / 'data/maps/base/base.json'
# Cities of the wider Bible world named from the widest views (zoom 4-5).
GREAT = {'jerusalem': 4, 'babylon': 4, 'rome': 4, 'nineveh': 5, 'ur': 5, 'susa': 5, 'athens': 5, 'ephesus': 5,
         'antioch-syria': 5, 'damascus': 5, 'memphis': 5, 'corinth': 5, 'haran': 5, 'persepolis': 5}
# Lands named large and spaced: [first zoom, last zoom].
LANDS = {'egypt': (4, 8), 'assyria': (5, 8), 'babylonia': (5, 8), 'persia': (4, 7), 'mesopotamia': (4, 6), 'macedonia': (5, 8),
         'achaia': (5, 8), 'canaan': (6, 8), 'cyprus': (6, 9), 'crete': (6, 9), 'galilee': (8, 11), 'judea': (8, 11),
         'perea': (9, 11), 'decapolis': (9, 11), 'phoenicia': (8, 10), 'philistia': (8, 10), 'edom': (7, 10),
         'moab': (7, 10), 'ammon': (7, 10)}
JERUSALEM = (35.17, 31.73, 35.30, 31.82)   # inside the city, gates, pools and hills are named from zoom 13


def mentions():
    """How often each word or phrase appears in the BSB, counted once per verse."""
    text = []
    for f in sorted((ROOT / 'data/bible/BSB').glob('*.json')):
        d = json.loads(f.read_text(encoding='utf-8'))
        for ch in d['chapters'].values():
            text += ch.values()
    return '\n'.join(text)


def main():
    places = json.loads((ROOT / 'data/maps/places.json').read_text(encoding='utf-8'))
    coords = json.loads((ROOT / 'data/maps/place-coords.json').read_text(encoding='utf-8'))['places']
    bible = mentions()
    count = lambda name: len(re.findall(r'\b' + re.escape(name) + r'\b', bible))
    out, seen = [], set()

    def add(key, name, lat, lon, z0, z1, kind, rank):
        near = [e for e in out if e[0] == name and abs(e[1] - lat) + abs(e[2] - lon) < 0.3]
        if key in seen or near: return                  # one name once, even under two ids
        seen.add(key); out.append([name, round(lat, 4), round(lon, 4), z0, z1, kind, rank])

    for p in places:                                    # the maps' own places come first
        k, n = p['id'], count(p['name'])
        if k == 'valley-of-elah': add(k, p['name'], p['lat'], p['lon'], 9, 13, 'region', 1000 + n); continue
        if k in LANDS: add(k, p['name'], p['lat'], p['lon'], *LANDS[k], 'region', 1000 + n)
        elif k in GREAT: add(k, p['name'], p['lat'], p['lon'], GREAT[k], 15, 'city', 2000 + n)
        else:
            kind = 'mount' if k in ('sinai', 'nebo', 'moriah') else 'region' if k in ('sea-of-galilee',) else 'city'
            if k == 'sea-of-galilee': continue          # the lake is drawn and named by its outline
            add(k, p['name'], p['lat'], p['lon'], 7 if n >= 20 else 8, 15, kind, 1000 + n)
    for k, c in sorted(coords.items()):
        if c.get('conf') != 'identified': continue
        t = set(c.get('types') or [])
        inside = JERUSALEM[0] <= c['lon'] <= JERUSALEM[2] and JERUSALEM[1] <= c['lat'] <= JERUSALEM[3]
        n = count(c['name'])
        if 'settlement' in t and not inside:
            add(k, c['name'], c['lat'], c['lon'], 8 if n >= 50 else 9 if n >= 15 else 10 if n >= 4 else 11, 15, 'city', n)
        elif t & {'mountain', 'hill', 'mountain range'} and not inside:
            add(k, c['name'], c['lat'], c['lon'], 9 if n >= 15 else 10, 15, 'mount', n)
        elif inside and t & {'gate', 'spring', 'special', 'hill', 'mountain', 'settlement', 'valley'}:
            add(k, c['name'], c['lat'], c['lon'], 13, 15, 'site', n)
        elif 'island' in t:
            add(k, c['name'], c['lat'], c['lon'], 8, 13, 'region', n)
    out.sort(key=lambda e: (e[3], -e[6]))
    kinds = Counter(e[5] for e in out)
    print(f'{len(out)} names: {dict(kinds)}; from zoom 4-5: {sum(e[3] <= 5 for e in out)}, 6-8: {sum(6 <= e[3] <= 8 for e in out)}, '
          f'9-11: {sum(9 <= e[3] <= 11 for e in out)}, 13: {sum(e[3] == 13 for e in out)}')
    if '--write' in sys.argv:
        d = json.loads(BASE.read_text(encoding='utf-8'))
        d['places'] = out
        d['credit'] = 'Relief: NOAA, USGS · Coast and rivers: Natural Earth · Places: OpenBible.info (CC BY 4.0)'
        BASE.write_text(json.dumps(d, separators=(',', ':'), ensure_ascii=False), encoding='utf-8', newline='\n')
        print('base.json: places written')


if __name__ == '__main__':
    main()
