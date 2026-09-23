"""c14x_common.py -- exact constants and helpers for worker c14-struct-decide
(family A-14, Team A run 20260923-01, wave 3).

Own code; nothing is imported from other workers.  All certificate arithmetic
uses fractions.Fraction.  Functions whose names start with flt_ use floats and
are for labelled discovery only.
"""
from fractions import Fraction as F
from itertools import combinations

V = F(11689, 2500)            # container side (V > U)
S = F(3937, 4000)             # core side s
D = V - 4 * S                 # d = 3693/5000
GAMMA = V - 4                 # gamma = 1689/2500
H = S - D                     # band length h
DD = S + D                    # D = s + d
IOTA = (1 - S) / 2            # iota = 63/8000
SIGMA0 = 1 - D / 64           # W2 separation constant
DELTA0 = SIGMA0 - S           # 1347/320000

assert D == F(3693, 5000) and GAMMA == F(1689, 2500)
assert IOTA == F(63, 8000) and DELTA0 == F(1347, 320000)
assert 0 < D < S < 1 and 4 * S < V < 5 * S and DELTA0 > 0

# sqrt2 enclosure (checked by squaring)
SQ2_LO = F(141421356, 10 ** 8)
SQ2_HI = F(141421357, 10 ** 8)
assert SQ2_LO ** 2 < 2 < SQ2_HI ** 2
# eps = sqrt2 - gamma - d > 0
EPS_LO = SQ2_LO - GAMMA - D
assert EPS_LO > 0


def band(k):
    """open column/row band C_k = (ks+d, (k+1)s)"""
    return (k * S + D, (k + 1) * S)


def gap(k):
    """closed gap G_k = [ks, ks+d], k = 0..4 (G_4 = [4s, V])"""
    return (k * S, k * S + D)


CELLS = [(k, l) for k in range(4) for l in range(4)]


def sym_ops():
    """the 8 symmetries of the 4x4 grid induced by the symmetries of [0,V]^2:
    x -> V-x maps band C_k to C_{3-k}; transpose swaps k and l."""
    ops = []
    for tr in (False, True):
        for fx in (False, True):
            for fy in (False, True):
                def op(c, tr=tr, fx=fx, fy=fy):
                    k, l = c
                    if fx:
                        k = 3 - k
                    if fy:
                        l = 3 - l
                    if tr:
                        k, l = l, k
                    return (k, l)
                ops.append(op)
    return ops


def hole_orbits():
    """orbit representatives (lexicographically minimal) of 2-subsets of cells."""
    ops = sym_ops()
    seen = {}
    for pair in combinations(CELLS, 2):
        img = [tuple(sorted(op(c) for c in pair)) for op in ops]
        rep = min(img)
        seen.setdefault(rep, set()).add(tuple(sorted(pair)))
    return sorted(seen.items())


def check_band_reflection():
    """x -> V - x maps C_k onto C_{3-k} and G_k onto G_{4-k} (exact)."""
    for k in range(4):
        a, b = band(k)
        a2, b2 = band(3 - k)
        assert (V - b, V - a) == (a2, b2)
    for k in range(5):
        a, b = gap(k)
        a2, b2 = gap(4 - k)
        assert (V - b, V - a) == (a2, b2)
    return True


if __name__ == "__main__":
    check_band_reflection()
    orb = hole_orbits()
    print("orbits of hole pairs:", len(orb))
    for rep, members in orb:
        print(rep, len(members))
