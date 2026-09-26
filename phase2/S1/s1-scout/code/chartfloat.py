"""p2-s1-scout: FLOAT view of chart B' (a1b-chartBprime) for modulus / fibre / Hessian scouting.

Reads the EXACT row data rows_exact_Bprime.json (copied from phase1/A/a1b-chartBprime, sha256 5651ab08...)
and evaluates gradients and Hessians at t0 with mpmath (40 digits) -> float64.  Branches: chart.py
selections (128 raw), grouped into first-order classes by the set of gradient rows.
Everything computed from this module is FLOAT.
"""
import os, sys, json, itertools
import numpy as np
import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
from chart import chart_def, selections, spec_str  # own copy (read-only source a1b)

mp.mp.dps = 40
PT_DESC = [1, 8, 26, 44, 92, 236, 268, 60, 190, -116, -360, -380, -20, 132, 68, 20, -7, -4, -2]


def _t0():
    d = json.load(open(os.path.join(HERE, "e1_exact.json")))
    t = mp.mpf(d["t0_float"])          # 38 correct digits (exact isolating interval is ~1e-42 wide)
    f = lambda t: sum(c * t ** (18 - k) for k, c in enumerate(PT_DESC))
    assert abs(f(t)) < mp.mpf(10) ** -30
    return t


T0 = _t0()


def kval(coeffs):
    from fractions import Fraction
    v = mp.mpf(0)
    for c in reversed(coeffs):
        f = Fraction(c)
        v = v * T0 + mp.mpf(f.numerator) / f.denominator
    return float(v)


CH = chart_def("Bp")
VAR = ["%d:%s" % (i, c) for (i, c) in CH["var"]]
VIDX = {v: k for k, v in enumerate(VAR)}
NV = len(VAR)
ROWS = json.load(open(os.path.join(HERE, "rows_exact_Bprime.json")))["rows"]

GRAD, DL, HESS = {}, {}, {}
for rid, r in ROWS.items():
    g = np.zeros(NV)
    for k, c in r["grad"].items():
        g[VIDX[k]] = kval(c)
    GRAD[rid] = g
    DL[rid] = float(r["dL"])
    H = np.zeros((NV, NV))
    for k, c in r["hess"].items():
        a, b = k.split("|")
        v = kval(c)
        H[VIDX[a], VIDX[b]] = v
        H[VIDX[b], VIDX[a]] = v
    HESS[rid] = H

BRANCHES = []  # (sel, [row ids])
for sel, rows in selections(CH):
    BRANCHES.append((sel, [spec_str(r) for r in rows]))

# first-order classes: key = frozenset of rounded gradient rows
CLASSES = {}
for bi, (sel, rids) in enumerate(BRANCHES):
    key = tuple(sorted(tuple(np.round(np.append(GRAD[r], DL[r]), 12)) for r in rids))
    CLASSES.setdefault(key, []).append(bi)
CLASS_LIST = list(CLASSES.values())  # list of lists of raw branch indices


def branch_matrix(bi):
    sel, rids = BRANCHES[bi]
    A = np.array([GRAD[r] for r in rids])
    aL = np.array([DL[r] for r in rids])
    return A, aL, rids


def name(j, s=None):
    v = VAR[j]
    sq, c = v.split(":")
    c = {"x": "x", "y": "y", "t": "t"}[c]
    return "%s%s%s" % (c, sq, "" if s is None else ("+" if s > 0 else "-"))


def load_hess_bounds(fn):
    """a2 hess_bounds_<r>.json -> dict row -> symmetric abs-bound matrix Kmat (diag: positive part bound)"""
    from fractions import Fraction
    d = json.load(open(fn))
    out = {}
    for rid, r in d["rows"].items():
        M = np.zeros((NV, NV))
        for a, b, val in r["entries"]:
            v = float(Fraction(val))
            ia, ib = VIDX[a], VIDX[b]
            M[ia, ib] = v
            M[ib, ia] = v
        out[rid] = M
    return out, float(Fraction(d["K_max"]))


if __name__ == "__main__":
    print("t0 =", T0)
    print("vars", NV, "rows", len(ROWS), "raw branches", len(BRANCHES), "first-order classes", len(CLASS_LIST))
    A, aL, rids = branch_matrix(0)
    print("rows per branch", len(rids), "rank", np.linalg.matrix_rank(A))
