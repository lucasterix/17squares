"""tok13_witness.py -- exact thirteen-core token witnesses (worker thirteen-core, family A-13).

Checks, in exact rational arithmetic, configurations of thirteen axis-parallel
unit squares in [0,4]^2 (a subset of [0,V]^2, V = 11689/2500):

  W13-DIAG  : 12 grid squares [X,X+1]x[Y,Y+1], (X,Y) in {0..3}^2 minus the
              block {0,1}^2, plus M = [3/4,7/4]^2.  The token of M changes BOTH
              its column index and its row index (refutes the thirteen-core
              analogue of C14-TOK (c)); K and Lambda both change.
  W13-SWEEP : row 0 full ([X,X+1]x[0,1], X = 0..3) and, in each row r = 1,2,3,
              the three squares [3/4,7/4], [7/4,11/4], [11/4,15/4] (x) times
              [r,r+1] (y).  K(a) runs {0,0,0} -> {1,1,1} -> {2,2,2} -> {3,3,3}:
              no column is full at every generic phase, K(a1) and K(a2) are
              disjoint, and nine tokens change column.
  W13-XK    : rows 2,3 full; two sliding squares in row 0, two in row 1, and
              one diagonal mover (see build_xk).  K runs {0,0,2} -> ... ->
              {1,3,3} (disjoint supports at the two ends) while Lambda changes
              {0,0,1} -> {0,1,1}: the thirteen-core analogue of C14-TOK (h)
              fails in its K-part, as the enumeration tok13_enum.py predicts.

For each configuration the script verifies, exactly:
  * interiors pairwise disjoint and every square inside [0,4]^2;
  * each core (centred open axis-parallel square of side s = 3937/4000; for a
    tilt-0 unit square every coordinate line through the open core meets the
    open square in an open chord of length 1 >= 1) contains exactly one probe
    a + k s (k = 0..3) at every generic phase (representative point of every
    open interval between breakpoints), likewise for rows;
  * the thirteen cells are distinct at every pair of representative phases;
  * the stated K(a), Lambda(b) sequences and the stated token movements.

This is a configuration of thirteen squares, NOT a packing of seventeen: it
shows which token-level statements fail for thirteen cores.

Replay: /opt/homebrew/bin/python3 tok13_witness.py   -> last line TOK13_WITNESS PASS
"""
import json
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k13 import V, S_CORE as S, D_GAP as d, IOTA  # noqa: E402

I_LO, I_HI = d, S


def sq(x, y):
    return (F(x), F(y))          # lower-left corner of an axis-parallel unit square


def build_diag():
    sqs = [sq(X, Y) for Y in range(4) for X in range(4) if not (X <= 1 and Y <= 1)]
    sqs.append(sq(F(3, 4), F(3, 4)))
    return sqs


def build_sweep():
    sqs = [sq(X, 0) for X in range(4)]
    for r in (1, 2, 3):
        for x0 in (F(3, 4), F(7, 4), F(11, 4)):
            sqs.append(sq(x0, r))
    return sqs


def build_xk():
    """Rows 2 and 3 full grid; row 0: [3/4,7/4]x[0,1], [11/4,15/4]x[0,1];
    row 1: [3/4,7/4]x[1,2], [11/4,15/4]x[1,2]; plus the diagonal mover
    [7/4,11/4]x[3/4,7/4] (core in C_1 x C_0).  Realises the combinatorial pattern
    K {0,0,2} -> {1,3,3} (disjoint supports) with Lambda {0,0,1} -> {0,1,1}."""
    sqs = [sq(X, Y) for Y in (2, 3) for X in range(4)]
    for x0 in (F(3, 4), F(11, 4)):
        sqs.append(sq(x0, 0))
        sqs.append(sq(x0, 1))
    sqs.append(sq(F(7, 4), F(3, 4)))
    return sqs


def disjoint_interiors(A, B):
    (ax, ay), (bx, by) = A, B
    return ax + 1 <= bx or bx + 1 <= ax or ay + 1 <= by or by + 1 <= ay


def core_x(sqr):
    return sqr[0] + IOTA


def core_y(sqr):
    return sqr[1] + IOTA


