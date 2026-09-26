"""p2-s12c-slide4 LAYER 1 (float64, numpy): proposes leaf decisions only; nothing here is trusted.

Coordinates are integers in units of 2^-20 (length and radians).  A pose box of one square is 6 ints
(x0,x1,y0,y1,t0,t1); a leaf of a pair stage is (root, X-box, Y-box) = 13 ints.

Stages (see tex/slide4.tex):
  S0 : X = square 2, roots = s12b final bins of 2.  good (code 1) = rectangle R2 inside the square for every pose.
       closers: 3 = container (x - w < 0 or y - w < 0 for every pose), 10 = certain overlap with core 6.
  SA : X = square 13, roots = bins of 13 not certainly in {u13 >= c13} (u13 = uB.(a13 - a3E)), Y = square 9 in the
       bounding box of its bins x [-1, 5/8] angles.  good (1): u13 >= c13 on X.
       closers: 10+j X overlaps core OBS_X[j]; 20+j Y overlaps core OBS_Y[j]; 32 Y below the floor; 33 Y overlaps R2;
       40 X and Y certainly overlap.
  SB : X = square 4, roots = bins of 4 not certainly good, Y = square 13 in the bounding box of its bins.
       good (1): u4 >= umin and (if window) theta certainly in the window.
       closers: 2 X outside bins4 (never used: roots are bins); 10+j X overlaps core OBS_X[j]; 20+j Y overlaps core;
       30 Y outside bins13; 31 Y has u13 < c13 (stage A); 40 X, Y certainly overlap.
Usage: search.py STAGE DELTA_NUM DELTA_DEN PARAMS... out.npz   (see main)
"""
import sys, json, time, math
import numpy as np
sys.dont_write_bytecode = True

UNIT = 1 << 20
BIN = 1 << 13
E1PATH = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json"
BINPATH = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12c-slide4/inputs/final_bins_r0.03_L4.npz"  # copy of s12b-types/data (same SHA-256)
_d = json.load(open(E1PATH))
E1 = np.zeros((17, 3))
for s in _d["squares"]:
    x, y, c, sn = s["float"]
    E1[s["i"]] = [x, y, math.atan2(sn, c)]
THB = E1[8, 2]
UB = np.array([math.cos(THB), math.sin(THB)])
SQ2H = math.sqrt(2) / 2
EPS = 1e-9
HP = math.pi / 2
R2 = (1 / 2, 499 / 500, 1 / 10, 9 / 10)          # xa, xb, ya, yb


def wv(t):
    return 0.5 * (np.abs(np.cos(t)) + np.abs(np.sin(t)))


def wmin(t0, t1):
    k = np.ceil(t0 / HP)
    has = k * HP <= t1
    return np.where(has, 0.5, np.minimum(wv(t0), wv(t1)))


def wmax(t0, t1):
    k = np.ceil((t0 - HP / 2) / HP)
    has = k * HP + HP / 2 <= t1
    return np.where(has, SQ2H, np.maximum(wv(t0), wv(t1)))


def cr(B, o=0):
    """box ints (n, >=o+6) -> float centre/radius arrays"""
    lo = B[:, o:o + 6:2].astype(np.float64) / UNIT
    hi = B[:, o + 1:o + 6:2].astype(np.float64) / UNIT
    c = (lo + hi) / 2
    r = (hi - lo) / 2
    return c, r


NORM = [(1, 0), (0, 1), (-1, 0), (0, -1)]   # n_m in the square frame (u, v) coefficients: n = a*u + b*v


def lines_Gup(cO, rO, cQ, rQ, sgn):
    """upper bounds of the support-form separation values of the 4 lines of O for Q (arrays)."""
    dx = (cQ[:, 0] - cO[:, 0]); dy = (cQ[:, 1] - cO[:, 1])
    rx = rO[:, 0] + rQ[:, 0]; ry = rO[:, 1] + rQ[:, 1]
    D = np.sqrt((np.abs(dx) + rx) ** 2 + (np.abs(dy) + ry) ** 2)
    c, s = np.cos(cO[:, 2]), np.sin(cO[:, 2])
    ph = cQ[:, 2] - cO[:, 2]
    w = wv(ph)
    out = []
    for (a, b) in NORM:
        nx = a * c - b * s; ny = a * s + b * c
        G = nx * dx + ny * dy + np.abs(nx) * rx + np.abs(ny) * ry + rO[:, 2] * D - 0.5 - w + SQ2H * (rO[:, 2] + rQ[:, 2])
        out.append(G)
    return out, D


