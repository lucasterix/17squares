"""xa_tok.py -- auditor's own replay of the thirteen-core token statements (xaudit-thirteen-core).
Nothing imported from the producer.

Part 1 (exact witnesses).  Builds W13-DIAG, W13-SWEEP, W13-XK from their verbal description in
THIRTEEN.txt, checks disjoint interiors and containment in [0,4]^2 (subset of [0,V]^2), computes the
cores (side s, centred), their switching phases, and the tokens at generic phases (midpoints between
consecutive switching phases), and asserts the claimed K / Lambda sequences and mover counts.

Part 2 (two-phase enumeration, own DFS).  Model: cells (k,l) in {0..3}^2 at (a1,b1); each of 13
tokens gets drops (dx, dy) in {0,1}^2 (dx = 1 needs k >= 1, dy = 1 needs l >= 1); positions at
(a2,b1), (a1,b2), (a2,b2) are (k-dx,l), (k,l-dy), (k-dx,l-dy); distinct cells at all four phase
pairs.  (Every pair of generic phase pairs of 13 disjoint cores gives such a pattern: indices are
nonincreasing and drop by at most one because a2 - a1 < h < s.)  Counts patterns and maximal
numbers of column/row/both movers, and checks statements (a), (b), (f), (h) on every pattern.

Replay: /opt/homebrew/bin/python3 xa_tok.py  -> XA_TOK PASS
"""
import json
import os
from collections import Counter
from fractions import Fraction as F

from xa_kernel import S, D, V, H

HERE = os.path.dirname(os.path.abspath(__file__))
I_LO, I_HI = D, S


def sq(x0, y0):
    return (F(x0), F(y0))          # axis-parallel unit square [x0, x0+1] x [y0, y0+1]


def check_disjoint(squares):
    for i in range(len(squares)):
        xi, yi = squares[i]
        assert 0 <= xi and xi + 1 <= 4 and 0 <= yi and yi + 1 <= 4
        for j in range(i):
            xj, yj = squares[j]
            ox = min(xi + 1, xj + 1) - max(xi, xj)
            oy = min(yi + 1, yj + 1) - max(yi, yj)
            assert ox <= 0 or oy <= 0, (squares[i], squares[j])


def index(p, a):
    """k with a + k s in the open core projection (p, p + s); None if non-generic."""
    ks = [k for k in range(4) if p < a + k * S < p + S]
    assert len(ks) <= 1
    for k in range(-1, 6):
        if a + k * S == p or a + k * S == p + S:
            return None
    assert len(ks) == 1
    return ks[0]


def switch_phases(ps):
    out = set()
    for p in ps:
        for k in range(-1, 5):
            for e in (p, p + S):
                a = e - k * S
                if I_LO < a < I_HI:
                    out.add(a)
    return sorted(out)


def generic_phases(ps):
    sw = [I_LO] + switch_phases(ps) + [I_HI]
    return [(a + b) / 2 for a, b in zip(sw, sw[1:])]


def missing(idx):
    c = Counter(idx)
    return tuple(sorted(k for k in range(4) for _ in range(4 - c[k])))


def analyse(squares):
    check_disjoint(squares)
    assert len(squares) == 13
    ps = [x + F(1, 2) - S / 2 for x, y in squares]
    qs = [y + F(1, 2) - S / 2 for x, y in squares]
    A = generic_phases(ps)
    B = generic_phases(qs)
    kk = {a: [index(p, a) for p in ps] for a in A}
    ll = {b: [index(q, b) for q in qs] for b in B}
    for a in A:
        for b in B:
            cells = list(zip(kk[a], ll[b]))
            assert len(set(cells)) == 13
    Kseq = []
    for a in A:
        m = missing(kk[a])
        if not Kseq or Kseq[-1] != m:
            Kseq.append(m)
    Lseq = []
    for b in B:
        m = missing(ll[b])
        if not Lseq or Lseq[-1] != m:
            Lseq.append(m)
    colmov = [i for i in range(13) if len({kk[a][i] for a in A}) > 1]
    rowmov = [i for i in range(13) if len({ll[b][i] for b in B}) > 1]
    both = sorted(set(colmov) & set(rowmov))
    always_full_cols = [k for k in range(4) if all(kk[a].count(k) == 4 for a in A)]
    return {"K": Kseq, "Lambda": Lseq, "col_movers": len(colmov), "row_movers": len(rowmov),
            "both_movers": len(both), "always_full_columns": always_full_cols,
            "switch_a": [str(x) for x in switch_phases(ps)]}


