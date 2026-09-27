# common.py -- g9-charge-bundles: constants, interval chain, orientation classes, cell tilings.
import math
from fractions import Fraction as Fr

T_U = Fr(4675530093604551, 10 ** 15)          # >= U (same rational as S8/g8)
T_U2 = T_U - Fr(2, 1000)                        # U - 0.002 (rounded up)
D_SITES = 2 * 10 ** 15                          # site denominator: T*D even integer for both targets
EPS = Fr(1, 10 ** 11)
TOP = Fr(207107, 500000)                        # chain end > tan(pi/8)
NINT = 2048

# orientation classes (unsigned tilt in degrees, fundamental sector [0,45]); closed ranges
CLASSES = [('t00_05', 0.0, 5.0), ('t05_20', 5.0, 20.0), ('t20_34', 20.0, 34.0), ('t34_45', 34.0, 45.0)]


def trig(u):
    return (1 - u * u) / (1 + u * u), 2 * u / (1 + u * u)


def chain(n=NINT, top=TOP, eps=EPS, A=Fr(1)):
    """uniform half-angle chain [0, top] in n pieces (Kleddamag convention); B = (A-eps)/gmax; envelope inset r."""
    rows = []
    for i in range(n):
        a = top * i / n
        b = top * (i + 1) / n
        t = (a + b) / 2
        ct, st = trig(t)
        g = []
        for u in (a, b):
            cu, su = trig(u)
            dot = ct * cu + st * su
            cr = abs(ct * su - st * cu)
            assert dot > 0 and dot >= cr
            g.append(dot + cr)
        gmax = max(g)
        B = (A - eps) / gmax
        assert A - B * gmax > 0
        r = A * min(sum(trig(a)), sum(trig(b))) / 2
        rows.append(dict(idx=i, a=a, b=b, t=t, B=B, r=r, theta=2 * math.atan(float(t)),
                         lo_deg=math.degrees(2 * math.atan(float(a))), hi_deg=math.degrees(2 * math.atan(float(b)))))
    assert rows[-1]['b'] ** 2 + 2 * rows[-1]['b'] - 1 > 0
    return rows


def class_of_intervals(rows):
    """for each class: list of interval indices whose closed orientation range meets the class range."""
    out = []
    for (name, lo, hi) in CLASSES:
        out.append([r['idx'] for r in rows if r['hi_deg'] >= lo and r['lo_deg'] <= hi])
    return out


def classes_of_interval(row):
    return [c for c, (name, lo, hi) in enumerate(CLASSES) if row['hi_deg'] >= lo and row['lo_deg'] <= hi]


def edges(T, n):
    T = Fr(T)
    return [Fr(1, 2) + (T - 1) * Fr(k, n) for k in range(n + 1)]


def quadrant_cells(n):
    """lower-left quadrant cells (i,j), i,j < n/2 (n even); every cell is a C4 image of exactly one."""
    assert n % 2 == 0
    return [(i, j) for j in range(n // 2) for i in range(n // 2)]


def c4_rep(i, j, n):
    """quadrant representative of cell (i,j) under the C4 rotation (i,j) -> (n-1-j, i)."""
    c = (i, j)
    for _ in range(4):
        if c[0] < n // 2 and c[1] < n // 2:
            return c
        c = (n - 1 - c[1], c[0])
    raise AssertionError


def cell_of_point(x, y, T, n):
    """(i,j) of a point in [1/2, T-1/2]^2 (float), clamped."""
    h = (float(T) - 1) / n
    i = min(n - 1, max(0, int((x - 0.5) // h)))
    j = min(n - 1, max(0, int((y - 0.5) // h)))
    return i, j
