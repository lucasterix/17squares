"""w14_patterns.py -- token patterns of fourteen near-axis cores with MOVING holes
(C14^m) and their Lemma W14 / Theorem X14 data (exact, Fraction).

Pattern model (proof in C14X.md section 6).  Every token is fixed (p in [ks, ks+d],
q in [ls, ls+d]) or slides by one column (p in the open band C_k: column k+1 for
a < p - ks, column k after; its row is fixed) or by one row (transposed); no
token slides in both directions (C14-TOK (c), hand proof by the auditor).  Sliders
of one row whose bands are consecutive form a CHAIN (a hole travelling along the
row); counting cells shows there are at most two chains, pairwise cell-disjoint,
and 2 - #chains fixed holes.  Patterns with #chains >= 1 are the moving-hole
patterns; #chains = 0 gives the 21 constant structures of w14_struct.py.

For every pattern (orbit representative under the 8 symmetries of the square):
  * core ranges: fixed [ks, ks+d]; slider [ks+d, (k+1)s] (closure of the band);
  * difference system: W1 walls; W2 row chains among tokens with the same FIXED
    row (sorted by x-range), column chains among tokens with the same fixed column;
  * guaranteed coverage, X4 / Y4, live components with the bands they meet.
Replay: /opt/homebrew/bin/python3 w14_patterns.py -> w14_patterns.json, W14_PATTERNS PASS
"""
import itertools
import json
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c14x_common import V, S, D, GAMMA, IOTA, SIGMA0, SQ2_LO   # noqa: E402

FMIN_LO = SQ2_LO - GAMMA


def chains_all():
    out = []
    for l in range(4):
        for c0 in range(4):
            for c1 in range(c0 + 1, 4):
                out.append(("H", l, c0, c1))
    for k in range(4):
        for r0 in range(4):
            for r1 in range(r0 + 1, 4):
                out.append(("V", k, r0, r1))
    return out


def chain_cells(ch):
    t, a, b0, b1 = ch
    if t == "H":
        return [(c, a) for c in range(b0, b1 + 1)]
    return [(a, r) for r in range(b0, b1 + 1)]


def tokens_of(chains, fixed_holes):
    """list of tokens (xkind, xidx, ykind, yidx); kind 'F' fixed or 'S' slider band."""
    used = set()
    toks = []
    for ch in chains:
        cells = chain_cells(ch)
        used |= set(cells)
        t, a, b0, b1 = ch
        for j in range(b0, b1):
            if t == "H":
                toks.append(("S", j, "F", a))
            else:
                toks.append(("F", a, "S", j))
    for k in range(4):
        for l in range(4):
            if (k, l) in used or (k, l) in fixed_holes:
                continue
            toks.append(("F", k, "F", l))
    assert len(toks) == 14
    return toks


def sym_maps():
    maps = []
    for tr in (0, 1):
        for fx in (0, 1):
            for fy in (0, 1):
                maps.append((tr, fx, fy))
    return maps


def apply_cell(mp, c):
    tr, fx, fy = mp
    k, l = c
    if tr:
        k, l = l, k
    if fx:
        k = 3 - k
    if fy:
        l = 3 - l
    return (k, l)


def canon(chains, holes):
    """canonical key: sorted tuple of chain cell-sets and sorted holes, minimised over maps."""
    best = None
    for mp in sym_maps():
        cs = tuple(sorted(tuple(sorted(apply_cell(mp, c) for c in chain_cells(ch))) for ch in chains))
        hs = tuple(sorted(apply_cell(mp, c) for c in holes))
        key = (cs, hs)
        if best is None or key < best:
            best = key
    return best


def chain_from_cells(cells):
    ks = set(c[0] for c in cells)
    ls = set(c[1] for c in cells)
    if len(ls) == 1:
        l = ls.pop()
        return ("H", l, min(ks), max(ks))
    k = ks.pop()
    return ("V", k, min(c[1] for c in cells), max(c[1] for c in cells))


def enumerate_patterns():
    allc = chains_all()
    reps = {}
    for nch in (1, 2):
        for chs in itertools.combinations(allc, nch):
            cells = [set(chain_cells(c)) for c in chs]
            if nch == 2 and cells[0] & cells[1]:
                continue
            used = set().union(*cells)
            free = [(k, l) for k in range(4) for l in range(4) if (k, l) not in used]
            for holes in itertools.combinations(free, 2 - nch):
                key = canon(chs, holes)
                if key not in reps:
                    reps[key] = ([chain_from_cells(cs) for cs in key[0]], list(key[1]))
    return [reps[k] for k in sorted(reps)]


