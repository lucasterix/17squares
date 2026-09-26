"""p2-s12c-slide4 CHECKER 1: python-flint arb (256 bits), SUPPORT form of the separating-axis test with first-order
box enclosures, exact rational leaf data, top-down tiling reconstruction (first admissible coordinate).

Usage: check1.py cert.npz NAME          NAME selects a HARD-CODED domain (table DOMAINS); nothing is read from the
certificate except the integer leaves, their root ids, codes and the root list (which is re-derived and compared).
Exit 0 iff: bins file hash ok, roots ok, tiling ok, every leaf decision verified.

Geometry: Q(a, th) = {a + p u + q v : |p|,|q| <= 1/2}, u = (cos th, sin th), v = (-sin th, cos th).
Units: leaf coordinates are integers in units of 2^-20 (x, y, theta).
Stages: S0 (square 2 contains R2), SA (u13 >= c13), SB (u4 >= umin and window) -- see tex/slide4.tex.
"""
import sys, json, time, hashlib, math
import numpy as np
from flint import arb, fmpq, fmpq_poly, ctx
sys.dont_write_bytecode = True
ctx.prec = 256

UNIT = 1 << 20
BIN = 1 << 13
F = lambda p, q=1: fmpq(p, q)
R2Q = (F(1, 2), F(499, 500), F(1, 10), F(9, 10))
DOMAINS = {
    # name: (stage, delta, c13, umin, window(lo,hi) or None)
    "S0_d03": ("S0", F(3, 100), None, None, None),
    "S0_d02": ("S0", F(2, 100), None, None, None),
    "SA_d03_c14": ("SA", F(3, 100), F(-14, 100), None, None),
    "SA_d03_c13": ("SA", F(3, 100), F(-13, 100), None, None),
    "SA_d02_c14": ("SA", F(2, 100), F(-14, 100), None, None),
    "SB_d03_u16_c14_w": ("SB", F(3, 100), F(-14, 100), F(-16, 100), (F(13, 25), F(123, 100))),
    "SB_d03_u15_c14_w": ("SB", F(3, 100), F(-14, 100), F(-15, 100), (F(13, 25), F(123, 100))),
    "SB_d02_u16_c14": ("SB", F(2, 100), F(-14, 100), F(-16, 100), None),
    # negative-control domains (genuinely false, or with a neighbour removed)
    "SA_d03_c12": ("SA", F(3, 100), F(-12, 100), None, None),
    "SB_d03_u12_c14_w": ("SB", F(3, 100), F(-14, 100), F(-12, 100), (F(13, 25), F(123, 100))),
    "SA_d03_c14_noR2": ("SA", F(3, 100), F(-14, 100), None, None),
    "SA_d03_c14_nofloor": ("SA", F(3, 100), F(-14, 100), None, None),
    "SB_d03_u16_c14_w_no13": ("SB", F(3, 100), F(-14, 100), F(-16, 100), (F(13, 25), F(123, 100))),
}
FORBID = {"SA_d03_c14_noR2": {33}, "SA_d03_c14_nofloor": {32},
          "SB_d03_u16_c14_w_no13": {20, 21, 22, 30, 31, 40}}
OBS = {"S0": ([6], None), "SA": ([3, 12, 8], [6, 12, 3]), "SB": ([8, 16, 5, 0, 3], [3, 12, 8])}

# ---------------- E1 enclosures ----------------
E1PATH = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json"
E1SHA = "c83fd451bd23447f7990a1cb3b46c9cd14bf6b2d12665e214d81aed84c773f7b"
BINPATH = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12c-slide4/inputs/final_bins_r0.03_L4.npz"  # copy of s12b-types/data (same SHA-256)
_raw = open(E1PATH, "rb").read()
assert hashlib.sha256(_raw).hexdigest() == E1SHA, "e1_exact.json hash mismatch"
_D = json.loads(_raw)


def _q(s):
    p, _, r = s.partition("/")
    return fmpq(int(p), int(r) if r else 1)


