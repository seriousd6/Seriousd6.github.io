# john 3 — verified 18-span tiling for COW synthesis.
# All 36 verses are present as source keys (no gaps), so spans tile 1-36 exactly.
# Snapped to the chapter's pericopes. Third column is the span's usable source
# words; fourth is the expansion a 650-word span would record against it.
SPANS = [
    ('1',  '1',     14349),  # there was a man of the Pharisees named Nicodemus
    ('2',  '2',      2966),  # Rabbi, we know that thou art a teacher come from God
    ('3',  '3-4',    5917),  # except a man be born again; can he enter the second time
    ('5',  '5-6',    5452),  # born of water and of the Spirit; flesh and spirit
    ('7',  '7-8',    3081),  # marvel not; the wind bloweth where it listeth
    ('9',  '9-10',   2839),  # how can these things be; art thou a master of Israel
    ('11', '11-13',  6501),  # we speak that we do know; no man hath ascended up
    ('14', '14-15',  4168),  # as Moses lifted up the serpent
    ('16', '16-18',  8072),  # God so loved the world; he that believeth is not condemned
    ('19', '19-21',  5133),  # light is come into the world; he that doeth truth
    ('22', '22',     8882),  # Jesus and his disciples into the land of Judaea
    ('23', '23-24',  1483),  # John also was baptizing in Aenon, near to Salim
    ('25', '25-26',  2168),  # a question about purifying; he baptizeth, and all come
    ('27', '27-28',  2997),  # a man can receive nothing except it be given him
    ('29', '29-30',  2872),  # the friend of the bridegroom; he must increase
    ('31', '31-32',  4711),  # he that cometh from above is above all
    ('33', '33-34',  2948),  # he that hath received his testimony hath set to his seal
    ('35', '35-36',  5483),  # the Father loveth the Son; he that believeth not the Son
]
COVER = list(range(1, 37))
assert sum(n for _, _, n in SPANS) == 90022
def _cov():
    out = []
    for key, rng, _ in SPANS:
        lo, hi = (int(x) for x in (rng.split('-') if '-' in rng else (rng, rng)))
        assert key == str(lo), (key, rng)
        out += list(range(lo, hi + 1))
    return out
assert _cov() == COVER, _cov()
print('spans', len(SPANS), 'covered', len(COVER), 'source words', sum(n for _, _, n in SPANS))
for key, rng, n in SPANS:
    print(f'  {rng:>7} {n:>6}  exp@650={650/n:.3f}')
