"""reference configurations (FLOAT data; they only define box centres, never a bound)"""
import json
import math
import hashlib

ROOT = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
E1_JSON = ROOT + '/phase1/shared/e1_exact.json'
BASINS = ROOT + '/work/probe-structure/basins_all.json'


def e1():
    d = json.load(open(E1_JSON))
    sq = []
    for s in d['squares']:
        x, y, c, si = s['float']
        sq.append((x, y, math.atan2(si, c)))
    return sq, 4.675530093604551


_B = None


def basins():
    global _B
    if _B is None:
        _B = sorted(json.load(open(BASINS)), key=lambda b: b['L'])
    return _B


def basin_by_L(Ltarget, k=0):
    """k-th basin with |L - Ltarget| < 5e-7"""
    hits = [b for b in basins() if abs(b['L'] - Ltarget) < 5e-7]
    b = hits[k]
    return [tuple(v) for v in b['sq']], b['L']


NAMED = {
    'E1': None,
    'Burns': (4.677648294965133, 0),
    'Burns_b': (4.677648294965133, 1),
    'L3': (4.67857482711989, 0),
    'M2': (4.678926432077857, 0),
    'Cantrell': (4.680125311319996, 0),
    'S007': (4.681689518561812, 0),
    'L4682': (4.681979920379178, 0),
    'L4683': (4.682975126888227, 0),
}


ALIAS = {'Cross': 104, 'F45': 28, 'L4701': 89, 'L4700': 85, 'L4683b': 12, 'L4688': 24}


def get(name):
    """name-d : the configuration with its unstressed squares (data/stressed.json) DROPPED
    name-ds: (b2-crossover extension) dropped AND centres scaled by U/L about the origin (reference only, FLOAT)"""
    if name.startswith('AT_'):
        # b2-crossover extension: a basin representative from b2-crossover/data/basins.json (own side L), centres
        # scaled by U/L about the origin (reference only, FLOAT)
        b = {x['name']: x for x in json.load(open(ROOT + '/phase2/B/b2-crossover/data/basins.json'))}[name[3:]]
        s = 4.675530093604551 / b['L']
        return [(x * s, y * s, a) for (x, y, a) in b['P']], b['L']
    if name.endswith('-ds'):
        sq, L = get(name[:-3] + '-d')
        s = 4.675530093604551 / L
        return [(x * s, y * s, a) for (x, y, a) in sq], L
    if name.endswith('-d'):
        base = name[:-2]
        sq, L = get(base)
        st = json.load(open(ROOT + '/phase2/B/b2-crossover/g10work/data/stressed.json'))[base]
        keep = st['stressed']
        return [sq[i] for i in keep], L
    if name == 'E1':
        return e1()
    if name.startswith('B') and name.endswith('s') and name[1:-1].isdigit():
        # attempt 3: basin with centres SCALED by U/L about the origin (the reference then lives in [0,U]^2 and
        # overlaps by O(L-U)); angles unchanged.  Only defines a box centre (FLOAT), never a bound.
        sq, L = get(name[:-1])
        U = 4.675530093604551
        s = U / L
        return [(x * s, y * s, a) for (x, y, a) in sq], L
    if name in ALIAS:
        name = 'B%d' % ALIAS[name]
    if name.startswith('B') and name[1:].isdigit():
        b = basins()[int(name[1:])]
        return [tuple(v) for v in b['sq']], b['L']
    if name in NAMED:
        L, k = NAMED[name]
        return basin_by_L(L, k)
    raise KeyError(name)


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        h.update(f.read())
    return h.hexdigest()
