#!/usr/bin/env python3
"""aud_structs.py -- auditor's OWN derivation (from C14X.md ss1-4, 6) of the C14 structure orbits and cell lists.
Written by c14r2-coverage-audit; imports nothing from the producers/kernels. Exact arithmetic (Fraction); the
live-component test uses exact sqrt(2) comparisons (no decimal bound).
  constant: hole pairs H (2 of the 16 cells), orbits under the 8 symmetries of the 4x4 grid;
            Fix + W1 + row/column chains (W2) -> P^-,P^+ (closed-form longest path along sorted chains);
            X4 = {x: #{occupied kl : P^+_kl < x < P^-_kl + s} >= 4}; closed components of [0,V]\\X4, live iff
            length >= sqrt2 - gamma; bands = hole bands C_k (k in K) meeting the component; labels '*' or k,k+1,'B'.
  moving:   Lemma M patterns = 1 or 2 cell-disjoint chains (a chain = cells k..k+n of one row or column, n=1..3)
            plus 2-#chains fixed holes; canonical key = min over the 8 maps of
            (sorted tuple of sorted chain-cell tuples, sorted hole tuple); tokens: sliders with band-closure ranges,
            fixed tokens; W2 chains among tokens with the same fixed row (x) / fixed column (y); bands = all C_k
            meeting a live component; labels e j j and e j j+1.
Usage: python3 aud_structs.py  (prints a summary; used as a module by aud_closure.py)"""
import itertools
from fractions import Fraction as Q

V = Q(11689, 2500)
S = Q(3937, 4000)
D = V - 4 * S
GAM = V - 4
IOTA = (1 - S) / 2
SIG0 = 1 - D / 64


def ge_sqrt2_minus_gamma(length):
    """exact test length >= sqrt(2) - gamma  <=>  length + gamma >= sqrt 2."""
    t = length + GAM
    return t >= 0 and t * t >= 2


MAPS = [(tr, fx, fy) for tr in (0, 1) for fx in (0, 1) for fy in (0, 1)]


def apply(mp, c):
    tr, fx, fy = mp
    k, l = c
    if tr:
        k, l = l, k
    if fx:
        k = 3 - k
    if fy:
        l = 3 - l
    return (k, l)


def check_group():
    # the 8 maps are distinct and closed under composition (the dihedral group of the grid)
    cells = [(k, l) for k in range(4) for l in range(4)]
    perms = [tuple(apply(mp, c) for c in cells) for mp in MAPS]
    assert len(set(perms)) == 8
    idx = {p: i for i, p in enumerate(perms)}
    for p in perms:
        for q in perms:
            comp = tuple(p[cells.index(qc)] for qc in q)
            assert comp in idx
    return True


def const_orbits():
    cells = [(k, l) for k in range(4) for l in range(4)]
    orb = {}
    for pr in itertools.combinations(cells, 2):
        key = min(tuple(sorted(apply(mp, c) for c in pr)) for mp in MAPS)
        orb.setdefault(key, set()).add(tuple(sorted(pr)))
    reps = sorted(orb)
    return reps, [len(orb[r]) for r in reps]


def longest_path_bounds(items):
    """items: list of (key, lo, hi) totally ordered left->right along one chain (all pairs constrained by
    x_j - x_i >= SIG0 for i before j).  Returns dict key->(lo', hi')."""
    out = {}
    los, his = [], []
    for (_, lo, hi) in items:
        los.append(lo)
        his.append(hi)
    n = len(items)
    lo2 = list(los)
    for j in range(1, n):
        lo2[j] = max(lo2[j], lo2[j - 1] + SIG0)
    hi2 = list(his)
    for j in range(n - 2, -1, -1):
        hi2[j] = min(hi2[j], hi2[j + 1] - SIG0)
    for j, (k, _, _) in enumerate(items):
        out[k] = (lo2[j], hi2[j])
    return out


def cover4(ivals):
    """open set {x in (0,V): #{(a,b) in ivals: a<x<b} >= 4} as sorted disjoint open intervals (a sweep)."""
    pts = sorted(set([Q(0), V] + [p for iv in ivals for p in iv if 0 <= p <= V]))
    def cnt(x):
        return sum(1 for a, b in ivals if a < x < b)
    res = []
    for a, b in zip(pts, pts[1:]):
        if cnt((a + b) / 2) >= 4:
            if res and res[-1][1] == a and cnt(a) >= 4:
                res[-1] = (res[-1][0], b)
            else:
                res.append((a, b))
    return res


def components(opens):
    comps, cur = [], Q(0)
    for a, b in opens:
        comps.append((cur, a))
        cur = b
    comps.append((cur, V))
    return comps


def band_meets(k, a, b):
    # band C_k = (kS+D, (k+1)S) open; component [a,b] closed; meet iff max(a, kS+D) < min(b, (k+1)S)
    return max(a, k * S + D) < min(b, (k + 1) * S)