def overlap_cert(cA, rA, cB, rB):
    GA, D = lines_Gup(cA, rA, cB, rB, 1)
    GB, _ = lines_Gup(cB, rB, cA, rA, -1)
    ok = D < 1 - EPS  # not used as D is the max distance; see below
    dx = cB[:, 0] - cA[:, 0]; dy = cB[:, 1] - cA[:, 1]
    rx = rA[:, 0] + rB[:, 0]; ry = rA[:, 1] + rB[:, 1]
    Dmax = np.sqrt((np.abs(dx) + rx) ** 2 + (np.abs(dy) + ry) ** 2)
    allneg = np.ones(len(cA), bool)
    for G in GA + GB:
        allneg &= G < -EPS
    return (Dmax < 1 - EPS) | allneg


def core_box(i, delta, n):
    c = np.tile(E1[i], (n, 1))
    r = np.full((n, 3), delta)
    return c, r


def r2_overlap_cert(c, r):
    """square box (c, r) certainly overlaps the rectangle R2 (every pose: interiors meet R2)."""
    xa, xb, ya, yb = R2
    t0 = c[:, 2] - r[:, 2]; t1 = c[:, 2] + r[:, 2]
    wm = wmin(t0, t1)
    xlo = c[:, 0] - r[:, 0]; xhi = c[:, 0] + r[:, 0]; ylo = c[:, 1] - r[:, 1]; yhi = c[:, 1] + r[:, 1]
    ok = (xhi - wm - xb < -EPS) & (xa - xlo - wm < -EPS) & (yhi - wm - yb < -EPS) & (ya - ylo - wm < -EPS)
    corners = np.array([(xa, ya), (xb, ya), (xb, yb), (xa, yb)])
    cc, ss = np.cos(c[:, 2]), np.sin(c[:, 2])
    for (a, b) in NORM:
        nx = a * cc - b * ss; ny = a * ss + b * cc
        vals = np.stack([nx * (q[0] - c[:, 0]) + ny * (q[1] - c[:, 1]) for q in corners], 1)
        k = np.argmin(vals, 1)
        q = corners[k]
        dq = np.sqrt((np.abs(q[:, 0] - c[:, 0]) + r[:, 0]) ** 2 + (np.abs(q[:, 1] - c[:, 1]) + r[:, 1]) ** 2)
        G = vals[np.arange(len(k)), k] + np.abs(nx) * r[:, 0] + np.abs(ny) * r[:, 1] + r[:, 2] * dq - 0.5
        ok &= G < -EPS
    return ok


def r2_inside_cert(c, r):
    """R2 inside the square for every pose of the box."""
    xa, xb, ya, yb = R2
    corners = [(xa, ya), (xb, ya), (xb, yb), (xa, yb)]
    cc, ss = np.cos(c[:, 2]), np.sin(c[:, 2])
    ok = np.ones(len(c), bool)
    for (a, b) in NORM:
        nx = a * cc - b * ss; ny = a * ss + b * cc
        for q in corners:
            dq = np.sqrt((np.abs(q[0] - c[:, 0]) + r[:, 0]) ** 2 + (np.abs(q[1] - c[:, 1]) + r[:, 1]) ** 2)
            v = nx * (q[0] - c[:, 0]) + ny * (q[1] - c[:, 1]) + np.abs(nx) * r[:, 0] + np.abs(ny) * r[:, 1] + r[:, 2] * dq
            ok &= v - 0.5 < -EPS
    return ok


def load_bins():
    z = np.load(BINPATH)
    out = {}
    for lab in ("2", "13", "4"):
        b = z["b" + lab].astype(np.int64)
        out[lab] = b
    out["9"] = z["b9"].astype(np.int64)
    return out


