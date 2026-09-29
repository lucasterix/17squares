"""a1-inventory: frame pattern of every tier-1 atlas variant (FRAMEWORK.md sec. 0/1).
Exact rational evaluation of the STORED float representative: centres c (floats = exact dyadic rationals) in [0,L]^2,
scaled about the origin by lambda = T/L (T = 4675530093604551/10^15); square q is near wall W iff its scaled wall distance
< D = 4/5.  Pattern = occupied corners + side counts per wall (L=x=0, R=x=T, B=y=0, T=y=T).  Reports the smallest
|d_T - 4/5| (margin) per variant.  Usage: frame_patterns.py <out.json>"""
import json, sys
from fractions import Fraction as F
T = F(4675530093604551, 10**15)
D = F(4, 5)
ROOT = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
TIER1 = ['4.675530', '4.677648', '4.678575', '4.678926', '4.680125', '4.681690', '4.681980', '4.681990', '4.682461',
         '4.682716', '4.682975', '4.683014', '4.683018', '4.683028', '4.683484', '4.683507', '4.683831', '4.685293']
NAMES = {'4.675530': 'E1', '4.677648': 'Burns', '4.678575': 'L3', '4.678926': 'M2', '4.680125': 'Cantrell',
         '4.681690': 'S007', '4.682461': 'X000', '4.682975': 'B012'}


def pattern(L, cs, thr=D):
    lam = T / L
    near = []
    marg = None
    for (x, y) in cs:
        d = {'L': x * lam, 'R': (L - x) * lam, 'B': y * lam, 'T': (L - y) * lam}
        n = frozenset(w for w, v in d.items() if v < thr)
        m = min(abs(v - thr) for v in d.values())
        marg = m if marg is None else min(marg, m)
        near.append(n)
    corners, sides = [], {'L': 0, 'R': 0, 'B': 0, 'T': 0}
    for n in near:
        if len(n) == 2:
            assert not ({'L', 'R'} <= n or {'B', 'T'} <= n)
            corners.append(''.join(sorted(n)))
        elif len(n) == 1:
            sides[next(iter(n))] += 1
        assert len(n) <= 2
    f = sum(1 for n in near if n)
    return {'f': f, 'corners': sorted(corners), 'sides': sides, 'margin': float(marg),
            'e1_pattern': len(corners) == 4 and sorted(sides.values()) == [1, 2, 2, 2]}


def load_atlas():
    out = {}
    for line in open(ROOT + '/phase2/E/le4-atlas-exact/data/atlas_configs.jsonl'):
        d = json.loads(line)
        key = '%.6f' % float(d['L'])
        P = json.loads(d['P']) if isinstance(d['P'], str) else d['P']
        out.setdefault(key, []).append((F(d['L']), [(F(p[0]), F(p[1])) for p in P], d['key']))
    return out


def load_basins_all():
    out = {}
    for d in json.load(open(ROOT + '/work/probe-structure/basins_all.json')):
        key = '%.6f' % d['L']
        out.setdefault(key, []).append((F(d['L']), [(F(p[0]), F(p[1])) for p in d['sq']], d.get('_file', '')))
    return out


if __name__ == '__main__':
    res = {}
    for src, loader in (('le4_atlas', load_atlas), ('basins_all', load_basins_all)):
        data = loader()
        for lev in TIER1:
            rows = []
            for (L, cs, tag) in data.get(lev, []):
                assert len(cs) == 17
                p = pattern(L, cs)
                p['L'] = float(L); p['tag'] = str(tag)[:40]
                rows.append(p)
            res.setdefault(lev, {})[src] = rows
    json.dump(res, open(sys.argv[1], 'w'), indent=1)
    for lev in TIER1:
        for src in ('le4_atlas', 'basins_all'):
            rows = res[lev][src]
            pats = {}
            for p in rows:
                k = (p['f'], tuple(p['corners']), tuple(sorted(p['sides'].items())), p['e1_pattern'])
                pats.setdefault(k, []).append(p['margin'])
            for k, ms in pats.items():
                print(lev, NAMES.get(lev, ''), src, 'n=%d' % len(ms), 'f=%d' % k[0], 'corners=%s' % ','.join(k[1]),
                      'sides=%s' % ''.join('%s%d' % s for s in k[2]), 'E1pat=%s' % k[3], 'minmargin=%.4f' % min(ms))
