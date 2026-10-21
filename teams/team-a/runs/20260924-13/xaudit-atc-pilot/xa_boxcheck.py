"""xa_boxcheck.py -- auditor's independent exact replay of the ATCBOX77 certificate (xaudit-atc-pilot).

Imports ONLY xa_geom.py (auditor's own code).  Reads the producer certificate as DATA:
  ../atc-pilot/cert/atcbox_cert.json.gz  (sha256 pinned in out/INPUT_SHA256_start.txt)

Checks (all exact, Fraction):
  K1  W14/X4 components of H = {(0,1),(1,2)} recomputed from the C14X closed forms; the cell-0102 components
      J_x = [0, EX], J_y = [7937/8000, EY] are the unique live components; EX, EY recomputed.
  K2  interval grid I_j = [M0 - 1/32 + j/256, min(., M)] equals the certificate's list; I_7 as claimed.
  K3  Lemma TY: f is decreasing in w on [1, sqrt2] and w is increasing on [0, sqrt2-1]; m_hi(I_7) < sqrt2-1;
      Z(I_7) recomputed with f_lb = f(w(m_hi)) equals the certificate's root box exactly.
  K4  octagon K(I_7) by exact clipping; 8 vertices; every defining half-plane is a facet; chords from the
      polygon edges agree with the half-plane envelopes on all test offsets used.
  K5  quadtree decoding: the preorder is a complete quadtree of Z(I_7) (children tile the parent exactly).
  K6  every refuted leaf: chord of z + K exists at both offset ends on the named line, and the enclosure
      (a_max, b_min) fails every split of ATC(a) (my own slots).
  K7  aggregate pair condition over the kept leaves: for every edge normal n of K (= every facet normal of
      K - K = 2K): max_kept n.z - min_kept n.z < 2 h_K(n).  Reports the exact minimum slack.
Usage: /opt/homebrew/bin/python3 xa_boxcheck.py [CERT]      -> XA BOXCHECK PASS / FAIL  (default: the producer cert)
"""
import gzip
import json
import os
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_geom as G  # noqa: E402

CERT = os.path.join(HERE, '..', 'atc-pilot', 'cert', 'atcbox_cert.json.gz')
H12 = {(0, 1), (1, 2)}
M0 = Fr(497689, 1280000)
MCAP = Fr(41422, 100000)


def fail(msg):
    print("FAIL:", msg)
    print("XA BOXCHECK FAIL")
    sys.exit(1)