def reps(lefts):
    """Representative generic phases: midpoints of the open intervals of I cut by breakpoints."""
    bps = set()
    for p in lefts:
        for k in range(4):
            for e in (p, p + S):
                x = e - k * S
                if I_LO < x < I_HI:
                    bps.add(x)
    pts = sorted(bps | {I_LO, I_HI})
    return [(pts[i] + pts[i + 1]) / 2 for i in range(len(pts) - 1)], sorted(bps)


def index(p, a):
    ks = [k for k in range(4) if p < a + k * S < p + S]
    assert len(ks) == 1, (p, a, ks)
    return ks[0]


def analyse(name, sqs):
    n = len(sqs)
    assert n == 13
    for i in range(n):
        assert 0 <= sqs[i][0] and sqs[i][0] + 1 <= 4 and 0 <= sqs[i][1] and sqs[i][1] + 1 <= 4
        for j in range(i + 1, n):
            assert disjoint_interiors(sqs[i], sqs[j]), (name, i, j)
    assert 4 <= V
    px = [core_x(q) for q in sqs]
    py = [core_y(q) for q in sqs]
    ra, bpa = reps(px)
    rb, bpb = reps(py)
    cols = [[index(p, a) for p in px] for a in ra]
    rows = [[index(q, b) for q in py] for b in rb]
    for c in cols:
        for r in rows:
            cells = set(zip(c, r))
            assert len(cells) == 13, (name, "cells not distinct")
    def missing(idx):
        cnt = [idx.count(k) for k in range(4)]
        assert max(cnt) <= 4 and sum(cnt) == 13
        out = []
        for k in range(4):
            out += [k] * (4 - cnt[k])
        return out
    Ks = [missing(c) for c in cols]
    Ls = [missing(r) for r in rows]
    # sorted missing indices nondecreasing (Theorem T13-TOK (a), checked here)
    for seq in (Ks, Ls):
        for i in range(len(seq) - 1):
            assert all(x <= y for x, y in zip(seq[i], seq[i + 1]))
    col_movers = [i for i in range(n) if len({c[i] for c in cols}) > 1]
    row_movers = [i for i in range(n) if len({r[i] for r in rows}) > 1]
    both = sorted(set(col_movers) & set(row_movers))
    return {
        "name": name,
        "phase_breakpoints_a": [str(x) for x in bpa],
        "phase_breakpoints_b": [str(x) for x in bpb],
        "K_sequence": Ks,
        "Lambda_sequence": Ls,
        "column_movers": len(col_movers),
        "row_movers": len(row_movers),
        "both_index_movers": [[str(sqs[i][0]), str(sqs[i][1])] for i in both],
    }


def main():
    out = []
    r = analyse("W13-DIAG", build_diag())
    assert r["K_sequence"] == [[0, 0, 1], [0, 1, 1]]
    assert r["Lambda_sequence"] == [[0, 0, 1], [0, 1, 1]]
    assert r["both_index_movers"] == [["3/4", "3/4"]]
    assert r["phase_breakpoints_a"] == ["6063/8000"] == r["phase_breakpoints_b"]
    out.append(r)
    r = analyse("W13-SWEEP", build_sweep())
    assert r["K_sequence"] == [[0, 0, 0], [1, 1, 1], [2, 2, 2], [3, 3, 3]]
    assert r["Lambda_sequence"] == [[1, 2, 3]]
    assert r["column_movers"] == 9 and r["row_movers"] == 0
    assert set(r["K_sequence"][0]).isdisjoint(r["K_sequence"][-1])
    out.append(r)
    r = analyse("W13-XK", build_xk())
    K1, K2 = r["K_sequence"][0], r["K_sequence"][-1]
    L1, L2 = r["Lambda_sequence"][0], r["Lambda_sequence"][-1]
    assert set(K1).isdisjoint(K2) and L1 != L2
    out.append(r)
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "tok13_witness.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    for r in out:
        print(r["name"], "K:", r["K_sequence"], "Lambda:", r["Lambda_sequence"],
              "col-movers", r["column_movers"], "row-movers", r["row_movers"],
              "both:", r["both_index_movers"])
    print("TOK13_WITNESS PASS")


if __name__ == "__main__":
    main()
