"""p2-s12a-strut4 CHECKER 2 (independent second code path).

Imports nothing from search.py / check1.py.  Differences to checker 1:
  * own E1 loader: exact Fraction interval-Horner evaluation of the K-elements over the isolating interval of t0
    (sign change of P_t re-checked with Fractions), block angle theta_B = 2*atan(t0) (not atan2);
  * VERTEX form of the separating-axis criterion (a line (o,m) separates iff all 4 vertices of the other square are
    on its far side), evaluated by NATURAL interval extension with arb balls (cos/sin of angle balls), no
    Lipschitz/first-order bounds;
  * h, f, beta computed from the vertex P_{16,1} directly;
  * a leaf that is undecided by the natural extension is bisected (up to depth 12, widest weighted dimension) and
    every part must verify with the SAME decision code;
  * own tiling check: exact volume sum (Python big integers) and a breadth-first top-down reconstruction that splits
    at the LAST admissible dimension (checker 1 uses the first).
The domain is hard-coded (DOMAINS) and must equal the parameters stored in the certificate.
Exit 0 iff everything verifies.   Usage: check2.py cert.npz DOMAIN [--part i n]
"""
import sys, json, time, hashlib
from fractions import Fraction as Fr
import numpy as np
from flint import arb, fmpq, ctx
sys.dont_write_bytecode = True
ctx.prec = 200

DOMAINS = {
    "D03": ("3/100", "-16/100", "52/100", "123/100"),
    "D03u18": ("3/100", "-18/100", "52/100", "123/100"),
    "D03u20": ("3/100", "-20/100", "52/100", "123/100"),
    "D02": ("2/100", "-16/100", "9/100", "333/200"),
    "D02u18": ("2/100", "-18/100", "9/100", "333/200"),
    "D02u20": ("2/100", "-20/100", "9/100", "333/200"),
    "D01": ("1/100", "-16/100", "9/100", "333/200"),
    "D03u18full": ("3/100", "-18/100", "9/100", "333/200"),
    # added by p2-s13-semi (27 Sep 2026, extension to rho = 17/500; D035 and D034u20 are control domains only)
    "D034": ("17/500", "-16/100", "52/100", "123/100"),
    "D035": ("7/200", "-16/100", "52/100", "123/100"),
    "D034u20": ("17/500", "-20/100", "52/100", "123/100"),
}
QX = (Fr(5, 2), Fr(39, 10)); QY = (Fr(27, 20), Fr(57, 20))
KMAX = 40
OBSTACLES = [8, 16, 5, 0, 12, 3, 11]

# ---------------- own exact E1 loader ----------------
PATH = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json"
RAW = open(PATH, "rb").read()
assert hashlib.sha256(RAW).hexdigest() == "c83fd451bd23447f7990a1cb3b46c9cd14bf6b2d12665e214d81aed84c773f7b"
J = json.loads(RAW)
TA, TB = Fr(J["t0_isolating_interval"][0]), Fr(J["t0_isolating_interval"][1])


def _pt(t):
    v = Fr(0)
    for c in J["P_t_desc"]:
        v = v * t + int(c)
    return v


assert 0 < TA < TB and _pt(TA) * _pt(TB) < 0


def ival(coeffs):
    """exact rational interval [lo, hi] containing sum c_i t0^i (interval Horner, t0 in [TA, TB], TA > 0)."""
    lo = hi = Fr(0)
    for c in reversed([Fr(s) for s in coeffs]):
        cands = (lo * TA, lo * TB, hi * TA, hi * TB)
        lo, hi = min(cands) + c, max(cands) + c
    return lo, hi


def ball(lo, hi):
    return arb(fmpq(lo.numerator, lo.denominator)).union(arb(fmpq(hi.numerator, hi.denominator)))


SQ = {}
for rec in J["squares"]:
    SQ[rec["i"]] = {k: ball(*ival(rec[k])) for k in ("x", "y", "cos", "sin")}
T0B = ball(TA, TB)
THB = 2 * T0B.atan()                     # block angle
assert (THB.cos() - SQ[8]["cos"]).contains(0) and (THB.sin() - SQ[8]["sin"]).contains(0)
for s in (16, 12, 11):
    assert SQ[s]["sin"].contains(0) and (SQ[s]["cos"] - 1).contains(0)
    assert abs(SQ[s]["sin"]) < arb(1e-30)