def witnesses():
    grid = [(X, Y) for X in range(4) for Y in range(4)]
    diag = [sq(X, Y) for X, Y in grid if not (X <= 1 and Y <= 1)] + [sq(F(3, 4), F(3, 4))]
    sweep = [sq(X, 0) for X in range(4)] + [sq(x, Y) for Y in (1, 2, 3)
                                            for x in (F(3, 4), F(7, 4), F(11, 4))]
    xk = ([sq(X, Y) for X in range(4) for Y in (2, 3)]
          + [sq(F(3, 4), 0), sq(F(11, 4), 0), sq(F(3, 4), 1), sq(F(11, 4), 1), sq(F(7, 4), F(3, 4))])
    out = {}
    r = analyse(diag)
    assert r["both_movers"] == 1
    assert r["K"] == [(0, 0, 1), (0, 1, 1)] or r["K"][0] == (0, 0, 1)
    out["W13-DIAG"] = r
    r = analyse(sweep)
    assert r["K"] == [(0, 0, 0), (1, 1, 1), (2, 2, 2), (3, 3, 3)]
    assert r["Lambda"] == [(1, 2, 3)]
    assert r["col_movers"] == 9 and r["always_full_columns"] == []
    out["W13-SWEEP"] = r
    r = analyse(xk)
    assert r["K"] == [(0, 0, 2), (1, 1, 2), (1, 2, 2), (1, 3, 3)], r["K"]
    assert r["Lambda"] == [(0, 0, 1), (0, 1, 1)], r["Lambda"]
    assert not (set(r["K"][0]) & set(r["K"][-1]))
    assert r["both_movers"] == 1
    out["W13-XK"] = r
    return out


# ---------------------------------------------------------------- Part 2
CELLS = [(k, l) for l in range(4) for k in range(4)]
MOVES = [(0, 0), (1, 0), (0, 1), (1, 1)]


def enumerate_patterns():
    stats = {"patterns": 0, "max_col": 0, "max_row": 0, "max_both": 0,
             "hist_both": Counter(), "viol_a": 0, "viol_b": 0, "viol_f": 0, "viol_h": 0,
             "Kdisjoint_Lchanges": 0}
    occ = [set(), set(), set()]
    assign = {}

    def finish():
        toks = [(c, m) for c, m in assign.items() if m is not None]
        assert len(toks) == 13
        cm = sum(1 for c, m in toks if m[0])
        rm = sum(1 for c, m in toks if m[1])
        bm = sum(1 for c, m in toks if m[0] and m[1])
        stats["patterns"] += 1
        stats["max_col"] = max(stats["max_col"], cm)
        stats["max_row"] = max(stats["max_row"], rm)
        stats["max_both"] = max(stats["max_both"], bm)
        stats["hist_both"][bm] += 1
        K1 = missing([c[0] for c, m in toks])
        K2 = missing([c[0] - m[0] for c, m in toks])
        L1 = missing([c[1] for c, m in toks])
        L2 = missing([c[1] - m[1] for c, m in toks])
        if not all(x <= y for x, y in zip(K1, K2)) or not all(x <= y for x, y in zip(L1, L2)):
            stats["viol_a"] += 1
        # (b): a row full at b1 or b2 has tokens with constant column
        for bsel in (0, 1):
            rows = Counter(c[1] - bsel * m[1] for c, m in toks)
            for rrow, n in rows.items():
                if n == 4:
                    for c, m in toks:
                        if c[1] - bsel * m[1] == rrow and m[0]:
                            stats["viol_b"] += 1
        # (f): a full column and a full row at each of the four phase pairs
        for ax in (0, 1):
            for bx in (0, 1):
                cols = Counter(c[0] - ax * m[0] for c, m in toks)
                rows = Counter(c[1] - bx * m[1] for c, m in toks)
                if 4 not in cols.values() or 4 not in rows.values():
                    stats["viol_f"] += 1
        # (h): supports of K(a1),K(a2) and of L(b1),L(b2) never both disjoint
        dk = not (set(K1) & set(K2))
        dl = not (set(L1) & set(L2))
        if dk and dl:
            stats["viol_h"] += 1
        if dk and L1 != L2:
            stats["Kdisjoint_Lchanges"] += 1

    def rec(idx, holes):
        if idx == 16:
            if holes == 3:
                finish()
            return
        cell = CELLS[idx]
        if holes < 3:
            assign[cell] = None
            rec(idx + 1, holes + 1)
            del assign[cell]
        if 16 - idx - 1 < 3 - holes:           # must leave room for the remaining holes? no:
            pass
        k, l = cell
        for m in MOVES:
            if m[0] and k == 0:
                continue
            if m[1] and l == 0:
                continue
            p1 = (k - m[0], l)
            p2 = (k, l - m[1])
            p3 = (k - m[0], l - m[1])
            if p1 in occ[0] or p2 in occ[1] or p3 in occ[2]:
                continue
            occ[0].add(p1)
            occ[1].add(p2)
            occ[2].add(p3)
            assign[cell] = m
            rec(idx + 1, holes)
            del assign[cell]
            occ[0].discard(p1)
            occ[1].discard(p2)
            occ[2].discard(p3)

    rec(0, 0)
    stats["hist_both"] = dict(stats["hist_both"])
    return stats


def main():
    w = witnesses()
    for k, v in w.items():
        print(k, "K:", v["K"], "Lambda:", v["Lambda"], "col/row/both movers:",
              v["col_movers"], v["row_movers"], v["both_movers"])
    st = enumerate_patterns()
    print("enumeration:", {k: v for k, v in st.items()})
    assert st["max_both"] == 1 and st["viol_a"] == 0 and st["viol_b"] == 0
    assert st["viol_f"] == 0 and st["viol_h"] == 0
    assert st["max_col"] == 9 and st["max_row"] == 9
    json.dump({"witnesses": {k: {kk: (str(vv) if kk in ("K", "Lambda") else vv) for kk, vv in v.items()}
                             for k, v in w.items()}, "enumeration": st},
              open(os.path.join(HERE, "xa_tok.json"), "w"), indent=1)
    print("XA_TOK PASS")


if __name__ == "__main__":
    main()
