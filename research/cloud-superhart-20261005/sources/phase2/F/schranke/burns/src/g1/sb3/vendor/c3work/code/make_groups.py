"""Write group files grp_f<f>_<corners>.json with the canonical frame patterns of frame count f and
the given corner-set type that are NOT yet covered by any exact pool (*_ucert_pool.json) and are
not excluded from the task (E1 pattern).  Canonical patterns already have the representative
corner set of their type (BL | BL,BR | BL,TR | BL,BR,TL | all).
Usage: python3 make_groups.py f [f ...]"""
import sys, json, glob
from frame_patterns import patterns

E1 = (('BL', 'BR', 'TL', 'TR'), (1, 2, 2, 2))
covered = set()
for fn in glob.glob('u*_ucert_pool.json') + glob.glob('g*_ucert_pool.json'):
    try:
        d = json.load(open(fn))
    except Exception:
        continue
    for c in d['coverage']:
        if c['excluded']:
            covered.add((tuple(c['pattern'][0]), tuple(c['pattern'][1])))
for f in map(int, sys.argv[1:]):
    groups = {}
    for p in patterns(f):
        if p in covered or p == E1:
            continue
        groups.setdefault(p[0], []).append(p)
    for cs, lst in sorted(groups.items()):
        name = 'grp_f%d_%s' % (f, ''.join(cs) or 'none')
        json.dump(dict(patterns=[[list(p[0]), list(p[1])] for p in lst]), open(name + '.json', 'w'))
        print(name, len(lst))