ANG = {0: THB, 3: THB, 5: THB, 8: THB, 16: arb(0), 12: arb(0), 11: arb(0)}
EPSV = [(1, 1), (-1, 1), (-1, -1), (1, -1)]


def square(x, y, th):
    """vertices and edge normals of the square with pose balls (x, y, th)."""
    c, s = th.cos(), th.sin()
    V = [(x + (e1 * c - e2 * s) / 2, y + (e1 * s + e2 * c) / 2) for (e1, e2) in EPSV]
    Nn = [(c, s), (-s, c), (-c, -s), (s, -c)]
    return {"a": (x, y), "V": V, "N": Nn, "th": th, "c": c, "s": s}


def line_fails(o, m, q):
    """True if line (o,m) certainly does NOT separate q: some vertex of q certainly on the near side."""
    nx, ny = o["N"][m]
    ax, ay = o["a"]
    for (px, py) in q["V"]:
        if nx * (px - ax) + ny * (py - ay) < arb(1) / 2:
            return True
    return False


def overlap(P, Q):
    dx = P["a"][0] - Q["a"][0]; dy = P["a"][1] - Q["a"][1]
    if dx * dx + dy * dy < 1:
        return True
    for m in range(4):
        if not line_fails(P, m, Q):
            return False
        if not line_fails(Q, m, P):
            return False
    return True


def iv(lo, hi):
    return arb(fmpq(lo.numerator, lo.denominator)).union(arb(fmpq(hi.numerator, hi.denominator)))


class Dom:
    def __init__(self, name):
        d, u, tl, th = (Fr(v) for v in DOMAINS[name])
        self.delta, self.umin, self.thlo, self.thhi = d, u, tl, th
        self.lo = [-d] * 6 + [QX[0], QY[0], tl]
        self.hi = [d] * 6 + [QX[1], QY[1], th]
        D = iv(-d, d)
        self.obs = {}
        for s in (5, 0, 12, 3, 11):
            self.obs[s] = square(SQ[s]["x"] + D, SQ[s]["y"] + D, ANG[s] + D)

    def interval(self, a, b):
        return [(self.lo[k] + (self.hi[k] - self.lo[k]) * Fr(int(a[k]), 1 << KMAX),
                 self.lo[k] + (self.hi[k] - self.lo[k]) * Fr(int(b[k]), 1 << KMAX)) for k in range(9)]

    def decide(self, I, code):
        B = [iv(l, h) for (l, h) in I]
        Q = square(B[6], B[7], B[8])
        if code == 1:
            u = SQ[8]["cos"] * (B[6] - SQ[8]["x"]) + SQ[8]["sin"] * (B[7] - SQ[8]["y"])
            return bool(u < arb(fmpq(self.umin.numerator, self.umin.denominator)))
        S8 = square(SQ[8]["x"] + B[0], SQ[8]["y"] + B[1], THB + B[2])
        S16 = square(SQ[16]["x"] + B[3], SQ[16]["y"] + B[4], B[5])
        P = S16["V"][1]
        n8 = S8["N"][3]; u8 = S8["N"][0]
        rx, ry = P[0] - S8["a"][0], P[1] - S8["a"][1]
        h = n8[0] * rx + n8[1] * ry
        if code == 2:
            return bool(h >= arb(3) / 2)
        if 10 <= code <= 16:
            s = OBSTACLES[code - 10]
            C = S8 if s == 8 else S16 if s == 16 else self.obs[s]
            return overlap(C, Q)
        if code == 3:
            phi = Q["th"] - S8["th"]
            if not (abs(phi) < arb.pi() / 4):
                return False
            # (Q,16): only edge 3 of Q may separate
            for m in (0, 1, 2):
                if not line_fails(Q, m, S16):
                    return False
            for m in range(4):
                if not line_fails(S16, m, Q):
                    return False
            # (Q,8): only edge 3 of 8 or edge 1 of Q may separate
            for m in (0, 1, 2):
                if not line_fails(S8, m, Q):
                    return False
            for m in (0, 2, 3):
                if not line_fails(Q, m, S8):
                    return False
            caseA = not line_fails(S8, 3, Q)
            caseB = not line_fails(Q, 1, S8)
            if caseA:
                beta = Q["c"] * (P[0] - Q["a"][0]) + Q["s"] * (P[1] - Q["a"][1])
                sl = arb(1) / 2 - abs(beta) - (abs(phi) / 2).tan()
                if not (sl >= 0):
                    return False
            if caseB:
                f = u8[0] * rx + u8[1] * ry
                if not (abs(f) <= arb(1) / 2 and h >= arb(1) / 2):
                    return False
            return True
        return False