_PT = fmpq_poly(list(reversed([fmpq(int(c)) for c in _D["P_t_desc"]])))
_ta, _tb = _q(_D["t0_isolating_interval"][0]), _q(_D["t0_isolating_interval"][1])
assert _ta < _tb and _PT(_ta) < 0 < _PT(_tb)
T0 = arb((_ta + _tb) / 2, (_tb - _ta) / 2)


def _kval(coeffs):
    r = arb(0)
    for c in reversed([_q(s) for s in coeffs]):
        r = r * T0 + c
    return r


E1 = {}
for rec in _D["squares"]:
    x, y, c, s = (_kval(rec[k]) for k in ("x", "y", "cos", "sin"))
    E1[rec["i"]] = (x, y, arb.atan2(s, c), c, s)
UBx, UBy = E1[8][3], E1[8][4]
assert UBx > 0 and UBy > 0
SQ2 = arb(2).sqrt() / 2
HALF = arb(1) / 2
PI = arb.pi()
HP = PI / 2


def pose(x, y, th):
    return (x, y, th, th.cos(), th.sin())


def NRM(c, s, m):
    if m == 0:
        return c, s
    if m == 1:
        return -s, c
    if m == 2:
        return -c, -s
    return s, -c


def G_up(co, ro, cq, rq, m):
    """upper bound of the support-form separation value of line (o, m) for q over the pose boxes."""
    nx, ny = NRM(co[3], co[4], m)
    dx = cq[0] - co[0]; dy = cq[1] - co[1]
    rx = rq[0] + ro[0]; ry = rq[1] + ro[1]
    D = ((abs(dx) + rx) ** 2 + (abs(dy) + ry) ** 2).sqrt()
    ph = cq[2] - co[2]
    w = (abs(ph.cos()) + abs(ph.sin())) / 2
    return nx * dx + ny * dy + abs(nx) * rx + abs(ny) * ry + ro[2] * D - HALF - w + SQ2 * (rq[2] + ro[2])


def overlap(cA, rA, cB, rB):
    dx = cB[0] - cA[0]; dy = cB[1] - cA[1]
    Dm = ((abs(dx) + rA[0] + rB[0]) ** 2 + (abs(dy) + rA[1] + rB[1]) ** 2).sqrt()
    if Dm < 1:
        return True
    for m in range(4):
        if not (G_up(cA, rA, cB, rB, m) < 0):
            return False
        if not (G_up(cB, rB, cA, rA, m) < 0):
            return False
    return True


def w_endpoints_ok(t0, t1, pred):
    """pred(wlow) must hold for a valid lower bound wlow of w=(|cos|+|sin|)/2 on [t0,t1] (arb endpoints).
    If [t0,t1] certainly contains no multiple of pi/2, w is concave between consecutive minima, so
    min w = min(w(t0), w(t1)) and pred is required at both endpoint enclosures; otherwise the global lower bound 1/2."""
    kk = int(math.floor(float((t0 / HP).mid())))
    none_inside = bool(arb(kk) * HP < t0) and bool(arb(kk + 1) * HP > t1)
    if none_inside:
        w0 = (abs(t0.cos()) + abs(t0.sin())) / 2
        w1 = (abs(t1.cos()) + abs(t1.sin())) / 2
        return pred(w0) and pred(w1)
    return pred(HALF)


