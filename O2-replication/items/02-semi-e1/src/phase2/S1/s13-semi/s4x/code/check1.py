"""p2-s12a-strut4 CHECKER 1 (Layer 2): python-flint arb, support form of SAT + first-order enclosures.

Verifies a STRUT-4 certificate (search.py output) for the HARD-CODED domain named on the command line:
  domain name -> (delta, umin, thlo, thhi) as exact rationals (table DOMAINS below; never read from the certificate).
Root box (9 dims): d8, d16 in [-delta, delta]^3 (offsets of the poses of core squares 8, 16 from E1);
Q = (x, y, th) in [5/2, 39/10] x [27/20, 57/20] x [thlo, thhi].  Fixed obstacles: core squares 5, 0, 12, 3, 11,
each with pose anywhere in its E1 delta-box.  Hypothesis (H4): uB.(aQ - a8^E1) >= umin.
Checks: (1) the certificate's stored parameters equal the hard-coded domain; (2) the integer leaves tile the root
box (bottom-up merge of dyadic sibling pairs ends in exactly the root; no duplicates); (3) every leaf decision is
re-proved in arb (256 bits) with exact rational leaf data:
  code 1  T0: upper bound of uB.(aQ - a8E1) < umin
  code 2  T1: lower bound of h = n8.(P16,1 - a8) >= 3/2
  code 10+j T2: certain overlap of Q with obstacle OBS[j] (disc test or all 8 support-form lines certainly < 0)
  code 3  T3: STRUT hypotheses (see search.py / strut4_lemma.tex)
Exit 0 iff everything verifies. Prints integer counts.
Usage: check1.py cert.npz DOMAIN [--sample K]
"""
import sys, json, time, hashlib
import numpy as np
from flint import arb, fmpq, fmpq_poly, ctx
sys.dont_write_bytecode = True
ctx.prec = 256

DOMAINS = {
    "D03": (fmpq(3, 100), fmpq(-16, 100), fmpq(52, 100), fmpq(123, 100)),
    "D03u18": (fmpq(3, 100), fmpq(-18, 100), fmpq(52, 100), fmpq(123, 100)),
    "D03u20": (fmpq(3, 100), fmpq(-20, 100), fmpq(52, 100), fmpq(123, 100)),
    "D02": (fmpq(2, 100), fmpq(-16, 100), fmpq(9, 100), fmpq(333, 200)),
    "D02u18": (fmpq(2, 100), fmpq(-18, 100), fmpq(9, 100), fmpq(333, 200)),
    "D02u20": (fmpq(2, 100), fmpq(-20, 100), fmpq(9, 100), fmpq(333, 200)),
    "D01": (fmpq(1, 100), fmpq(-16, 100), fmpq(9, 100), fmpq(333, 200)),
    "D03u18full": (fmpq(3, 100), fmpq(-18, 100), fmpq(9, 100), fmpq(333, 200)),
    # added by p2-s13-semi (27 Sep 2026, extension to rho = 17/500; D035 and D034u20 are control domains only)
    "D034": (fmpq(17, 500), fmpq(-16, 100), fmpq(52, 100), fmpq(123, 100)),
    "D035": (fmpq(7, 200), fmpq(-16, 100), fmpq(52, 100), fmpq(123, 100)),
    "D034u20": (fmpq(17, 500), fmpq(-20, 100), fmpq(52, 100), fmpq(123, 100)),
}
QBOX = (fmpq(5, 2), fmpq(39, 10), fmpq(27, 20), fmpq(57, 20))
OBS = [8, 16, 5, 0, 12, 3, 11]
KMAX = 40

# ---------------- E1 enclosures (arb) ----------------
E1PATH = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json"
E1SHA = "c83fd451bd23447f7990a1cb3b46c9cd14bf6b2d12665e214d81aed84c773f7b"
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
UBx, UBy = E1[8][3], E1[8][4]          # uB = (cos thB, sin thB)
SQ2 = arb(2).sqrt() / 2
PI4 = arb.pi() / 4
HALF = arb(1) / 2


def G_up(co, ro, cq, rq, m):
    """upper bound (arb) of the support-form value G_{o,m} over the pose boxes.
    co/cq = (x, y, th, cos th, sin th) at the box centre (arb); ro/rq = (rx, ry, rth) radii (arb, >= 0)."""
    c, s = co[3], co[4]
    if m == 0:
        nx, ny = c, s
    elif m == 1:
        nx, ny = -s, c
    elif m == 2:
        nx, ny = -c, -s
    else:
        nx, ny = s, -c
    dx = cq[0] - co[0]; dy = cq[1] - co[1]
    rx = rq[0] + ro[0]; ry = rq[1] + ro[1]
    D = ((abs(dx) + rx) ** 2 + (abs(dy) + ry) ** 2).sqrt()
    ph = cq[2] - co[2]
    w = (abs(ph.cos()) + abs(ph.sin())) / 2
    return nx * dx + ny * dy + abs(nx) * rx + abs(ny) * ry + ro[2] * D - HALF - w + SQ2 * (rq[2] + ro[2])


