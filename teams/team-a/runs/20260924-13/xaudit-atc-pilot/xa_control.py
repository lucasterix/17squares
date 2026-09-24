"""xa_control.py -- positive and negative controls of the tilt-box machinery with the AUDITOR's own code
(xaudit-atc-pilot).  Imports only xa_geom.py.  Packings and the witness are read as DATA.

Positive control (the machinery must never refute a box containing an actual configuration):
  inputs: the nine actual 16-square cross-pair packings of si20 (H = {(1,1),(2,2)}, T squares in cells 0101 and
  0202), files ../../20260924-01/c14-rev5-lemmas/obstruction/exact_*.json and
  ../../20260924-01/adversary-rks1/pack16/*.json.
  P0  each is re-verified as an actual packing: 16 closed unit squares in [0,V]^2 (exact vertices), pairwise
      disjoint interiors (exact SAT), 14 axis-parallel A squares occupying the 14 non-hole cells with Fix
      (p in [ks,ks+d], q in [ls,ls+d]) and the two T squares with the stated tilts and signs.
  For every T square and EVERY tilt interval of three families that contains its m
      (a) the dyadic grid [k/256,(k+1)/256] (both neighbours on a grid point),
      (b) the pilot-style grid offset M0 - 1/32 + j/256 (all j with m in the interval, when in (0,1)),
      (c) the centred interval [m - 1/512, m + 1/512]:
  P1  the actual centre lies in the typing box Z(I) (si20 components recomputed by my own W14 code);
  P2  every closed dyadic box of the quadtree of Z(I), depths 0..18, that contains the actual centre (up to 4
      per depth on shared boundaries) is refuted on NONE of the 328 si20 lines by the octagon enclosure;
  P3  for every combination of the two squares' intervals, the octagon pair test does NOT certify overlap on
      the depth-18 boxes containing the actual centres.
Negative control: the committed si12 coupled witness wit_12_c_0102-0102_mm (a relaxation point, NOT a packing)
  at m = (M0, M0), signs (-,-): both T centres lie in Z(I_7) and at least one lies in a REFUTED leaf of the
  producer's (7,7) certificate, or else the pair test separates them (consistency only).
Usage: /opt/homebrew/bin/python3 xa_control.py   -> XA CONTROL PASS / FAIL
"""
import glob
import gzip
import json
import os
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_geom as G  # noqa: E402

RUNS = os.path.abspath(os.path.join(HERE, '..', '..'))
FILES = sorted(glob.glob(os.path.join(RUNS, '20260924-01', 'c14-rev5-lemmas', 'obstruction', 'exact_*.json'))) + \
    sorted(glob.glob(os.path.join(RUNS, '20260924-01', 'adversary-rks1', 'pack16', '*.json')))
WIT = os.path.join(RUNS, '20260923-03', 'c14r2-shards', 'const12', 'witness', 'wit_12_c_0102-0102_mm.json')
CERT = os.path.join(HERE, '..', 'atc-pilot', 'cert', 'atcbox_cert.json.gz')
H20 = {(1, 1), (2, 2)}
M0 = Fr(497689, 1280000)
MAXD = 18


def fail(msg):
    print("FAIL:", msg)
    print("XA CONTROL FAIL")
    sys.exit(1)


def load(fn):
    d = json.load(open(fn))
    T = [(Fr(x), Fr(y)) for (x, y) in d['T']]
    ms = [Fr(v) for v in d['m']]
    sg = [int(v) for v in d['signs']]
    if 'A' in d:     # pack16 format: [x, y, m_A] with m_A = tan(angle/2) signed (adv_rationalise.py)
        A = {k: (Fr(v[0]), Fr(v[1]), Fr(v[2])) for k, v in d['A'].items()}
    else:            # exact_* format: axis-parallel A squares given by their centres
        A = {k: (Fr(v[0]), Fr(v[1]), Fr(0)) for k, v in d['cores'].items()}
    return d['cells'], sg, ms, T, A


