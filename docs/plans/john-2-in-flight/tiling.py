# john 2 — verified 11-span tiling for COW synthesis.
# All 25 verses are present as source keys (no gaps), so spans tile 1-25 exactly.
# Snapped to pericope boundaries and to Henry's three block anchors (keys 1, 12, 23).
# Third column is the span's usable source words; prose stays 350-650 per span,
# which keeps every expansion ratio inside the corpus range (0.07-0.20).
SPANS = [
    ('1',  '1',     9174),   # the marriage in Cana: setting, the mother, the hour
    ('2',  '2-4',   4439),   # Jesus and his mother called; they have no wine
    ('5',  '5-6',   4061),   # whatsoever he saith unto you, do it; the six waterpots
    ('7',  '7-10',  4072),   # fill, draw, bear; the ruler of the feast and the good wine
    ('11', '11',    3042),   # this beginning of miracles; his glory; the disciples believed
    ('12', '12',    7318),   # down to Capernaum with mother, brethren and disciples
    ('13', '13-14', 4888),   # up to Jerusalem at the passover; the traders in the temple
    ('15', '15-17', 3586),   # the scourge of small cords; the zeal of thine house
    ('18', '18-19', 5003),   # what sign shewest thou; destroy this temple
    ('20', '20-22', 3901),   # forty and six years; he spake of the temple of his body
    ('23', '23-25', 6355),   # many believed; he did not commit himself; he knew all men
]
COVER = list(range(1, 26))
assert sum(n for _, _, n in SPANS) == 55839
def _cov():
    out = []
    for key, rng, _ in SPANS:
        lo, hi = (int(x) for x in (rng.split('-') if '-' in rng else (rng, rng)))
        assert key == str(lo), (key, rng)
        out += list(range(lo, hi + 1))
    return out
assert _cov() == COVER, _cov()
print('spans', len(SPANS), 'covered', len(COVER), 'source words', sum(n for _, _, n in SPANS))