class Checker:
    def __init__(self, name):
        self.name = name
        self.stage, self.delta, self.c13, self.umin, self.win = DOMAINS[name]
        rd = arb(self.delta)
        self.core = {}
        for i in range(17):
            x, y, th, _, _ = E1[i]
            self.core[i] = (pose(x, y, th), (rd, rd, rd))
        self.obsX, self.obsY = OBS[self.stage]
        z = np.load(BINPATH)
        self.bins = {k: z["b" + k].astype(np.int64) for k in ("2", "9", "13", "4")}
        self.binset13 = set(map(tuple, self.bins["13"].tolist()))
        b9 = self.bins["9"]
        self.Y9 = [int(b9[:, 0].min()) * 2 * BIN, int(b9[:, 0].max() + 1) * 2 * BIN, int(b9[:, 1].min()) * 2 * BIN,
                   int(b9[:, 1].max() + 1) * 2 * BIN, -UNIT, 5 * UNIT // 8]
        b13 = self.bins["13"]
        self.Y13 = [int(b13[:, 0].min()) * BIN, int(b13[:, 0].max() + 1) * BIN, int(b13[:, 1].min()) * BIN,
                    int(b13[:, 1].max() + 1) * BIN, -UNIT, 5 * UNIT // 8]

    @staticmethod
    def binbox(b):
        i, j, k = (int(v) for v in b)
        return [i * BIN, (i + 1) * BIN, j * BIN, (j + 1) * BIN, (k - 128) * BIN, (k - 127) * BIN]

    @staticmethod
    def cr(bx):
        cen = [arb(fmpq(bx[2 * d] + bx[2 * d + 1], 2 * UNIT)) for d in range(3)]
        rad = [arb(fmpq(bx[2 * d + 1] - bx[2 * d], 2 * UNIT)) for d in range(3)]
        return pose(*cen), tuple(rad)

    def ulo(self, bx, ref):
        """exact lower bound of uB.(a - a_ref^E1) over the box (uB > 0 componentwise)."""
        return UBx * (arb(fmpq(bx[0], UNIT)) - E1[ref][0]) + UBy * (arb(fmpq(bx[2], UNIT)) - E1[ref][1])

    def uhi(self, bx, ref):
        return UBx * (arb(fmpq(bx[1], UNIT)) - E1[ref][0]) + UBy * (arb(fmpq(bx[3], UNIT)) - E1[ref][1])

    def in_window(self, bx):
        t0 = arb(fmpq(bx[4], UNIT)); t1 = arb(fmpq(bx[5], UNIT))
        lo, hi = self.win
        # representative theta + pi/2 in [lo, hi] for all theta in [t0,t1]  (t0 >= -1 so t0 + pi/2 > lo = 13/25)
        c1 = bool(t1 + HP <= arb(hi)) and bool(t0 + HP >= arb(lo))
        c2 = bool(t0 >= arb(lo)) and bool(t1 <= arb(hi))
        return c1 or c2

    def good_bin(self, bx):
        if self.stage == "SA":
            return bool(self.ulo(bx, 3) >= arb(self.c13))
        if self.stage == "SB":
            ok = bool(self.ulo(bx, 8) >= arb(self.umin))
            if self.win is not None:
                ok = ok and self.in_window(bx)
            return ok
        return False

    def roots_ok(self, roots):
        """roots must be bins of X and must contain every bin of X that is not certainly good."""
        lab = {"S0": "2", "SA": "13", "SB": "4"}[self.stage]
        allb = [self.binbox(b) for b in self.bins[lab]]
        rs = set(map(tuple, roots.tolist()))
        bs = set(map(tuple, allb))
        if not rs <= bs:
            return False, "root not a bin"
        need = 0
        for bx in allb:
            if tuple(bx) in rs:
                continue
            if not self.good_bin(bx):
                return False, "bin %s neither root nor certainly good" % (bx,)
            need += 1
        return True, "roots %d, certainly-good non-root bins %d" % (len(rs), need)

    def verify(self, X, Y, code):
        st = self.stage
        if code in FORBID.get(self.name, ()):
            return False
        cX, rX = self.cr(X)
        if st == "S0":
            if code == 1:
                return self.r2_inside(cX, rX)
            if code == 3:
                t0 = cX[2] - rX[2]; t1 = cX[2] + rX[2]
                xh = cX[0] + rX[0]; yh = cX[1] + rX[1]
                return w_endpoints_ok(t0, t1, lambda w: bool(xh - w < 0)) or w_endpoints_ok(t0, t1, lambda w: bool(yh - w < 0))
            if code == 10:
                c, r = self.core[6]
                return overlap(cX, rX, c, r)
            return False
        if code == 1:
            if st == "SA":
                return bool(self.ulo(X, 3) >= arb(self.c13))
            ok = bool(self.ulo(X, 8) >= arb(self.umin))
            if self.win is not None:
                ok = ok and self.in_window(X)
            return ok
        if 10 <= code < 10 + len(self.obsX):
            c, r = self.core[self.obsX[code - 10]]
            return overlap(cX, rX, c, r)
        cY, rY = self.cr(Y)
        if 20 <= code < 20 + len(self.obsY):
            c, r = self.core[self.obsY[code - 20]]
            return overlap(cY, rY, c, r)
        if code == 40:
            return overlap(cX, rX, cY, rY)
        if st == "SA":
            if code == 32:
                t0 = cY[2] - rY[2]; t1 = cY[2] + rY[2]
                yh = cY[1] + rY[1]
                return w_endpoints_ok(t0, t1, lambda w: bool(yh - w < 0))
            if code == 33:
                return self.r2_overlap(cY, rY)
            return False
        if st == "SB":
            if code == 31:
                return bool(self.uhi(Y, 3) < arb(self.c13))
            if code == 30:
                return self.outside13(Y)
            return False
        return False

    def outside13(self, Y):
        i0 = -((-Y[0]) // BIN) - 1; i1 = Y[1] // BIN
        j0 = -((-Y[2]) // BIN) - 1; j1 = Y[3] // BIN
        k0 = -((-Y[4]) // BIN) - 1 + 128; k1 = Y[5] // BIN + 128
        for i in range(i0, i1 + 1):
            for j in range(j0, j1 + 1):
                for k in range(k0, k1 + 1):
                    if (i, j, k) in self.binset13:
                        return False
        return True

    def r2_inside(self, c, r):
        xa, xb, ya, yb = (arb(v) for v in R2Q)
        for m in range(4):
            nx, ny = NRM(c[3], c[4], m)
            for (qx, qy) in ((xa, ya), (xb, ya), (xb, yb), (xa, yb)):
                ex = qx - c[0]; ey = qy - c[1]
                dq = ((abs(ex) + r[0]) ** 2 + (abs(ey) + r[1]) ** 2).sqrt()
                v = nx * ex + ny * ey + abs(nx) * r[0] + abs(ny) * r[1] + r[2] * dq
                if not bool(v <= HALF):
                    return False
        return True

    def r2_overlap(self, c, r):
        """every pose of the box: interior of the square meets R2 (support form of SAT)."""
        xa, xb, ya, yb = (arb(v) for v in R2Q)
        t0 = c[2] - r[2]; t1 = c[2] + r[2]
        xl = c[0] - r[0]; xh = c[0] + r[0]; yl = c[1] - r[1]; yh = c[1] + r[1]
        for pred in (lambda w: bool(xh - w - xb < 0), lambda w: bool(xa - xl - w < 0),
                     lambda w: bool(yh - w - yb < 0), lambda w: bool(ya - yl - w < 0)):
            if not w_endpoints_ok(t0, t1, pred):
                return False
        for m in range(4):
            nx, ny = NRM(c[3], c[4], m)
            best = None
            for (qx, qy) in ((xa, ya), (xb, ya), (xb, yb), (xa, yb)):
                ex = qx - c[0]; ey = qy - c[1]
                dq = ((abs(ex) + r[0]) ** 2 + (abs(ey) + r[1]) ** 2).sqrt()
                v = nx * ex + ny * ey + abs(nx) * r[0] + abs(ny) * r[1] + r[2] * dq - HALF
                if bool(v < 0):
                    best = True
                    break
            if not best:
                return False
        return True


def tiling_ok(boxes, root):
    """top-down reconstruction on one root: split at the floor-midpoint of the FIRST coordinate no leaf crosses."""
    nd = len(root) // 2
    lo0 = np.array(root[0::2], np.int64); hi0 = np.array(root[1::2], np.int64)
    A = boxes[:, 0::2]; B = boxes[:, 1::2]
    if not (np.all(A >= lo0) and np.all(B <= hi0) and np.all(A < B)):
        return False, "leaf outside root or empty"
    stack = [(np.arange(len(A)), lo0, hi0)]
    nodes = 0
    while stack:
        idx, lo, hi = stack.pop()
        nodes += 1
        if len(idx) == 0:
            return False, "gap"
        if len(idx) == 1:
            i = idx[0]
            if not (np.array_equal(A[i], lo) and np.array_equal(B[i], hi)):
                return False, "leaf != node"
            continue
        done = False
        for d in range(nd):
            if hi[d] - lo[d] < 2:
                continue
            mid = (lo[d] + hi[d]) // 2
            left = B[idx, d] <= mid
            right = A[idx, d] >= mid
            if np.all(left | right):
                h1 = hi.copy(); h1[d] = mid
                l2 = lo.copy(); l2[d] = mid
                stack.append((idx[left], lo, h1))
                stack.append((idx[right], l2, hi))
                done = True
                break
        if not done:
            return False, "no valid split"
    return True, nodes


def main():
    path, name = sys.argv[1], sys.argv[2]
    t0 = time.process_time()
    Z = np.load(path)
    chk = Checker(name)
    out = {"cert": path, "name": name, "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest()}
    out["bins_sha256"] = hashlib.sha256(open(BINPATH, "rb").read()).hexdigest()
    ok_all = True
    st = str(Z["stage"])
    if st != chk.stage:
        out["stage_mismatch"] = st; ok_all = False
    L = Z["leaves"].astype(np.int64); C = Z["codes"].astype(np.int64); roots = Z["roots"].astype(np.int64)
    pair = chk.stage != "S0"
    rok, rmsg = chk.roots_ok(roots)
    out["roots_ok"] = rok; out["roots_msg"] = rmsg
    ok_all &= rok
    FAILFAST = "--failfast" in sys.argv
    if FAILFAST and not ok_all:
        out["exit"] = 1; out["failfast"] = "roots"; print(json.dumps(out)); sys.exit(1)
    Yroot = chk.Y9 if chk.stage == "SA" else (chk.Y13 if chk.stage == "SB" else None)
    # tiling per root
    rid = L[:, 0]
    order = np.argsort(rid, kind="stable")
    rs = rid[order]
    starts = np.searchsorted(rs, np.arange(len(roots) + 1))
    tnodes = 0; tok = True; tmsg = ""
    if rid.min() < 0 or rid.max() >= len(roots):
        tok = False; tmsg = "bad root id"
    else:
        for k in range(len(roots)):
            sel = order[starts[k]:starts[k + 1]]
            rootbox = list(roots[k]) + (list(Yroot) if pair else [])
            ok, msg = tiling_ok(L[sel, 1:], rootbox)
            if not ok:
                tok = False; tmsg = "root %d: %s" % (k, msg); break
            tnodes += msg
    out["tiling"] = tok; out["tiling_msg"] = tmsg if not tok else "%d tree nodes" % tnodes
    ok_all &= tok
    if FAILFAST and not ok_all:
        out["exit"] = 1; out["failfast"] = "tiling"; print(json.dumps(out)); sys.exit(1)
    fails = []; counts = {}
    for i in range(len(L)):
        c = int(C[i])
        X = [int(v) for v in L[i, 1:7]]
        Y = [int(v) for v in L[i, 7:13]] if pair else None
        good = chk.verify(X, Y, c)
        counts[c] = counts.get(c, 0) + 1
        if not good:
            fails.append(i)
            if len(fails) >= 20 or FAILFAST:
                break
    out["leaves"] = int(len(L)); out["failed"] = len(fails); out["fail_idx"] = fails[:20]
    out["verified"] = int(len(L)) - len(fails) if len(fails) < 20 else None
    out["codes"] = {str(k): v for k, v in sorted(counts.items())}
    ok_all &= not fails
    out["cpu_s"] = round(time.process_time() - t0, 1)
    out["exit"] = 0 if ok_all else 1
    print(json.dumps(out))
    sys.exit(out["exit"])


if __name__ == "__main__":
    main()
