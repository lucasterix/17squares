"""p2-s12a-strut4 Layer 1 (float search, proposes decisions only; nothing here is trusted).

9-dim branch and bound over
  dims 0-2: offsets (dx8, dy8, dth8) of core square 8 from its E1 pose, root [-delta, delta]
  dims 3-5: offsets of core square 16, root [-delta, delta]
  dims 6-8: pose (x, y, th) of the slot square Q, root [2.5,3.9] x [1.35,2.85] x [0.09,1.665]
Fixed obstacles: core squares 5, 0, 12, 3, 11 with poses anywhere in their E1 delta-boxes.
Hypothesis (H4): uB.(aQ - a8^E1) >= umin.
Leaf codes: 1 = T0 (H4 violated on the box); 2 = T1 (h >= 3/2 on the box); 10+j = T2 certain overlap of Q with obstacle
OBS[j]; 3 = T3 (STRUT hypotheses: non-designated lines of (Q,16),(Q,8) certainly non-separating, |phi|<pi/4,
case A slack >= 0 unless edge 3 of 8 certainly non-separating, case B prerequisites unless edge 1 of Q certainly
non-separating).
Boxes are stored as integers: dim d interval = root_lo_d + [a, b] * (root_hi_d - root_lo_d) / 2^KMAX.
Usage: search.py delta umin out.npz [maxleaves]
Status: FLOAT (search only).
"""
import sys, json, time
import numpy as np
sys.dont_write_bytecode = True

E1_PATH = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json"
_d = json.load(open(E1_PATH))
E1 = np.zeros((17, 3))
for s in _d["squares"]:
    x, y, c, sn = s["float"]
    E1[s["i"]] = [x, y, np.arctan2(sn, c)]
THB = E1[8, 2]
UB = np.array([np.cos(THB), np.sin(THB)])
OBS = [8, 16, 5, 0, 12, 3, 11]         # index j used in leaf code 10+j
KMAX = 40
SQ2 = np.sqrt(2.0) / 2
N0 = np.array([(1.0, 0.0), (0.0, 1.0), (-1.0, 0.0), (0.0, -1.0)])


def root(delta, thlo=0.09, thhi=1.665):
    lo = np.array([-delta] * 6 + [2.5, 1.35, thlo])
    hi = np.array([delta] * 6 + [3.9, 2.85, thhi])
    return lo, hi


def w_of(p):
    return 0.5 * (np.abs(np.cos(p)) + np.abs(np.sin(p)))


def G_up(co, ro, cq, rq, m):
    """upper bound of G_{o,m} (support form) over boxes; co, cq: (N,3) centres; ro, rq: (N,3) radii."""
    th = co[:, 2]
    c, s = np.cos(th), np.sin(th)
    nx = c * N0[m, 0] - s * N0[m, 1]
    ny = s * N0[m, 0] + c * N0[m, 1]
    dx = cq[:, 0] - co[:, 0]; dy = cq[:, 1] - co[:, 1]
    rx = rq[:, 0] + ro[:, 0]; ry = rq[:, 1] + ro[:, 1]
    D = np.sqrt((np.abs(dx) + rx) ** 2 + (np.abs(dy) + ry) ** 2)
    return nx * dx + ny * dy + np.abs(nx) * rx + np.abs(ny) * ry + ro[:, 2] * D - 0.5 - w_of(cq[:, 2] - co[:, 2]) \
        + SQ2 * (rq[:, 2] + ro[:, 2])


def dmax(co, ro, cq, rq):
    dx = cq[:, 0] - co[:, 0]; dy = cq[:, 1] - co[:, 1]
    rx = rq[:, 0] + ro[:, 0]; ry = rq[:, 1] + ro[:, 1]
    return np.sqrt((np.abs(dx) + rx) ** 2 + (np.abs(dy) + ry) ** 2)


def overlap_certain(cC, rC, cQ, rQ, tol=1e-9):
    ok = dmax(cC, rC, cQ, rQ) < 1 - tol
    allfail = np.ones(len(cQ), bool)
    for m in range(4):
        allfail &= G_up(cC, rC, cQ, rQ, m) < -tol
        allfail &= G_up(cQ, rQ, cC, rC, m) < -tol
    return ok | allfail


