"""k_prop.py -- own exact arc-consistency for the S1J model on a SUBSET of tokens (NON-AUTHOR check, run 20260924-18).

Model (all rows necessary; dropping tokens or rows is sound): tokens t in SUBSET with centre in the Fix box at V,
|p_t - p_u| >= 1 (Lemma E, both tilts <= 1/64: w >= 1), |p_t - z_i| >= R_i with R_i = (1 + wlow(m_i))/2 <=
(1 + w(t_i - 1/64))/2 (Lemma E for a token against a square of unsigned tilt t_i >= 2atan(m_i)).
Algorithm (my own, different from the author's): at every level ALL surviving cells of every token are quartered;
a cell is deleted if its sup distance to some T centre box is < R_i, or if for some other subset token every
surviving cell of that token lies within sup distance < 1 of it (first against the neighbour's bounding box, then
cell by cell); repeated to a fixpoint.  A surviving point assignment keeps each of its cells, so an empty token cover
REFUTES the model.  Otherwise NOT REFUTED (no feasibility claim).
Usage: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 k_prop.py CASE DEPTH
       CASE: pstar16 | inner78
"""
import sys
from fractions import Fraction as F

import k_geom as g


def propagate(subset, Ts, depth):
    cov = {t: [g.fixbox(t, g.V)] for t in subset}
    for level in range(depth + 1):
        if level:
            for t in subset:
                cov[t] = [q for c in cov[t] for q in g.quarter(c)]
        for t in subset:
            cov[t] = [c for c in cov[t] if all(g.maxd2(c, zb) >= r2 for (zb, r2) in Ts)]
            if not cov[t]:
                return 'REFUTED', level, t, {u: len(cov[u]) for u in subset}
        changed = True
        while changed:
            changed = False
            for t in subset:
                keep = []
                bbs = {u: g.bbox(cov[u]) for u in subset if u != t}
                for c in cov[t]:
                    sup = True
                    for u in subset:
                        if u == t:
                            continue
                        if g.mind2(c, bbs[u]) >= 1:
                            continue            # every pair of points is >= 1 apart: supported
                        if g.maxd2(c, bbs[u]) < 1 or not any(g.maxd2(c, c2) >= 1 for c2 in cov[u]):
                            sup = False
                            break
                    if sup:
                        keep.append(c)
                if len(keep) != len(cov[t]):
                    changed = True
                    cov[t] = keep
                if not keep:
                    return 'REFUTED', level, t, {u: len(cov[u]) for u in subset}
        print('level %d: cells %s' % (level, {u: len(cov[u]) for u in subset}), flush=True)
    return 'NOT REFUTED', depth, None, {u: len(cov[u]) for u in subset}


def main():
    case, depth = sys.argv[1], int(sys.argv[2])
    if case == 'pstar16':
        ms = [g.Ibox(7)[1], g.Ibox(8)[1]]
        zs = [(F(1482496, 10 ** 6), F(3188498, 10 ** 6)), (F(2318315, 10 ** 6), F(2355896, 10 ** 6))]
        subset = [(1, 3), (2, 2), (2, 3)]
    elif case == 'inner78':
        ms = [F(388093, 1000000), F(502689, 1280000)]
        zs = [(F(2143266, 10 ** 6), F(3105171, 10 ** 6)), (F(1408515, 10 ** 6), F(2392746, 10 ** 6))]
        subset = [(0, 2), (0, 3), (1, 3)]
    else:
        raise SystemExit('unknown case')
    Ts = [(g.pt(zs[i]), g.R2_tok(ms[i])) for i in range(2)]
    res = propagate(subset, Ts, depth)
    print('K PROP %s subset=%s depth<=%d: %s at level %s token %s cells %s' % (case, subset, depth, res[0], res[1],
                                                                              res[2], res[3]))


if __name__ == '__main__':
    main()