def dmax(co, ro, cq, rq):
    dx = cq[0] - co[0]; dy = cq[1] - co[1]
    return ((abs(dx) + rq[0] + ro[0]) ** 2 + (abs(dy) + rq[1] + ro[1]) ** 2).sqrt()


def overlap(cC, rC, cQ, rQ):
    if dmax(cC, rC, cQ, rQ) < 1:
        return True
    for m in range(4):
        if not (G_up(cC, rC, cQ, rQ, m) < 0):
            return False
        if not (G_up(cQ, rQ, cC, rC, m) < 0):
            return False
    return True


def pose(x, y, th):
    return (x, y, th, th.cos(), th.sin())


def hbounds(c8, r8, c16, r16):
    """h lower bound, |f| upper bound."""
    dx = c16[0] - c8[0]; dy = c16[1] - c8[1]
    rx = r16[0] + r8[0]; ry = r16[1] + r8[1]
    D = ((abs(dx) + rx) ** 2 + (abs(dy) + ry) ** 2).sqrt()
    nx, ny = c8[4], -c8[3]
    ux, uy = c8[3], c8[4]
    ps = c8[2] - c16[2]
    sp, cp = ps.sin(), ps.cos()
    L = abs(nx) * rx + abs(ny) * ry + r8[2] * D + SQ2 * (r8[2] + r16[2])
    h_lo = nx * dx + ny * dy + (-sp - cp) / 2 - L
    Lf = abs(ux) * rx + abs(uy) * ry + r8[2] * D + SQ2 * (r8[2] + r16[2])
    f_abs = abs(ux * dx + uy * dy + (sp - cp) / 2) + Lf
    return h_lo, f_abs


def beta_abs(c16, r16, cQ, rQ):
    ex = c16[0] - cQ[0]; ey = c16[1] - cQ[1]
    sx = r16[0] + rQ[0]; sy = r16[1] + rQ[1]
    D = ((abs(ex) + sx) ** 2 + (abs(ey) + sy) ** 2).sqrt()
    qx, qy = cQ[3], cQ[4]
    pq = cQ[2] - c16[2]
    bc = qx * ex + qy * ey + (pq.sin() - pq.cos()) / 2
    br = abs(qx) * sx + abs(qy) * sy + rQ[2] * D + SQ2 * (rQ[2] + r16[2])
    return abs(bc) + br


class Checker:
    def __init__(self, dom):
        self.delta, self.umin, self.thlo, self.thhi = DOMAINS[dom]
        d = self.delta
        self.rlo = [-d] * 6 + [QBOX[0], QBOX[2], self.thlo]
        self.rhi = [d] * 6 + [QBOX[1], QBOX[3], self.thhi]
        self.span = [h - l for l, h in zip(self.rlo, self.rhi)]
        rd = arb(d)
        self.fixed = {}
        for s in (5, 0, 12, 3, 11):
            x, y, th, _, _ = E1[s]
            self.fixed[s] = (pose(x, y, th), (rd, rd, rd))

    def box(self, a, b):
        """exact rational centres and radii of the leaf (lists of fmpq)."""
        cen, rad = [], []
        den = fmpq(1, 1 << KMAX)
        for k in range(9):
            lo = self.rlo[k] + self.span[k] * fmpq(int(a[k])) * den
            hi = self.rlo[k] + self.span[k] * fmpq(int(b[k])) * den
            cen.append((lo + hi) / 2); rad.append((hi - lo) / 2)
        return cen, rad

    def verify(self, a, b, code):
        cen, rad = self.box(a, b)
        return self.verify_box(cen, rad, code)

    def verify_box(self, cen, rad, code):
        """cen, rad: 9 exact rationals (fmpq) each; centre/radius of the box."""
        A = [arb(v) for v in cen]; R = [arb(v) for v in rad]
        cQ = pose(A[6], A[7], A[8]); rQ = (R[6], R[7], R[8])
        if code == 1:
            uhi = UBx * (A[6] - E1[8][0]) + UBy * (A[7] - E1[8][1]) + abs(UBx) * R[6] + abs(UBy) * R[7]
            return bool(uhi < arb(self.umin))
        c8 = pose(E1[8][0] + A[0], E1[8][1] + A[1], E1[8][2] + A[2]); r8 = (R[0], R[1], R[2])
        c16 = pose(E1[16][0] + A[3], E1[16][1] + A[4], E1[16][2] + A[5]); r16 = (R[3], R[4], R[5])
        if code == 2:
            h_lo, _ = hbounds(c8, r8, c16, r16)
            return bool(h_lo >= arb(3) / 2)
        if 10 <= code <= 16:
            j = code - 10
            s = OBS[j]
            if s == 8:
                cC, rC = c8, r8
            elif s == 16:
                cC, rC = c16, r16
            else:
                cC, rC = self.fixed[s]
            return overlap(cC, rC, cQ, rQ)
        if code == 3:
            # |phi| < pi/4 so that the representatives of the domain are those of the lemma
            phl = (A[8] - R[8]) - (c8[2] + r8[2]); phh = (A[8] + R[8]) - (c8[2] - r8[2])
            pa = arb.max(abs(phl), abs(phh))
            if not (pa < PI4):
                return False
            for m in (0, 1, 2):          # (Q,16): designated line = edge 3 of Q
                if not (G_up(cQ, rQ, c16, r16, m) < 0):
                    return False
            for m in range(4):
                if not (G_up(c16, r16, cQ, rQ, m) < 0):
                    return False
            for m in (0, 1, 2):          # (Q,8): designated = edge 3 of 8, edge 1 of Q
                if not (G_up(c8, r8, cQ, rQ, m) < 0):
                    return False
            for m in (0, 2, 3):
                if not (G_up(cQ, rQ, c8, r8, m) < 0):
                    return False
            caseA = not (G_up(c8, r8, cQ, rQ, 3) < 0)
            caseB = not (G_up(cQ, rQ, c8, r8, 1) < 0)
            h_lo, f_abs = hbounds(c8, r8, c16, r16)
            if caseA:
                slack = HALF - beta_abs(c16, r16, cQ, rQ) - (pa / 2).tan()
                if not (slack >= 0):
                    return False
            if caseB:
                if not (f_abs <= HALF and h_lo >= HALF):
                    return False
            return True
        return False