def quantities(c8, r8, c16, r16, cQ, rQ):
    """float enclosures of h (lower), f (abs upper), beta (abs upper), phi (abs upper)."""
    th8, th16, thQ = c8[:, 2], c16[:, 2], cQ[:, 2]
    dx = c16[:, 0] - c8[:, 0]; dy = c16[:, 1] - c8[:, 1]
    rx = r16[:, 0] + r8[:, 0]; ry = r16[:, 1] + r8[:, 1]
    D168 = np.sqrt((np.abs(dx) + rx) ** 2 + (np.abs(dy) + ry) ** 2)
    nx, ny = np.sin(th8), -np.cos(th8)
    ux, uy = np.cos(th8), np.sin(th8)
    ps = th8 - th16
    hc = nx * dx + ny * dy + (-np.sin(ps) - np.cos(ps)) / 2
    hl = hc - np.abs(nx) * rx - np.abs(ny) * ry - r8[:, 2] * D168 - SQ2 * (r8[:, 2] + r16[:, 2])
    fc = ux * dx + uy * dy + (np.sin(ps) - np.cos(ps)) / 2
    fa = np.abs(fc) + np.abs(ux) * rx + np.abs(uy) * ry + r8[:, 2] * D168 + SQ2 * (r8[:, 2] + r16[:, 2])
    ex = c16[:, 0] - cQ[:, 0]; ey = c16[:, 1] - cQ[:, 1]
    sx = r16[:, 0] + rQ[:, 0]; sy = r16[:, 1] + rQ[:, 1]
    D16Q = np.sqrt((np.abs(ex) + sx) ** 2 + (np.abs(ey) + sy) ** 2)
    qx, qy = np.cos(thQ), np.sin(thQ)
    pq = thQ - th16
    bc = qx * ex + qy * ey + (np.sin(pq) - np.cos(pq)) / 2
    br = np.abs(qx) * sx + np.abs(qy) * sy + rQ[:, 2] * D16Q + SQ2 * (rQ[:, 2] + r16[:, 2])
    ba = np.maximum(np.abs(bc - br), np.abs(bc + br))
    phl = (thQ - rQ[:, 2]) - (th8 + r8[:, 2])
    phh = (thQ + rQ[:, 2]) - (th8 - r8[:, 2])
    pa = np.maximum(np.abs(phl), np.abs(phh))
    return hl, fa, ba, pa


def classify(lo, hi, delta, umin, tol=1e-9):
    """lo, hi: (N,9) float boxes. returns code array (0 = undecided)."""
    N = len(lo)
    cen = (lo + hi) / 2; rad = (hi - lo) / 2
    code = np.zeros(N, np.int64)
    c8 = E1[8] + cen[:, 0:3]; r8 = rad[:, 0:3]
    c16 = E1[16] + cen[:, 3:6]; r16 = rad[:, 3:6]
    cQ = cen[:, 6:9]; rQ = rad[:, 6:9]
    # T0
    uhi = UB[0] * (cQ[:, 0] - E1[8, 0]) + UB[1] * (cQ[:, 1] - E1[8, 1]) + abs(UB[0]) * rQ[:, 0] + abs(UB[1]) * rQ[:, 1]
    code[uhi < umin - tol] = 1
    # T1
    hl, fa, ba, pa = quantities(c8, r8, c16, r16, cQ, rQ)
    und = code == 0
    code[und & (hl >= 1.5 + tol)] = 2
    # T2 (fixed obstacles first, then 8, 16)
    for j in (2, 3, 4, 5, 6, 0, 1):
        und = code == 0
        if not und.any():
            break
        s = OBS[j]
        if j == 0:
            cC, rC = c8, r8
        elif j == 1:
            cC, rC = c16, r16
        else:
            cC = np.repeat(E1[s][None, :], N, 0); rC = np.full((N, 3), delta)
        ov = overlap_certain(cC, rC, cQ, rQ, tol)
        code[und & ov] = 10 + j
    # T3
    und = code == 0
    if und.any():
        nd = np.ones(N, bool)
        # (Q,16): designated (Q,3)
        for m in (0, 1, 2):
            nd &= G_up(cQ, rQ, c16, r16, m) < -tol
        for m in range(4):
            nd &= G_up(c16, r16, cQ, rQ, m) < -tol
        # (Q,8): designated (8,3), (Q,1)
        for m in (0, 1, 2):
            nd &= G_up(c8, r8, cQ, rQ, m) < -tol
        for m in (0, 2, 3):
            nd &= G_up(cQ, rQ, c8, r8, m) < -tol
        nd &= pa < np.pi / 4 - 1e-6
        caseA = G_up(c8, r8, cQ, rQ, 3) >= -tol
        caseB = G_up(cQ, rQ, c8, r8, 1) >= -tol
        slack = 0.5 - ba - np.tan(pa / 2)
        okA = (~caseA) | (slack >= tol)
        okB = (~caseB) | ((fa <= 0.5 - tol) & (hl >= 0.5 + tol))
        code[und & nd & okA & okB] = 3
    return code