def ranges(tok):
    xk, xi, yk, yi = tok
    px = (xi * S, xi * S + D) if xk == "F" else (xi * S + D, (xi + 1) * S)
    qy = (yi * S, yi * S + D) if yk == "F" else (yi * S + D, (yi + 1) * S)
    return px, qy


def diff_bounds(toks):
    """tightest bounds by Bellman-Ford: W1 + ranges + W2 chains."""
    n = len(toks)
    P = [list(ranges(t)[0]) for t in toks]
    Qb = [list(ranges(t)[1]) for t in toks]
    for i in range(n):
        P[i][0] = max(P[i][0], IOTA)
        P[i][1] = min(P[i][1], V - S - IOTA)
        Qb[i][0] = max(Qb[i][0], IOTA)
        Qb[i][1] = min(Qb[i][1], V - S - IOTA)
    xpairs, ypairs = [], []
    for i in range(n):
        for j in range(n):
            ti, tj = toks[i], toks[j]
            # row chain: both have FIXED row index equal; order by x-range
            if ti[2] == "F" and tj[2] == "F" and ti[3] == tj[3] and i != j:
                ri, rj = ranges(ti)[0], ranges(tj)[0]
                if ri[1] <= rj[0] and ri != rj:
                    xpairs.append((i, j))
            if ti[0] == "F" and tj[0] == "F" and ti[1] == tj[1] and i != j:
                ri, rj = ranges(ti)[1], ranges(tj)[1]
                if ri[1] <= rj[0] and ri != rj:
                    ypairs.append((i, j))
    for B, pairs in ((P, xpairs), (Qb, ypairs)):
        changed = True
        while changed:
            changed = False
            for i, j in pairs:
                if B[i][0] + SIGMA0 > B[j][0]:
                    B[j][0] = B[i][0] + SIGMA0
                    changed = True
                if B[j][1] - SIGMA0 < B[i][1]:
                    B[i][1] = B[j][1] - SIGMA0
                    changed = True
    ok = all(P[i][0] <= P[i][1] and Qb[i][0] <= Qb[i][1] for i in range(n))
    return ok, P, Qb, len(xpairs), len(ypairs)


def open_cover(ivals, level):
    pts = sorted(set([F(0), V] + [p for iv in ivals for p in iv]))

    def cnt(x):
        return sum(1 for (a, b) in ivals if a < x < b)
    good = []
    for a, b in zip(pts, pts[1:]):
        if cnt((a + b) / 2) >= level:
            if good and good[-1][1] == a and cnt(a) >= level:
                good[-1] = (good[-1][0], b)
            else:
                good.append((a, b))
    return good


def components(opens):
    out, cur = [], F(0)
    for a, b in opens:
        out.append((cur, a))
        cur = b
    out.append((cur, V))
    live = []
    for a, b in out:
        if b - a >= FMIN_LO:
            bands = [k for k in range(4) if max(a, k * S + D) < min(b, (k + 1) * S)]
            assert bands, "live component meets no band"
            live.append((a, b, bands))
    return live


def analyse(chains, holes):
    toks = tokens_of(chains, holes)
    ok, P, Qb, nx, ny = diff_bounds(toks)
    res = {"chains": [list(c) for c in chains], "fixed_holes": [list(h) for h in holes],
           "tokens": [list(t) for t in toks], "feasible_bounds": ok}
    if not ok:
        return res
    X4 = open_cover([(P[i][1], P[i][0] + S) for i in range(14)], 4)
    Y4 = open_cover([(Qb[i][1], Qb[i][0] + S) for i in range(14)], 4)
    res["X4"] = [[str(a), str(b)] for a, b in X4]
    res["Y4"] = [[str(a), str(b)] for a, b in Y4]
    res["cx"] = [[str(a), str(b), bands] for a, b, bands in components(X4)]
    res["cy"] = [[str(a), str(b), bands] for a, b, bands in components(Y4)]
    res["cores"] = {str(i): [str(P[i][0] + S / 2), str(P[i][1] + S / 2), str(Qb[i][0] + S / 2), str(Qb[i][1] + S / 2)]
                    for i in range(14)}
    return res


def main():
    pats = enumerate_patterns()
    out = [analyse(ch, h) for ch, h in pats]
    nbad = sum(1 for r in out if not r["feasible_bounds"])
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "w14_patterns.json"), "w") as fh:
        json.dump(out, fh, indent=0)
    print("moving-hole patterns (orbits):", len(out), " with infeasible W14 bounds (excluded outright):", nbad)
    from collections import Counter
    print("chains per pattern:", Counter(len(r["chains"]) for r in out))
    print("W14_PATTERNS PASS")


if __name__ == "__main__":
    main()