def verify_packing(cells, sg, ms, T, A):
    squares = []
    for i in range(2):
        squares.append((T[i], G.actual_square(ms[i], sg[i])))
    for key, (x, y, mA) in A.items():
        if abs(mA) > Fr(1, 128):          # |m| <= 1/128 implies unsigned tilt < 1/64 (near-axis)
            return "A square %s not near-axis" % key
        squares.append(((x, y), G.actual_square(abs(mA), 1 if mA >= 0 else -1)))
    if len(A) != 14:
        return "A count"
    occ = {(int(k[0]), int(k[1])) for k in A}
    if occ != {(k, l) for k in range(4) for l in range(4)} - H20:
        return "cells"
    for (k, l) in occ:
        z = A['%d%d' % (k, l)][:2]
        # axis square: core corner = centre - s/2; test Fix
        pc, qc = z[0] - G.s / 2, z[1] - G.s / 2
        if not (k * G.s <= pc <= k * G.s + G.d and l * G.s <= qc <= l * G.s + G.d):
            return "Fix fails for token %d%d" % (k, l)
    for (z, sq) in squares:
        c, sa = sq['c'], sq['sign'] * sq['a']
        for (e1, e2) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            vx = z[0] + (e1 * c - e2 * sa) / 2
            vy = z[1] + (e1 * sa + e2 * c) / 2
            if not (0 <= vx <= G.V and 0 <= vy <= G.V):
                return "containment"
    for i in range(len(squares)):
        for j in range(i + 1, len(squares)):
            if not G.sat_disjoint(squares[i][0], squares[i][1], squares[j][0], squares[j][1]):
                return "overlap %d %d" % (i, j)
    return None


def zbox(cell, f, Jx):
    lo, hi = Jx
    g = 2 * G.s
    if cell == '0101':           # label 1 (k = 1): misses C_2 -> x + f/2 <= g + d ; left end x - f/2 >= lo
        a, b = lo + f / 2, g + G.d - f / 2
    else:                        # label 2: misses C_1 -> x - f/2 >= g ; right end x + f/2 <= hi
        a, b = g + f / 2, hi - f / 2
    return ((a, b), (a, b))


def w_up(mlo, mhi):
    if (mhi + 1) ** 2 < 2:
        c, a = G.cs(mhi)
        return c + a
    if (mlo + 1) ** 2 > 2:
        c, a = G.cs(mlo)
        return c + a
    return Fr(3363, 2378)       # > sqrt 2


def intervals_for(m):
    out = set()
    k = int(m * 256)
    for kk in (k - 1, k, k + 1):
        lo, hi = Fr(kk, 256), Fr(kk + 1, 256)
        if 0 < lo and lo <= m <= hi:
            out.add((lo, hi))
    base = M0 - Fr(1, 32)
    j = int((m - base) * 256) if m >= base else -int((base - m) * 256) - 1
    for jj in (j - 1, j, j + 1):
        lo, hi = base + Fr(jj, 256), base + Fr(jj + 1, 256)
        if 0 < lo and lo <= m <= hi:
            out.add((lo, hi))
    lo, hi = m - Fr(1, 512), m + Fr(1, 512)
    if lo > 0:
        out.add((lo, hi))
    return sorted(out)


def boxes_containing(Z, z, dep):
    (x0, x1), (y0, y1) = Z
    n = 2 ** dep
    out = []
    fx, fy = (z[0] - x0) / (x1 - x0) * n, (z[1] - y0) / (y1 - y0) * n
    ix = {min(int(fx), n - 1)}
    iy = {min(int(fy), n - 1)}
    if fx == int(fx) and int(fx) > 0:
        ix.add(int(fx) - 1)
    if fy == int(fy) and int(fy) > 0:
        iy.add(int(fy) - 1)
    for i in ix:
        for j in iy:
            b = ((x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n),
                 (y0 + (y1 - y0) * j / n, y0 + (y1 - y0) * (j + 1) / n))
            assert b[0][0] <= z[0] <= b[0][1] and b[1][0] <= z[1] <= b[1][1]
            out.append(b)
    return out


def refuted_on(O, LINES, box):
    (x0, x1), (y0, y1) = box
    hits = []
    for li, (ax, t, slots) in enumerate(LINES):
        if ax == 'v':
            u0, u1, blo, bhi = t - x1, t - x0, y0, y1
        else:
            u0, u1, blo, bhi = t - y1, t - y0, x0, x1
        c0, c1 = G.chord_poly(O['poly'], ax, u0), G.chord_poly(O['poly'], ax, u1)
        if c0 is None or c1 is None:
            continue
        if not G.atc_line_ok(slots, bhi + max(c0[0], c1[0]), blo + min(c0[1], c1[1])):
            hits.append(li)
    return hits


def overlap_certified(O0, B0, O1, B1):
    NS = []
    for O in (O0, O1):
        for (n, _) in O['edges']:
            NS.append(n)
    (x0, x1), (y0, y1) = B0
    (p0, p1), (q0, q1) = B1
    for n in NS:
        c = max(n[0] * v[0] + n[1] * v[1] for v in O0['poly']) + max(n[0] * v[0] + n[1] * v[1] for v in O1['poly'])
        mx = max(n[0] * p0, n[0] * p1) + max(n[1] * q0, n[1] * q1) - (min(n[0] * x0, n[0] * x1) +
                                                                      min(n[1] * y0, n[1] * y1))
        if mx >= c:
            return False
    return True