WEIGHTS = np.array([2.2, 2.2, 2.0, 2.2, 2.2, 1.6, 1.4, 1.4, 1.3])


def run(delta, umin, maxleaves=5_000_000, batch=200_000, weights=WEIGHTS, log=None, th=(0.09, 1.665)):
    rlo, rhi = root(delta, *th)
    span = rhi - rlo
    # integer boxes
    A = np.zeros((1, 9), np.int64); B = np.full((1, 9), 1 << KMAX, np.int64)
    leaves_a, leaves_b, leaves_c = [], [], []
    nodes = 0
    t0 = time.time()
    while len(A):
        take = min(batch, len(A))
        a, b = A[-take:], B[-take:]
        A, B = A[:-take], B[:-take]
        lo = rlo + a * (span / (1 << KMAX)); hi = rlo + b * (span / (1 << KMAX))
        code = classify(lo, hi, delta, umin)
        nodes += take
        dec = code > 0
        leaves_a.append(a[dec]); leaves_b.append(b[dec]); leaves_c.append(code[dec])
        ua, ub = a[~dec], b[~dec]
        if len(ua):
            wid = (hi - lo)[~dec] * weights
            dim = np.argmax(wid, 1)
            if np.any(ub[np.arange(len(ub)), dim] - ua[np.arange(len(ua)), dim] < 2):
                raise SystemExit("KMAX exhausted")
            mid = (ua[np.arange(len(ua)), dim] + ub[np.arange(len(ub)), dim]) // 2
            a1, b1 = ua.copy(), ub.copy(); b1[np.arange(len(ub)), dim] = mid
            a2, b2 = ua.copy(), ub.copy(); a2[np.arange(len(ua)), dim] = mid
            A = np.vstack([A, a1, a2]); B = np.vstack([B, b1, b2])
        nl = sum(len(x) for x in leaves_c)
        if log:
            print(f"nodes {nodes} leaves {nl} queue {len(A)} t {time.time()-t0:.1f}", file=log, flush=True)
        if nl + len(A) > maxleaves:
            return None, nodes, nl, len(A)
    return (np.vstack(leaves_a), np.vstack(leaves_b), np.concatenate(leaves_c)), nodes, None, 0


if __name__ == "__main__":
    delta = float(sys.argv[1]); umin = float(sys.argv[2]); out = sys.argv[3]
    maxl = int(sys.argv[4]) if len(sys.argv) > 4 else 5_000_000
    th = (float(sys.argv[5]), float(sys.argv[6])) if len(sys.argv) > 6 else (0.09, 1.665)
    import os
    wts = np.array([float(x) for x in os.environ["WTS"].split(",")]) if "WTS" in os.environ else WEIGHTS
    t0 = time.process_time()
    res, nodes, nl, q = run(delta, umin, maxl, log=sys.stderr, th=th, weights=wts)
    if res is None:
        print(json.dumps({"delta": delta, "umin": umin, "th": th, "wts": list(map(float, wts)), "status": "ABORT", "nodes": nodes, "leaves": nl, "queue": q,
                          "cpu": time.process_time() - t0}))
        sys.exit(2)
    a, b, c = res
    np.savez_compressed(out, a=a, b=b, code=c, delta=delta, umin=umin, kmax=KMAX, thlo=th[0], thhi=th[1])
    u, cnt = np.unique(c, return_counts=True)
    print(json.dumps({"delta": delta, "umin": umin, "th": th, "wts": list(map(float, wts)), "status": "OK", "nodes": nodes, "leaves": int(len(c)),
                      "codes": {int(k): int(v) for k, v in zip(u, cnt)}, "cpu": time.process_time() - t0}))