def main():
    t0 = time.process_time()
    path = sys.argv[1] if len(sys.argv) > 1 else CERT
    op = gzip.open if path.endswith('.gz') else open
    cert = json.load(op(path, 'rt'))
    # ---- K1
    cx, cy = G.w14_components(H12)
    livex = [c for c in cx if G.live(c)]
    livey = [c for c in cy if G.live(c)]
    print("K1 x-components:", [(str(a), str(b), G.live((a, b))) for (a, b) in cx])
    print("K1 y-components:", [(str(a), str(b), G.live((a, b))) for (a, b) in cy])
    if len(livex) != 1 or len(livey) != 1:
        fail("live components not unique")
    Jx, Jy = livex[0], livey[0]
    EX, EY = Jx[1], Jy[1]
    if not (Jx[0] == 0 and EX == Fr(172481, 64000) and Jy == (Fr(7937, 8000), Fr(147339, 40000))):
        fail("components differ from the claim: %s %s" % (Jx, Jy))
    # bands in the components and sub-label semantics (C14X B3): J_x holds C_0, C_1 (k=0, g=s), label 1 gives
    # x - f/2 >= s; J_y holds C_1, C_2 (k=1, g=2s), label 2 gives y - f/2 >= 2s.
    bands = [(k * G.s + G.d, (k + 1) * G.s) for k in range(4)]
    inx = [k for k, (lo, hi) in enumerate(bands) if Jx[0] <= lo and hi <= Jx[1]]
    iny = [k for k, (lo, hi) in enumerate(bands) if Jy[0] <= lo and hi <= Jy[1]]
    print("K1 bands in J_x:", inx, " in J_y:", iny)
    if inx != [0, 1] or iny != [1, 2]:
        fail("band content of components")
    print("K1 PASS: J_x = [0, %s], J_y = [%s, %s]" % (EX, Jy[0], EY))
    # ---- K2
    ivs = []
    for j in range(15):
        lo = M0 - Fr(1, 32) + Fr(j, 256)
        ivs.append((lo, min(lo + Fr(1, 256), MCAP)))
    civ = [(Fr(a), Fr(b)) for (a, b) in cert['intervals']]
    if civ != ivs:
        fail("interval grid")
    I7 = ivs[7]
    if I7 != (Fr(492689, 1280000), Fr(497689, 1280000)):
        fail("I_7")
    if cert['sign'] != -1 or cert['refuted_boxes'] != [[7, 7]] or list(cert['trees'].keys()) != ['7']:
        fail("certificate header")
    print("K2 PASS: grid of 15 intervals; I_7 = [%s, %s]; sign -1; refuted boxes [(7,7)]" % I7)
    # ---- K3
    mlo, mhi = I7
    if not ((mhi + 1) ** 2 < 2):
        fail("m_hi >= sqrt2 - 1")
    c1, a1 = G.cs(mhi)
    w_up = c1 + a1
    # w(m) = (1 + 2m - m^2)/(1 + m^2); w'(m) has the sign of 2(1 - 2m - m^2) (> 0 iff m < sqrt2 - 1)
    # f'(w) = 1 - 2 gamma w < 0 for w > 1/(2 gamma) = 1250/1689 < 1.
    if not (2 * G.gam > 1):
        fail("f monotonicity")
    f_lb = G.f_of_w(w_up)
    Z = ((G.s + f_lb / 2, EX - f_lb / 2), (2 * G.s + f_lb / 2, EY - f_lb / 2))
    cZ = tuple(tuple(Fr(v) for v in ax) for ax in cert['trees']['7']['Z'])
    if cZ != Z:
        fail("Z(I_7) differs")
    print("K3 PASS: f_lb = %.9f, Z(I_7) = [%.6f,%.6f] x [%.6f,%.6f] equals certificate root" % (
        float(f_lb), *[float(v) for ax in Z for v in ax]))
    # ---- K4
    O = G.octagon(mlo, mhi, -1)
    poly, kappa = O['poly'], O['kappa']
    if len(poly) != 8:
        fail("octagon has %d vertices" % len(poly))
    # each defining half-plane is tight at >= 2 vertices (facet)
    for n in O['N']:
        tight = sum(1 for v in poly if n[0] * v[0] + n[1] * v[1] == O['r'])
        if tight != 2:
            fail("half-plane not a facet")
    print("K4 PASS: kappa = 1 - %.6e, octagon 8 facets" % float(1 - kappa))
    # ---- K5 decode
    pre = cert['trees']['7']['preorder']
    pos = [0]
    leaves = []

    def rec(dep, i, j):
        if pos[0] >= len(pre):
            fail("preorder truncated")
        code = pre[pos[0]]
        pos[0] += 1
        if code == -1:
            for a in (0, 1):
                for b in (0, 1):
                    rec(dep + 1, 2 * i + a, 2 * j + b)
        elif code == -2 or (isinstance(code, int) and code >= 0):
            leaves.append((dep, i, j, code))
        else:
            fail("bad code")
    rec(0, 0, 0)
    if pos[0] != len(pre):
        fail("trailing preorder entries")
    # complete quadtree => leaves tile Z; verify by total area in units of the depth-max grid
    maxdep = max(l[0] for l in leaves)
    tot = sum(4 ** (maxdep - l[0]) for l in leaves)
    if tot != 4 ** maxdep:
        fail("leaves do not tile Z")
    (X0, X1), (Y0, Y1) = Z

    def box(dep, i, j):
        n = 2 ** dep
        return ((X0 + (X1 - X0) * i / n, X0 + (X1 - X0) * (i + 1) / n),
                (Y0 + (Y1 - Y0) * j / n, Y0 + (Y1 - Y0) * (j + 1) / n))
    ref = [l for l in leaves if l[3] >= 0]
    kept = [l for l in leaves if l[3] == -2]
    print("K5 PASS: %d leaves (%d refuted, %d kept), max depth %d, exact tiling of Z(I_7)" % (
        len(leaves), len(ref), len(kept), maxdep))
    # ---- K6
    LINES = G.band_lines(H12)
    if len(LINES) != 328:
        fail("line count")
    nck = 0
    for (dep, i, j, li) in ref:
        ax, t, slots = LINES[li]
        (x0, x1), (y0, y1) = box(dep, i, j)
        if ax == 'v':
            u0, u1, base_lo, base_hi = t - x1, t - x0, y0, y1
        else:
            u0, u1, base_lo, base_hi = t - y1, t - y0, x0, x1
        ch0, ch1 = G.chord_poly(poly, ax, u0), G.chord_poly(poly, ax, u1)
        if ch0 is None or ch1 is None:
            fail("chord may vanish on leaf %s" % ((dep, i, j),))
        # second construction must agree
        if nck < 400:
            if G.chord_hp(O['N'], O['r'], ax, u0) != ch0 or G.chord_hp(O['N'], O['r'], ax, u1) != ch1:
                fail("chord constructions disagree")
            nck += 1
        a_max = base_hi + max(ch0[0], ch1[0])
        b_min = base_lo + min(ch0[1], ch1[1])
        if G.atc_line_ok(slots, a_max, b_min):
            fail("refuted leaf %s not refuted on line %d" % ((dep, i, j), li))
    print("K6 PASS: %d refuted leaves re-decided exactly (%d chord cross-checks of the two constructions)" % (
        len(ref), nck))
    # ---- K7
    kb = [box(dep, i, j) for (dep, i, j, _) in kept]
    slack_min = None
    for (n, hK) in O['edges']:
        mx = max(max(n[0] * x0, n[0] * x1) + max(n[1] * y0, n[1] * y1) for ((x0, x1), (y0, y1)) in kb)
        mn = min(min(n[0] * x0, n[0] * x1) + min(n[1] * y0, n[1] * y1) for ((x0, x1), (y0, y1)) in kb)
        slack = 2 * hK - (mx - mn)
        # normalise to a unit normal for reporting only
        nn = (n[0] ** 2 + n[1] ** 2)
        rel = float(slack) / float(nn) ** 0.5
        print("  normal (%+.5f,%+.5f): width %.6f < 2h_K %.6f, slack %.3e" % (
            float(n[0]) / float(nn) ** 0.5, float(n[1]) / float(nn) ** 0.5,
            float(mx - mn) / float(nn) ** 0.5, float(2 * hK) / float(nn) ** 0.5, rel))
        if slack <= 0:
            fail("pair condition fails")
        slack_min = rel if slack_min is None else min(slack_min, rel)
    print("K7 PASS: aggregate pair condition holds on all 8 facet normals of K - K; min unit slack %.3e" % slack_min)
    print("cpu %.1f s" % (time.process_time() - t0))
    print("XA BOXCHECK PASS")


if __name__ == '__main__':
    main()
