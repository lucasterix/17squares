"""Non-author exact overlap census of the negative controls (snredock-codecheck), own code, Fractions only.

Replay: python own_overlaps_v1.py
For W (WITNESS_SIMPLE), SAC17 choice minus/plus and E1V (pinned copies in ../snredock/inputs/): every pair with a
negative exact SAT gap (interior overlap), the most negative gap, the minimum wall slack at the file's own L and at
the search side 4.675599, and the dilation factor k = max(1, 1/(1+g), (1/2)/(1/2+w)) (margin 0) that the
established reconstruction lemma would need; k * L_search tells whether a dilation could land at side <= V.
Writes own_overlaps_v1.json.
"""
import hashlib
import json
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
SN = os.path.join(os.path.dirname(HERE), 'snredock')
FILES = {
    'W': ('inputs/WITNESS_SIMPLE.json', '1436aff5aa0165546fa591204e3eb72493163b4f9a5721b28a2d8dadb5811628'),
    'SAC17_minus': ('inputs/sac17_choice_minus.json', 'fd44a492783a7b32074b899b0e5d1e1ace74f402c13a783bf6760a5350bbf79b'),
    'SAC17_plus': ('inputs/sac17_choice_plus.json', '30899520363c2a1499e4868b086f1a29286e996ba52141a749f9c398ff6d2326'),
    'E1V': ('inputs/e1_rational_at_V.json', '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70'),
}
V = F(11689, 2500)
LS = F(4675599, 1000000)


def verts(r):
    x, y, c, s = r
    return [(x + (a * c - b * s) / 2, y + (a * s + b * c) / 2) for a in (-1, 1) for b in (-1, 1)]


def gap(ri, rj):
    P, Q = verts(ri), verts(rj)
    best = None
    for (c, s) in (ri[2:], rj[2:]):
        for (nx, ny) in ((c, s), (-s, c)):
            a = [nx * x + ny * y for x, y in P]
            b = [nx * x + ny * y for x, y in Q]
            g = max(min(b) - max(a), min(a) - max(b))
            best = g if best is None or g > best else best
    return best


def main():
    out = {}
    for name, (rel, sha) in FILES.items():
        raw = open(os.path.join(SN, *rel.split('/')), 'rb').read()
        if hashlib.sha256(raw).hexdigest() != sha:
            raise ValueError('changed ' + rel)
        d = json.loads(raw)
        L = F(d['L'])
        R = [(F(r['x']), F(r['y']), F(r['cos']), F(r['sin'])) for r in d['squares']]
        assert all(r[2] ** 2 + r[3] ** 2 == 1 for r in R)
        ov, gmin = [], None
        for i in range(17):
            for j in range(i + 1, 17):
                g = gap(R[i], R[j])
                gmin = g if gmin is None or g < gmin else gmin
                if g < 0:
                    ov.append([i, j, float(g)])
        vs = [v for r in R for v in verts(r)]
        w_own = min(min(x, y, L - x, L - y) for x, y in vs)
        w_s = min(min(x, y, LS - x, LS - y) for x, y in vs)
        k = max(F(1), 1 / (1 + gmin) if gmin < 0 else F(1), F(1, 2) / (F(1, 2) + w_s) if w_s < 0 else F(1))
        out[name] = {'L': str(L), 'overlapping_pairs': ov, 'min_gap': float(gmin), 'wall_slack_own_L': float(w_own),
                     'wall_slack_search_L': float(w_s), 'k_needed_from_search_L': float(k), 'k_times_search_L': float(k * LS),
                     'dilated_from_search_L_le_V': k * LS <= V}
    with open(os.path.join(HERE, 'own_overlaps_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1)
        f.write('\n')
    for k, v in out.items():
        print(k, json.dumps({kk: vv for kk, vv in v.items() if kk != 'overlapping_pairs'}), [p[:2] for p in v['overlapping_pairs']],
              min([p[2] for p in v['overlapping_pairs']], default=None))
    return 0


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('never run with -O')
    sys.exit(main())
