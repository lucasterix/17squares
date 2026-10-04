"""Non-author M4 reproduction (snredock-codecheck), own code, exact Fractions only.

Replay: python own_m4_v1.py      (from this directory; reads the pinned copies in ../snredock/inputs/)
Rebuilds the master's rigid motion of W's group {2,6,9,15} (rotation (3/5, 4/5) about the group's centre mean,
then the translation that centres the group's vertex bounding box in [0, L_W]) with this file's own code,
compares all 17 poses exactly with the master's CLASS_INVARIANCE_CHECK.json, and decides k (tilts > 1/64)
exactly with an own bracket of sin(1/64): x - x^3/6 < sin x < x - x^3/6 + x^5/120 (x = 1/64), refined by
bisection-free comparison of m^2 when m is inside the bracket (never happens here; then it raises).
Also recomputes the short-neighbour graph |c_i - c_j|^2 < 5/4 before/after, internal distances, containment.
Writes own_m4_v1.json.  Expected: PASS true, k 7 -> 11, exact equality with the master state.
"""
import hashlib
import json
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
SN = os.path.join(os.path.dirname(HERE), 'snredock')
W_SHA = '1436aff5aa0165546fa591204e3eb72493163b4f9a5721b28a2d8dadb5811628'
M_SHA = '8861bb7f31a1269ffae39cd2988ff15cb4f79effad4781d695c4ecd923247a82'
X0 = F(1, 64)
SIN_LO = X0 - X0 ** 3 / 6                    # sin x > x - x^3/6 for 0 < x < 1
SIN_HI = X0 - X0 ** 3 / 6 + X0 ** 5 / 120    # sin x < x - x^3/6 + x^5/120


def load(rel, sha):
    raw = open(os.path.join(SN, *rel.split('/')), 'rb').read()
    if hashlib.sha256(raw).hexdigest() != sha:
        raise ValueError('changed: ' + rel)
    d = json.loads(raw)
    rows = [[F(r['x']), F(r['y']), F(r['cos']), F(r['sin'])] for r in d['squares']]
    for r in rows:
        if r[2] ** 2 + r[3] ** 2 != 1:
            raise ValueError('non-unit frame')
    return F(d['L']), rows


def tilted(c, s):
    m = min(abs(c), abs(s))
    if m > SIN_HI:
        return True
    if m < SIN_LO:
        return False
    raise ValueError('tilt undecided by the bracket')


def k_of(rows):
    return sorted(i for i, r in enumerate(rows) if tilted(r[2], r[3]))


def edges(rows):
    out = []
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            if (rows[i][0] - rows[j][0]) ** 2 + (rows[i][1] - rows[j][1]) ** 2 < F(5, 4):
                out.append((i, j))
    return out


def verts(r):
    x, y, c, s = r
    return [(x + (a * c - b * s) / 2, y + (a * s + b * c) / 2) for a in (-1, 1) for b in (-1, 1)]


def main():
    L, W = load('inputs/WITNESS_SIMPLE.json', W_SHA)
    Lm, M = load('inputs/master/CLASS_INVARIANCE_CHECK.json', M_SHA)
    grp = [2, 6, 9, 15]
    c, s = F(3, 5), F(4, 5)
    cx = sum(W[i][0] for i in grp) / 4
    cy = sum(W[i][1] for i in grp) / 4
    mv = {}
    for i in grp:
        dx, dy = W[i][0] - cx, W[i][1] - cy
        mv[i] = [c * dx - s * dy, s * dx + c * dy, c * W[i][2] - s * W[i][3], s * W[i][2] + c * W[i][3]]
    vs = [v for i in grp for v in verts(mv[i])]
    tx = (L - min(v[0] for v in vs) - max(v[0] for v in vs)) / 2
    ty = (L - min(v[1] for v in vs) - max(v[1] for v in vs)) / 2
    for i in grp:
        mv[i][0] += tx
        mv[i][1] += ty
    out = [mv.get(i, W[i]) for i in range(17)]
    eq = (L == Lm) and all(out[i] == M[i] for i in range(17))
    kb, ka, km = k_of(W), k_of(out), k_of(M)
    dist = all((out[i][0] - out[j][0]) ** 2 + (out[i][1] - out[j][1]) ** 2 == (W[i][0] - W[j][0]) ** 2 + (W[i][1] - W[j][1]) ** 2
               for i in grp for j in grp)
    # relative frames inside the group preserved (rotation only): c_i c_j + s_i s_j and s_i c_j - c_i s_j
    frames = all(out[i][2] * out[j][2] + out[i][3] * out[j][3] == W[i][2] * W[j][2] + W[i][3] * W[j][3] and
                 out[i][3] * out[j][2] - out[i][2] * out[j][3] == W[i][3] * W[j][2] - W[i][2] * W[j][3]
                 for i in grp for j in grp)
    cont = all(0 <= x <= L and 0 <= y <= L for r in out for (x, y) in verts(r))
    eb, ea = edges(W), edges(out)
    res = {'tool': 'own_m4_v1.py (snredock-codecheck, non-author)', 'W_sha256': W_SHA, 'master_sha256': M_SHA,
           'translation': [str(tx), str(ty)], 'equal_master_state_exactly': eq,
           'k_before': len(kb), 'k_after': len(ka), 'k_master_state': len(km), 'tilted_before': kb, 'tilted_after': ka,
           'internal_distances_preserved': dist, 'relative_frames_preserved': frames, 'all_contained': cont,
           'edges_before': eb, 'edges_after': ea, 'n_edges_before': len(eb), 'n_edges_after': len(ea),
           'graph_changed': eb != ea}
    res['PASS'] = eq and len(kb) == 7 and len(ka) == 11 and len(km) == 11 and dist and frames and cont
    with open(os.path.join(HERE, 'own_m4_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
        f.write('\n')
    print(json.dumps({k: res[k] for k in ('PASS', 'equal_master_state_exactly', 'k_before', 'k_after', 'k_master_state',
                                           'internal_distances_preserved', 'relative_frames_preserved', 'all_contained',
                                           'n_edges_before', 'n_edges_after', 'graph_changed')}))
    return 0 if res['PASS'] else 1


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('never run with -O')
    sys.exit(main())