def bin_boxes(b, side=BIN):
    """bins (i,j,k) -> int boxes; theta bin k spans [(k-128)/128, (k-127)/128] (side 1/128), 9: side 1/64, k-64."""
    if side == BIN:
        return np.stack([b[:, 0] * BIN, (b[:, 0] + 1) * BIN, b[:, 1] * BIN, (b[:, 1] + 1) * BIN,
                         (b[:, 2] - 128) * BIN, (b[:, 2] - 127) * BIN], 1)
    s = side
    return np.stack([b[:, 0] * s, (b[:, 0] + 1) * s, b[:, 1] * s, (b[:, 1] + 1) * s,
                     (b[:, 2] - 64) * s, (b[:, 2] - 63) * s], 1)


class BinSet:
    def __init__(self, b):
        self.s = set(map(tuple, b.tolist()))

    def outside(self, B, o=0):
        """exact: closed box meets no closed bin (side 1/128).  Only evaluated for boxes spanning <= 3 bins/dim."""
        n = len(B)
        res = np.zeros(n, bool)
        i0 = -((-B[:, o + 0]) // BIN) - 1; i1 = B[:, o + 1] // BIN
        j0 = -((-B[:, o + 2]) // BIN) - 1; j1 = B[:, o + 3] // BIN
        k0 = -((-B[:, o + 4]) // BIN) - 1 + 128; k1 = B[:, o + 5] // BIN + 128
        small = ((i1 - i0) <= 3) & ((j1 - j0) <= 3) & ((k1 - k0) <= 3)
        for idx in np.nonzero(small)[0]:
            hit = False
            for i in range(i0[idx], i1[idx] + 1):
                for j in range(j0[idx], j1[idx] + 1):
                    for k in range(k0[idx], k1[idx] + 1):
                        if (i, j, k) in self.s:
                            hit = True; break
                    if hit: break
                if hit: break
            res[idx] = not hit
        return res


def run(stage, delta, P, roots, Yroot, weights, cap, chunk=200000, log=sys.stderr):
    """generic B&B.  roots: (n,6) X-boxes.  Yroot: 6 ints or None."""
    pair = Yroot is not None
    nroot = len(roots)
    if pair:
        Q0 = np.concatenate([np.arange(nroot)[:, None], roots, np.tile(np.asarray(Yroot, np.int64), (nroot, 1))], 1)
    else:
        Q0 = np.concatenate([np.arange(nroot)[:, None], roots], 1)
    Q0 = Q0.astype(np.int64)
    stack = [Q0]
    leaves = []; codes = []
    nodes = 0; t0 = time.time()
    W = np.asarray(weights, np.float64)
    ndim = 6 if pair else 3
    while stack:
        B = stack.pop()
        if len(B) > chunk:
            stack.append(B[chunk:]); B = B[:chunk]
        nodes += len(B)
        code = decide(stage, delta, P, B, pair)
        cl = code > 0
        if cl.any():
            leaves.append(B[cl]); codes.append(code[cl])
        O = B[~cl]
        if len(O):
            wid = np.stack([O[:, 2 + 2 * d] - O[:, 1 + 2 * d] for d in range(ndim)], 1).astype(np.float64) / UNIT
            sc = wid * W[None, :]
            dim = np.argmax(sc, 1)
            if (wid[np.arange(len(O)), dim] * UNIT < 2).any():
                raise RuntimeError("resolution exhausted")
            A = O.copy(); C = O.copy()
            lo = O[np.arange(len(O)), 1 + 2 * dim]; hi = O[np.arange(len(O)), 2 + 2 * dim]
            mid = (lo + hi) // 2
            A[np.arange(len(O)), 2 + 2 * dim] = mid
            C[np.arange(len(O)), 1 + 2 * dim] = mid
            stack.append(np.concatenate([A, C]))
        if nodes > cap:
            rest = np.concatenate(stack) if stack else np.zeros((0, Q0.shape[1]), np.int64)
            print(json.dumps(dict(abort=True, nodes=nodes, open=int(len(rest)))), file=log)
            return None, None, rest
        if nodes % 1000000 < len(B):
            print("nodes %d leaves %d stack %d t %.1f" % (nodes, sum(len(l) for l in leaves), sum(len(s) for s in stack), time.time() - t0), file=log, flush=True)
    L = np.concatenate(leaves); Cd = np.concatenate(codes)
    return L, Cd, None


import os as _os
DISABLE = {int(v) for v in _os.environ.get("DISABLE", "").split(",") if v}


def decide(stage, delta, P, B, pair):
    code = _decide(stage, delta, P, B, pair)
    if DISABLE:
        code[np.isin(code, list(DISABLE))] = 0
    return code


def _decide(stage, delta, P, B, pair):
    n = len(B)
    code = np.zeros(n, np.int64)
    cX, rX = cr(B, 1)
    if stage == "S0":
        code[r2_inside_cert(cX, rX)] = 1
        m = code == 0
        if m.any():
            t0 = cX[:, 2] - rX[:, 2]; t1 = cX[:, 2] + rX[:, 2]
            wm = wmin(t0, t1)
            v = ((cX[:, 0] + rX[:, 0] - wm < -EPS) | (cX[:, 1] + rX[:, 1] - wm < -EPS)) & m
            code[v] = 3
        m = code == 0
        if m.any():
            c6, r6 = core_box(6, delta, n)
            ov = overlap_cert(cX, rX, c6, r6) & m
            code[ov] = 10
        return code
    cY, rY = cr(B, 7)
    if stage == "SA":
        u = UB[0] * (cX[:, 0] - rX[:, 0] - E1[3, 0]) + UB[1] * (cX[:, 1] - rX[:, 1] - E1[3, 1])
        code[u >= P["c13"] + EPS] = 1
        for j, i in enumerate(P["obsX"]):
            m = code == 0
            if not m.any(): break
            c, r = core_box(i, delta, n)
            code[overlap_cert(cX, rX, c, r) & m] = 10 + j
        m = code == 0
        if m.any():
            t0 = cY[:, 2] - rY[:, 2]; t1 = cY[:, 2] + rY[:, 2]
            wm = wmin(t0, t1)
            code[(cY[:, 1] + rY[:, 1] - wm < -EPS) & m] = 32
        m = code == 0
        if m.any():
            code[r2_overlap_cert(cY, rY) & m] = 33
        for j, i in enumerate(P["obsY"]):
            m = code == 0
            if not m.any(): break
            c, r = core_box(i, delta, n)
            code[overlap_cert(cY, rY, c, r) & m] = 20 + j
        m = code == 0
        if m.any():
            code[overlap_cert(cX, rX, cY, rY) & m] = 40
        return code
    if stage == "SB":
        u = UB[0] * (cX[:, 0] - rX[:, 0] - E1[8, 0]) + UB[1] * (cX[:, 1] - rX[:, 1] - E1[8, 1])
        good = u >= P["umin"] + EPS
        if P["window"]:
            t0 = cX[:, 2] - rX[:, 2]; t1 = cX[:, 2] + rX[:, 2]
            inw = (t1 <= P["whi"] - HP - EPS) | (t0 >= P["wlo"] + EPS)
            good &= inw
        code[good] = 1
        for j, i in enumerate(P["obsX"]):
            m = code == 0
            if not m.any(): break
            c, r = core_box(i, delta, n)
            code[overlap_cert(cX, rX, c, r) & m] = 10 + j
        m = code == 0
        if m.any():
            uh = UB[0] * (cY[:, 0] + rY[:, 0] - E1[3, 0]) + UB[1] * (cY[:, 1] + rY[:, 1] - E1[3, 1])
            code[(uh < P["c13"] - EPS) & m] = 31
        for j, i in enumerate(P["obsY"]):
            m = code == 0
            if not m.any(): break
            c, r = core_box(i, delta, n)
            code[overlap_cert(cY, rY, c, r) & m] = 20 + j
        m = code == 0
        if m.any():
            code[overlap_cert(cX, rX, cY, rY) & m] = 40
        m = code == 0
        if m.any() and P.get("bins13") is not None:
            idx = np.nonzero(m)[0]
            out = P["bins13"].outside(B[idx], 7)
            code[idx[out]] = 30
        return code
    raise ValueError(stage)


def main():
    stage = sys.argv[1]
    dn, dd = int(sys.argv[2]), int(sys.argv[3])
    delta = dn / dd
    outp = sys.argv[-1]
    bins = load_bins()
    P = {}
    cap = int(float(sys.argv[-2]))
    if stage == "S0":
        roots = bin_boxes(bins["2"])
        Yroot = None
        W = [1.0, 1.0, 0.7]
    elif stage == "SA":
        cn, cd = int(sys.argv[4]), int(sys.argv[5])
        P["c13"] = cn / cd
        P["obsX"] = [3, 12, 8]
        P["obsY"] = [6, 12, 3]
        bb = bin_boxes(bins["13"])
        c = (bb[:, 0::2].astype(float) / UNIT)
        ulo = UB[0] * (bb[:, 0] / UNIT - E1[3, 0]) + UB[1] * (bb[:, 2] / UNIT - E1[3, 1])
        roots = bb[ulo < P["c13"] + 1e-6]
        b9 = bins["9"]
        Yroot = [b9[:, 0].min() * 2 * BIN, (b9[:, 0].max() + 1) * 2 * BIN, b9[:, 1].min() * 2 * BIN,
                 (b9[:, 1].max() + 1) * 2 * BIN, -UNIT, 5 * UNIT // 8]
        W = [1, 1, 0.7, 1, 1, 0.7]
    elif stage == "SB":
        un, ud, cn, cd, win = int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7]), int(sys.argv[8])
        P["umin"] = un / ud; P["c13"] = cn / cd; P["window"] = bool(win)
        P["wlo"] = 13 / 25; P["whi"] = 123 / 100
        P["obsX"] = [8, 16, 5, 0, 3]
        P["obsY"] = [3, 12, 8]
        P["bins13"] = BinSet(bins["13"])
        bb = bin_boxes(bins["4"])
        ulo = UB[0] * (bb[:, 0] / UNIT - E1[8, 0]) + UB[1] * (bb[:, 2] / UNIT - E1[8, 1])
        bad = ulo < P["umin"] + 1e-6
        if P["window"]:
            t0 = bb[:, 4] / UNIT; t1 = bb[:, 5] / UNIT
            bad |= ~((t1 <= P["whi"] - HP - 1e-6) | (t0 >= P["wlo"] + 1e-6))
        roots = bb[bad]
        b13 = bins["13"]
        Yroot = [b13[:, 0].min() * BIN, (b13[:, 0].max() + 1) * BIN, b13[:, 1].min() * BIN,
                 (b13[:, 1].max() + 1) * BIN, -UNIT, 5 * UNIT // 8]
        W = [1, 1, 0.7, 1, 1, 0.7]
    else:
        raise ValueError(stage)
    import os
    if os.environ.get("WEIGHTS"):
        W = [float(x) for x in os.environ["WEIGHTS"].split(",")]
    t = time.process_time()
    print(json.dumps(dict(stage=stage, delta=delta, roots=int(len(roots)), Yroot=None if Yroot is None else [int(v) for v in Yroot],
                          P={k: v for k, v in P.items() if k != "bins13"})), file=sys.stderr)
    L, C, rest = run(stage, delta, P, roots, Yroot, W, cap)
    cpu = time.process_time() - t
    if L is None:
        np.savez_compressed(outp.replace(".npz", "_OPEN.npz"), rest=rest, roots=roots)
        print(json.dumps(dict(stage=stage, ok=False, open=int(len(rest)), cpu=cpu)))
        sys.exit(1)
    uc, cnt = np.unique(C, return_counts=True)
    np.savez_compressed(outp, leaves=L, codes=C, roots=roots, Yroot=np.asarray(Yroot if Yroot is not None else [], np.int64),
                        stage=stage, delta=np.array([dn, dd]), params=json.dumps({k: v for k, v in P.items() if k != "bins13"}),
                        R2=np.array([1, 2, 499, 500, 1, 10, 9, 10]))
    print(json.dumps(dict(stage=stage, ok=True, roots=int(len(roots)), leaves=int(len(L)),
                          codes={int(a): int(b) for a, b in zip(uc, cnt)}, cpu=round(cpu, 1))))


if __name__ == "__main__":
    main()