WTS = [2.2, 2.2, 2.0, 2.2, 2.2, 1.6, 1.4, 1.4, 1.3]


def verify_leaf(dom, I, code, depth=0, stats=None):
    if dom.decide(I, code):
        return True
    if depth >= 12:
        return False
    stats["bisections"] += 1
    k = max(range(9), key=lambda j: float(I[j][1] - I[j][0]) * WTS[j])
    l, h = I[k]; m = (l + h) / 2
    I1 = list(I); I1[k] = (l, m); I2 = list(I); I2[k] = (m, h)
    return verify_leaf(dom, I1, code, depth + 1, stats) and verify_leaf(dom, I2, code, depth + 1, stats)


def tiling(A, B):
    full = 1 << KMAX
    vol = 0
    for a, b in zip(A.tolist(), B.tolist()):
        v = 1
        for k in range(9):
            if not (0 <= a[k] < b[k] <= full):
                return False, "bad"
            v *= b[k] - a[k]
        vol += v
    if vol != full ** 9:
        return False, "volume"
    from collections import deque
    dq = deque([(np.arange(len(A)), [0] * 9, [full] * 9)])
    nodes = 0
    while dq:
        idx, lo, hi = dq.popleft()
        nodes += 1
        if len(idx) == 1:
            i = int(idx[0])
            if A[i].tolist() != lo or B[i].tolist() != hi:
                return False, "leaf mismatch"
            continue
        if len(idx) == 0:
            return False, "gap"
        for d in range(8, -1, -1):
            if hi[d] - lo[d] < 2:
                continue
            mid = (lo[d] + hi[d]) // 2
            L = B[idx, d] <= mid; R = A[idx, d] >= mid
            if bool(np.all(L | R)):
                h1 = list(hi); h1[d] = mid; l2 = list(lo); l2[d] = mid
                dq.append((idx[L], lo, h1)); dq.append((idx[R], l2, hi))
                break
        else:
            return False, "no split"
    return True, f"{nodes} nodes, volume exact"


if __name__ == "__main__":
    path, name = sys.argv[1], sys.argv[2]
    part, nparts = 0, 1
    if "--part" in sys.argv:
        k = sys.argv.index("--part"); part, nparts = int(sys.argv[k + 1]), int(sys.argv[k + 2])
    t0 = time.process_time()
    Z = np.load(path)
    dom = Dom(name)
    res = {"cert": path, "domain": name, "part": [part, nparts],
           "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest()}
    pm = (Fr(float(Z["delta"])) == Fr(float(dom.delta)) and Fr(float(Z["umin"])) == Fr(float(dom.umin)) and
          Fr(float(Z["thlo"])) == Fr(float(dom.thlo)) and Fr(float(Z["thhi"])) == Fr(float(dom.thhi)) and
          int(Z["kmax"]) == KMAX)
    res["params_match"] = bool(pm)
    A = Z["a"].astype(np.int64); Bb = Z["b"].astype(np.int64); C = Z["code"].astype(np.int64)
    res["leaves"] = int(len(C))
    if part == 0:
        ok, msg = tiling(A, Bb)
    else:
        ok, msg = True, "(tiling checked in part 0)"
    res["tiling"] = bool(ok); res["tiling_msg"] = msg
    stats = {"bisections": 0}
    fails = []
    cnt = {}
    rng = range(part, len(C), nparts)
    for i in rng:
        c = int(C[i])
        cnt[c] = cnt.get(c, 0) + 1
        if not verify_leaf(dom, dom.interval(A[i], Bb[i]), c, 0, stats):
            fails.append(i)
            if len(fails) >= 20:
                break
    res["checked"] = sum(cnt.values()); res["failed"] = len(fails); res["fail_idx"] = [int(x) for x in fails]
    res["codes"] = {str(k): v for k, v in sorted(cnt.items())}
    res["bisections"] = stats["bisections"]
    res["cpu_s"] = round(time.process_time() - t0, 1)
    res["exit"] = 0 if (pm and ok and not fails) else 1
    print(json.dumps(res))
    sys.exit(res["exit"])
