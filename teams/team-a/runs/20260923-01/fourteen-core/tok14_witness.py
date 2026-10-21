"""Exact witness: fourteen near-axis cores whose two missing-cell index
multisets K(a) and Lambda(b) are BOTH non-constant (TKPG's 'one missing index
is constant' fails for fourteen cores).

Fourteen axis-parallel unit squares (tilt 0 <= 1/64) inside [0,4]^2 subset
[0,V]^2, pairwise interior-disjoint.  Each carries its centred open core of
side s = 3937/4000.  For every generic phase interval the script computes
the probe index of every core exactly, the column/row counts, the sorted
missing indices (kappa1<=kappa2), (lambda1<=lambda2), and the two empty
cells, and checks distinctness of occupied cells at every generic (a,b).

Replay:  /opt/homebrew/bin/python3 tok14_witness.py
Expected last line:  TOK14_WITNESS PASS
"""
import json
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c14common import V, S, D_, IOTA  # noqa: E402

# (left x, bottom y) of axis-parallel unit squares [X,X+1]x[Y,Y+1]
SQUARES = [
    ("X", F(4, 5), F(0)),      # row 0, slides from column 1 to column 0
    ("r0c2", F(2), F(0)),
    ("r0c3", F(3), F(0)),
    ("r1c0", F(0), F(1)), ("r1c1", F(1), F(1)), ("r1c2", F(2), F(1)), ("r1c3", F(3), F(1)),
    ("r2c0", F(0), F(2)), ("r2c1", F(1), F(2)), ("r2c2", F(2), F(2)),
    ("r3c0", F(0), F(3)), ("r3c1", F(1), F(3)), ("r3c2", F(2), F(3)),
    ("Y", F(3), F(14, 5)),     # column 3, slides from row 3 to row 2
]


def open_overlap(a0, a1, b0, b1):
    return max(a0, b0) < min(a1, b1)


def index_at(p, phase):
    """Unique k in {0..3} with p < phase + k s < p + s (phase generic)."""
    ks = [k for k in range(4) if p < phase + k * S < p + S]
    assert len(ks) == 1, (p, phase, ks)
    return ks[0]


def generic_reps(ps):
    """Breakpoints of all probe indices on I=(d,s) and one representative
    (midpoint) per open generic interval."""
    bps = {D_, S}
    for p in ps:
        for k in range(4):
            for e in (p, p + S):
                a = e - k * S
                if D_ < a < S:
                    bps.add(a)
    bps = sorted(bps)
    return [((bps[i], bps[i + 1]), (bps[i] + bps[i + 1]) / 2) for i in range(len(bps) - 1)]


def main():
    n = len(SQUARES)
    assert n == 14
    # containment and pairwise interior-disjointness (axis-parallel boxes)
    for name, X, Y in SQUARES:
        assert 0 <= X and X + 1 <= V and 0 <= Y and Y + 1 <= V, name
    for i in range(n):
        for j in range(i + 1, n):
            _, X1, Y1 = SQUARES[i]
            _, X2, Y2 = SQUARES[j]
            assert not (open_overlap(X1, X1 + 1, X2, X2 + 1) and open_overlap(Y1, Y1 + 1, Y2, Y2 + 1)), (i, j)
    # cores: centred open squares of side s (inside the unit square since s<1)
    P = [X + IOTA for _, X, _ in SQUARES]
    Q = [Y + IOTA for _, _, Y in SQUARES]
    A = generic_reps(P)
    B = generic_reps(Q)
    colrec, rowrec = [], []
    Kseq, Lseq = [], []
    for (lo, hi), a in A:
        ks = [index_at(p, a) for p in P]
        cnt = [ks.count(k) for k in range(4)]
        assert max(cnt) <= 4 and sum(cnt) == 14
        miss = sorted(sum([[k] * (4 - cnt[k]) for k in range(4)], []))
        Kseq.append(tuple(miss))
        colrec.append({"a_interval": [str(lo), str(hi)], "counts": cnt, "K": miss})
    for (lo, hi), b in B:
        ls = [index_at(q, b) for q in Q]
        cnt = [ls.count(l) for l in range(4)]
        assert max(cnt) <= 4 and sum(cnt) == 14
        miss = sorted(sum([[l] * (4 - cnt[l]) for l in range(4)], []))
        Lseq.append(tuple(miss))
        rowrec.append({"b_interval": [str(lo), str(hi)], "counts": cnt, "Lambda": miss})
    # monotonicity of sorted missing indices (Theorem T14-TOK(b))
    for seq in (Kseq, Lseq):
        for u, v in zip(seq, seq[1:]):
            assert u[0] <= v[0] and u[1] <= v[1]
    # distinct cells at every generic (a,b), holes
    holes = []
    for (ai, a) in A:
        for (bi, b) in B:
            cells = [(index_at(p, a), index_at(q, b)) for p, q in zip(P, Q)]
            assert len(set(cells)) == 14
            empty = sorted({(k, l) for k in range(4) for l in range(4)} - set(cells))
            holes.append({"a": str(a), "b": str(b), "holes": empty})
    Kvar = len(set(Kseq)) > 1
    Lvar = len(set(Lseq)) > 1
    assert Kvar and Lvar
    out = {
        "claim": "TEAM-A-R02-C14-TOK (negative part): both missing-index multisets non-constant",
        "squares": [{"name": nm, "X": str(X), "Y": str(Y)} for nm, X, Y in SQUARES],
        "columns": colrec,
        "rows": rowrec,
        "holes_at_generic_phases": holes,
        "K_nonconstant": Kvar,
        "Lambda_nonconstant": Lvar,
    }
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "tok14_witness.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    for r in colrec:
        print("a in", r["a_interval"], "counts", r["counts"], "K", r["K"])
    for r in rowrec:
        print("b in", r["b_interval"], "counts", r["counts"], "Lambda", r["Lambda"])
    print("distinct hole patterns:", sorted({tuple(map(tuple, h["holes"])) for h in holes}))
    print("TOK14_WITNESS PASS")


if __name__ == "__main__":
    main()