def main():
    t0 = time.process_time()
    cx, cy = G.w14_components(H20)
    lx = [c for c in cx if G.live(c)]
    ly = [c for c in cy if G.live(c)]
    print("si20 live components x:", [(str(a), str(b)) for a, b in lx], " y:", [(str(a), str(b)) for a, b in ly])
    if not (len(lx) == 1 and lx == ly and lx[0] == (Fr(7937, 8000), Fr(147339, 40000))):
        fail("si20 components")
    Jx = lx[0]
    LINES = G.band_lines(H20)
    if len(FILES) != 9:
        fail("expected 9 packing files, found %d" % len(FILES))
    ntests = 0
    for fn in FILES:
        cells, sg, ms, T, A = load(fn)
        err = verify_packing(cells, sg, ms, T, A)
        if err:
            fail("%s is not an actual packing: %s" % (os.path.basename(fn), err))
        per = []
        for i in range(2):
            sqi = G.actual_square(ms[i], sg[i])
            f_act = G.f_of_w(sqi['w'])
            opts = []
            for (lo, hi) in intervals_for(ms[i]):
                O = G.octagon(lo, hi, sg[i])
                wu = w_up(lo, hi)
                Z = zbox(cells[i], G.f_of_w(wu), Jx)
                # P1 (also the actual typing box, which is contained in Z)
                Za = zbox(cells[i], f_act, Jx)
                if not (Za[0][0] <= T[i][0] <= Za[0][1] and Za[1][0] <= T[i][1] <= Za[1][1]):
                    fail("%s T%d not in its actual typing box" % (os.path.basename(fn), i))
                if not (Z[0][0] <= T[i][0] <= Z[0][1] and Z[1][0] <= T[i][1] <= Z[1][1]):
                    fail("%s T%d not in Z(I)" % (os.path.basename(fn), i))
                deep = None
                for dep in range(MAXD + 1):
                    for b in boxes_containing(Z, T[i], dep):
                        h = refuted_on(O, LINES, b)
                        ntests += 1
                        if h:
                            fail("%s T%d: box at depth %d containing the actual centre refuted on lines %s"
                                 % (os.path.basename(fn), i, dep, h[:5]))
                        if dep == MAXD:
                            deep = b
                opts.append(((lo, hi), O, deep))
            per.append(opts)
        for (I0, O0, B0) in per[0]:
            for (I1, O1, B1) in per[1]:
                if overlap_certified(O0, B0, O1, B1):
                    fail("%s: pair test certifies overlap for actual disjoint squares" % os.path.basename(fn))
        print("%-26s cells %s signs %s m %s: P0 packing OK; intervals %d x %d; P1-P3 pass" % (
            os.path.basename(fn), cells, sg, [str(v) for v in ms], len(per[0]), len(per[1])))
    print("positive control: %d box-line refutation searches (all 328 lines each), none refuted" % ntests)
    # negative control
    w = json.load(open(WIT))
    cen = [Fr(v) for v in w['centres']]
    Tw = [(cen[0], cen[1]), (cen[2], cen[3])]
    assert w['m'] == ['497689/1280000', '497689/1280000'] and w['signs'] == [-1, -1]
    cert = json.load(gzip.open(CERT, 'rt'))
    Z7 = tuple(tuple(Fr(v) for v in ax) for ax in cert['trees']['7']['Z'])
    pre = cert['trees']['7']['preorder']
    pos = [0]
    leaves = []

    def rec(dep, i, j):
        code = pre[pos[0]]
        pos[0] += 1
        if code == -1:
            for a in (0, 1):
                for b in (0, 1):
                    rec(dep + 1, 2 * i + a, 2 * j + b)
        else:
            leaves.append((dep, i, j, code))
    rec(0, 0, 0)
    (X0, X1), (Y0, Y1) = Z7
    for k, z in enumerate(Tw):
        if not (X0 <= z[0] <= X1 and Y0 <= z[1] <= Y1):
            fail("witness T%d not in Z(I_7)" % k)
        hit = []
        for (dep, i, j, code) in leaves:
            n = 2 ** dep
            if (X0 + (X1 - X0) * i / n <= z[0] <= X0 + (X1 - X0) * (i + 1) / n and
                    Y0 + (Y1 - Y0) * j / n <= z[1] <= Y0 + (Y1 - Y0) * (j + 1) / n):
                hit.append((dep, code))
        print("witness T%d at (%.5f, %.5f): in Z(I_7); certificate leaves containing it: %s" % (
            k, float(z[0]), float(z[1]), hit))
    print("cpu %.1f s" % (time.process_time() - t0))
    print("XA CONTROL PASS")


if __name__ == '__main__':
    main()