def tiling_ok(A, B):
    """top-down reconstruction: starting from the root [0,2^K]^9, a node holding several leaves is split at the midpoint
    of the first dimension that no leaf crosses; a node is terminal iff it holds exactly one leaf equal to it.
    True iff this succeeds (then the leaves are exactly the terminal nodes, which partition the root)."""
    full = 1 << KMAX
    if not (np.all(A >= 0) and np.all(B <= full) and np.all(A < B)):
        return False, "bad interval"
    stack = [(np.arange(len(A)), np.zeros(9, np.int64), np.full(9, full, np.int64))]
    nodes = 0
    while stack:
        idx, lo, hi = stack.pop()
        nodes += 1
        if len(idx) == 0:
            return False, "empty node (gap)"
        if len(idx) == 1:
            i = idx[0]
            if not (np.array_equal(A[i], lo) and np.array_equal(B[i], hi)):
                return False, "leaf != node"
            continue
        done = False
        for d in range(9):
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
    return True, f"{nodes} tree nodes"


if __name__ == "__main__":
    path, dom = sys.argv[1], sys.argv[2]
    sample = None
    if "--sample" in sys.argv:
        sample = int(sys.argv[sys.argv.index("--sample") + 1])
    t0 = time.process_time()
    Z = np.load(path)
    chk = Checker(dom)
    out = {"cert": path, "domain": dom, "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest()}
    # (1) parameters
    par_ok = (abs(float(Z["delta"]) - float(chk.delta.p) / float(chk.delta.q)) < 1e-15 and
              abs(float(Z["umin"]) - float(chk.umin.p) / float(chk.umin.q)) < 1e-15 and
              abs(float(Z["thlo"]) - float(chk.thlo.p) / float(chk.thlo.q)) < 1e-15 and
              abs(float(Z["thhi"]) - float(chk.thhi.p) / float(chk.thhi.q)) < 1e-15 and int(Z["kmax"]) == KMAX)
    out["params_match"] = bool(par_ok)
    A, B, C = Z["a"].astype(np.int64), Z["b"].astype(np.int64), Z["code"].astype(np.int64)
    out["leaves"] = int(len(C))
    # (2) tiling
    tok, msg = tiling_ok(A, B)
    out["tiling"] = bool(tok); out["tiling_msg"] = msg
    # (3) decisions
    idx = np.arange(len(C))
    if sample:
        idx = np.random.default_rng(0).choice(len(C), min(sample, len(C)), replace=False)
    fails = []
    counts = {}
    for i in idx:
        c = int(C[i])
        ok = chk.verify(A[i], B[i], c)
        counts[c] = counts.get(c, 0) + 1
        if not ok:
            fails.append(int(i))
            if len(fails) >= 20:
                break
    out["verified"] = int(len(idx)) - len(fails) if len(fails) < 20 else None
    out["checked"] = int(len(idx)); out["failed"] = len(fails); out["fail_idx"] = fails[:20]
    out["codes"] = {str(k): v for k, v in sorted(counts.items())}
    out["cpu_s"] = round(time.process_time() - t0, 1)
    allok = par_ok and tok and not fails and not sample
    out["exit"] = 0 if allok else 1
    print(json.dumps(out))
    sys.exit(out["exit"])