def const_cells(holes):
    occ = [(k, l) for k in range(4) for l in range(4) if (k, l) not in holes]
    res = {}
    info = {}
    for ax in (0, 1):
        # Fix + W1
        rng = {c: (max(c[ax] * S, IOTA), min(c[ax] * S + D, V - S - IOTA)) for c in occ}
        # chains: same other index, ordered by own index
        bounds = {}
        for line in range(4):
            items = sorted([(c, rng[c][0], rng[c][1]) for c in occ if c[1 - ax] == line], key=lambda t: t[0][ax])
            bounds.update(longest_path_bounds(items))
        for c in occ:
            assert bounds[c][0] <= bounds[c][1]
        ivals = [(bounds[c][1], bounds[c][0] + S) for c in occ]
        X4 = cover4(ivals)
        K = sorted(set(h[ax] for h in holes))
        live = []
        dead_nonhole_meet = []
        for (a, b) in components(X4):
            if not ge_sqrt2_minus_gamma(b - a):
                continue
            bands = [k for k in K if band_meets(k, a, b)]
            other = [k for k in range(4) if k not in K and band_meets(k, a, b)]
            if other:
                dead_nonhole_meet.append((a, b, other))
            assert bands, ("live component without hole band", holes, ax, a, b)
            assert len(bands) <= 2 and (len(bands) < 2 or bands[1] == bands[0] + 1)
            live.append((a, b, bands))
        info[ax] = {"X4": X4, "live": live, "nonhole_meet": dead_nonhole_meet}
        res[ax] = [(i, lab) for i, (a, b, bands) in enumerate(live)
                   for lab in ([str(bands[0]), str(bands[1]), "B"] if len(bands) == 2 else ["*"])]
    cells = [(ix, lx, iy, ly) for (ix, lx) in res[0] for (iy, ly) in res[1]]
    return cells, info


def all_chains():
    ch = []
    for orient in ("H", "V"):
        for line in range(4):
            for start in range(3):
                for n in range(1, 4 - start):
                    cells = tuple(sorted(((j, line) if orient == "H" else (line, j)) for j in range(start, start + n + 1)))
                    ch.append(cells)
    return ch


def canon(groups, holes):
    best = None
    for mp in MAPS:
        key = (tuple(sorted(tuple(sorted(apply(mp, c) for c in g)) for g in groups)),
               tuple(sorted(apply(mp, c) for c in holes)))
        if best is None or key < best:
            best = key
    return best


def moving_patterns():
    chains = all_chains()
    assert len(chains) == 48
    cells16 = [(k, l) for k in range(4) for l in range(4)]
    orbits = {}
    raw = 0
    for nch in (1, 2):
        for grp in itertools.combinations(chains, nch):
            used = [c for g in grp for c in g]
            if len(used) != len(set(used)):
                continue          # chains must be cell-disjoint (rules (ii),(iii); sharing => one chain)
            free = [c for c in cells16 if c not in set(used)]
            nsl = sum(len(g) - 1 for g in grp)
            nfixed = 14 - nsl
            nholes = len(free) - nfixed
            assert nholes == 2 - nch
            for hs in itertools.combinations(free, nholes):
                raw += 1
                orbits.setdefault(canon(grp, hs), set()).add((tuple(sorted(grp)), hs))
    keys = sorted(orbits)
    return keys, [len(orbits[k]) for k in keys], raw


def moving_cells(key):
    groups, holes = key
    toks = []   # (xrange, yrange, fixed_row, fixed_col)
    used = set()
    for g in groups:
        used |= set(g)
        ks = sorted(set(c[0] for c in g))
        ls = sorted(set(c[1] for c in g))
        if len(ls) == 1:        # horizontal chain in row l: column sliders in bands ks[0]..ks[-1]-1
            l = ls[0]
            for j in range(ks[0], ks[-1]):
                toks.append(((j * S + D, (j + 1) * S), (l * S, l * S + D), l, None))
        else:                   # vertical chain in column k: row sliders
            assert len(ks) == 1
            k = ks[0]
            for j in range(ls[0], ls[-1]):
                toks.append(((k * S, k * S + D), (j * S + D, (j + 1) * S), None, k))
    for k in range(4):
        for l in range(4):
            if (k, l) not in used and (k, l) not in holes:
                toks.append(((k * S, k * S + D), (l * S, l * S + D), l, k))
    assert len(toks) == 14
    res, info = {}, {}
    for ax in (0, 1):
        fix = 2 if ax == 0 else 3
        rng = {i: (max(t[ax][0], IOTA), min(t[ax][1], V - S - IOTA)) for i, t in enumerate(toks)}
        bounds = dict(rng)
        for line in range(4):
            mem = [i for i, t in enumerate(toks) if t[fix] == line]
            mem.sort(key=lambda i: toks[i][ax][0])
            for a_, b_ in zip(mem, mem[1:]):
                assert toks[a_][ax][1] <= toks[b_][ax][0], "ranges in a fixed line not ordered"
            bounds.update(longest_path_bounds([(i, rng[i][0], rng[i][1]) for i in mem]))
        for i in bounds:
            assert bounds[i][0] <= bounds[i][1]
        X4 = cover4([(bounds[i][1], bounds[i][0] + S) for i in range(14)])
        live = []
        for (a, b) in components(X4):
            if not ge_sqrt2_minus_gamma(b - a):
                continue
            bands = [k for k in range(4) if band_meets(k, a, b)]
            assert bands
            live.append((a, b, bands))
        info[ax] = {"X4": X4, "live": live}
        labs = lambda bands: [f"e{j}{j}" for j in bands] + [f"e{j}{j + 1}" for j in bands if j + 1 in bands]
        res[ax] = [(i, lab) for i, (a, b, bands) in enumerate(live) for lab in labs(bands)]
    cells = [(ix, lx, iy, ly) for (ix, lx) in res[0] for (iy, ly) in res[1]]
    return cells, info


if __name__ == "__main__":
    check_group()
    reps, sizes = const_orbits()
    print("constant orbits", len(reps), "sum sizes", sum(sizes))
    keys, msz, raw = moving_patterns()
    print("moving orbits", len(keys), "raw patterns", raw, "one-chain", sum(1 for k in keys if len(k[0]) == 1),
          "two-chain", sum(1 for k in keys if len(k[0]) == 2))
    nc = [len(const_cells([tuple(c) for c in r])[0]) for r in reps]
    print("const cells per si", nc)
    nm = [len(moving_cells(k)[0]) for k in keys]
    print("moving cells: min", min(nm), "max", max(nm), "zero-cell patterns", sum(1 for x in nm if x == 0))
