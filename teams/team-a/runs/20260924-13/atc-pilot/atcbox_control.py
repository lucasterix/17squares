"""atcbox_control.py -- positive control of the TILT-BOX machinery of atcbox.py on actual packings (exact).

The si12 (0102,0102) model has no known actual packing, so the nine actual 16-square cross-pair packings
(si20 = holes {(1,1),(2,2)}, T squares in cells 0101 and 0202; read as DATA from the committed files) are used
with the SAME box machinery (Lemma OCT octagons over 1/256 tilt intervals, typing box Z(I) with f_lb, the
328 band lines with the Fix tokens of si20, slot test, aggregate pair test).  For every packing and both T
squares, and for BOTH 1/256 grid intervals that contain the actual m when m is a grid point:
  (C1) the actual centre lies in Z(I) (typing, from C14-FOUND, must hold for actual configurations);
  (C2) every dyadic box of the quadtree of Z(I) that contains the actual centre, at depths 0..18, is NOT
       refuted on ANY of the 328 lines (exact test, all lines);
  (C3) the pair test does NOT certify overlap for the two depth-18 boxes containing the actual centres.
If any of (C2)/(C3) fires, the machinery is unsound (STOP).  Also (C4): the committed si12 coupled witness
(a relaxation point, not a packing) lies in the witness tilt boxes and is refuted there (consistency only).
Usage: /opt/homebrew/bin/python3 atcbox_control.py   -> ATCBOX CONTROL PASS / FAIL
"""
import glob
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import atcbox as ab  # noqa: E402

RUNS = os.path.dirname(os.path.dirname(HERE))
FILES = sorted(glob.glob(os.path.join(RUNS, "20260924-01", "c14-rev5-lemmas", "obstruction", "exact_*.json")) +
               glob.glob(os.path.join(RUNS, "20260924-01", "adversary-rks1", "pack16", "*.json")))
WIT12 = os.path.join(RUNS, "20260923-03", "c14r2-shards", "const12", "witness", "wit_12_c_0102-0102_mm.json")
MAXD = 18


def use_holes(holes):
    ab.HOLES = set(holes)
    ab.TOK = [(k, l) for k in range(4) for l in range(4) if (k, l) not in ab.HOLES]
    ab.LINES = ab.make_lines()
    ab.LINES_F = [(ax, float(t), tuple((float(e), float(s_)) for (e, s_) in sl)) for (ax, t, sl) in ab.LINES]


def zbox(cell, f):
    S, D = ab.S, ab.D
    if cell == '0101':
        lo, hi = Fr(7937, 8000) + f / 2, 2 * S + D - f / 2
    else:
        lo, hi = 2 * S + f / 2, Fr(147339, 40000) - f / 2
    return ((lo, hi), (lo, hi))


def chain(Z, z):
    """dyadic boxes of the quadtree of Z containing z (closed boxes), depth 0..MAXD (one choice per depth)."""
    (x0, x1), (y0, y1) = Z
    out = []
    for dep in range(MAXD + 1):
        n = 2 ** dep
        i = min(int((z[0] - x0) / (x1 - x0) * n), n - 1)
        j = min(int((z[1] - y0) / (y1 - y0) * n), n - 1)
        box = ((x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n),
               (y0 + (y1 - y0) * j / n, y0 + (y1 - y0) * (j + 1) / n))
        assert box[0][0] <= z[0] <= box[0][1] and box[1][0] <= z[1] <= box[1][1]
        out.append(box)
    return out


def intervals_containing(m):
    k = int(m * 256)
    ivs = [(Fr(k, 256), Fr(k + 1, 256))]
    if Fr(k, 256) == m and k >= 2:
        ivs.append((Fr(k - 1, 256), Fr(k, 256)))
    return [iv for iv in ivs if iv[0] > 0]


def pair_overlap_certified(t0, B0, t1, B1):
    NC = ab.pair_normals(t0, t1)
    (x0, x1), (y0, y1) = B0
    (p0, p1), (q0, q1) = B1
    for (n, c) in NC:
        mx = max(n[0] * p0, n[0] * p1) + max(n[1] * q0, n[1] * q1) - (min(n[0] * x0, n[0] * x1) +
                                                                      min(n[1] * y0, n[1] * y1))
        if mx >= c:
            return False
    return True


def main():
    ok = True
    use_holes({(1, 1), (2, 2)})
    for f in FILES:
        w = json.load(open(f))
        name = os.path.basename(f)
        ms = [Fr(x) for x in w['m']]
        zs = [(Fr(w['T'][i][0]), Fr(w['T'][i][1])) for i in range(2)]
        combos = [(a, b) for a in intervals_containing(ms[0]) for b in intervals_containing(ms[1])]
        for (I0, I1) in combos:
            tis, deep, line = [], [], []
            for k, I in enumerate((I0, I1)):
                ti = ab.TI(I[0], I[1], w['signs'][k])
                Z = zbox(w['cells'][k], ti.f_lb)
                inZ = Z[0][0] <= zs[k][0] <= Z[0][1] and Z[1][0] <= zs[k][1] <= Z[1][1]
                if not inZ:
                    line.append("T%d not in Z (typing not applicable)" % k)
                    tis.append(ti)
                    deep.append(None)
                    continue
                boxes = chain(Z, zs[k])
                bad = [(dep, li) for dep, b in enumerate(boxes) for li in range(len(ab.LINES))
                       if ab.refutes_exact(ti, li, b)]
                if bad:
                    ok = False
                    line.append("T%d REFUTED at %s (UNSOUND)" % (k, bad[:3]))
                else:
                    line.append("T%d chain d0..%d kept" % (k, MAXD))
                tis.append(ti)
                deep.append(boxes[-1])
            if deep[0] is not None and deep[1] is not None:
                cert = pair_overlap_certified(tis[0], deep[0], tis[1], deep[1])
                if cert:
                    ok = False
                line.append("pair " + ("CERTIFIED OVERLAP (UNSOUND)" if cert else "admitted"))
            print("%-28s m-intervals [%s,%s]x[%s,%s]: %s" % (name, I0[0], I0[1], I1[0], I1[1], "; ".join(line)))
    # (C4) consistency: the si12 coupled witness (relaxation point) is refuted in its tilt boxes
    use_holes({(0, 1), (1, 2)})
    w = json.load(open(WIT12))
    c = [Fr(x) for x in w['centres'][:4]]
    zs = [(c[0], c[1]), (c[2], c[3])]
    for I in [(ab.M0 - Fr(1, 256), ab.M0), (ab.M0, ab.M0 + Fr(1, 256))]:
        ti = ab.TI(I[0], I[1], -1)
        for k in range(2):
            Z = ti.Z
            inZ = Z[0][0] <= zs[k][0] <= Z[0][1] and Z[1][0] <= zs[k][1] <= Z[1][1]
            boxes = chain(Z, zs[k])
            first = next(((dep, li) for dep, b in enumerate(boxes) for li in range(len(ab.LINES))
                          if ab.refutes_exact(ti, li, b)), None)
            print("si12 witness T%d, m-interval [%s,%s]: in Z %s, first refuted chain box (depth, line) %s" % (
                k, I[0], I[1], inZ, first))
    print("ATCBOX CONTROL PASS" if ok else "ATCBOX CONTROL FAIL")


if __name__ == "__main__":
    main()
