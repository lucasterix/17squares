"""Homotopy from E1 into the fifteen-core class (floats, DISCOVERY / HEURISTIC).

E1 has 10 axis-parallel squares and 7 tilted ones (six at unsigned tilt 39.8 deg,
one at 36.6 deg).  For each choice of 2 tilted squares that stay free (21 pairs),
the other 5 tilted squares get a tilt cap T (|theta| <= T, theta = T sin phi),
decreased stepwise from 45 deg to 1/64 rad; the 10 axis squares are capped at
1/64 rad throughout.  At each T the configuration is re-optimised (minimise L)
from the previous one.  At T = 1/64 rad the configuration is in the class.
Output: runs/homotopy.jsonl, one line per pair with the L(T) curve.
Usage: /opt/homebrew/bin/python3 homotopy.py [nproc]
"""
import json, math, os, sys, time
from multiprocessing import Pool
import sq
import run_class as RC

CAPS_DEG = [45, 35, 25, 20, 15, 12, 10, 8, 6, 4, 3, 2, 1.5, 1.2, math.degrees(1 / 64)]


def one(pair):
    d = json.load(open(os.path.join(RC.ROOT, "archive/legacy_workspace/candidate_data.json")))
    S = d["squares"]
    U = float(d["L"])
    axis = [s["i"] for s in S if abs(float(s["theta"])) < 0.1]
    tilted = [s["i"] for s in S if abs(float(s["theta"])) >= 0.1]
    capped = [k for k in tilted if k not in pair]
    order = axis + capped + list(pair)          # 10 + 5 + 2
    x = []
    for k in order:
        th = float(S[k]["theta"])
        # representative of th modulo pi/2 in (-pi/4, pi/4]
        th = th - (math.pi / 2) * round(th / (math.pi / 2))
        x += [float(S[k]["x"]), float(S[k]["y"]), th]
    nc = 10
    for k in range(10):
        x[3 * k + 2] = math.asin(max(-1, min(1, x[3 * k + 2] / sq.TMAX)))
    L = U
    curve = []
    t0 = time.time()
    for cap in CAPS_DEG:
        T = math.radians(cap)
        # convert current theta of capped squares into phi for the new cap
        for k in range(10, 15):
            th = x[3 * k + 2]
            x[3 * k + 2] = math.asin(max(-1.0, min(1.0, th / T)))
        sq.FORCED = {k: (0.0, T) for k in range(10, 15)}
        x, L = sq.minimize_L(x, L + 0.02, nc, mus=(1e3, 1e4, 1e5, 1e6, 1e7, 1e8), maxit=3000)
        Lf = L * (1 + 1e-6)
        x, E = sq.feasibilize(x, Lf, nc, maxit=3000)
        # back to theta for capped squares
        for k in range(10, 15):
            x[3 * k + 2] = T * math.sin(x[3 * k + 2])
        sq.FORCED = {}
        curve.append([round(cap, 4), round(Lf, 7), E < 1e-20])
    # final: all 15 first squares have |theta| <= 1/64: re-express for the class engine (ncore=15)
    xc = list(x)
    for k in range(15):
        th = x[3 * k + 2] if k >= 10 else sq.TMAX * math.sin(x[3 * k + 2])
        xc[3 * k + 2] = math.asin(max(-1.0, min(1.0, th / sq.TMAX)))
    E, mv, _ = sq.max_viol(xc, Lf, 15)
    return {"tag": "homotopy:free=%d,%d" % pair, "curve": curve, "L_feas": Lf, "E_feas": E,
            "free_tilt_deg": RC.free_deg(xc), "sec": round(time.time() - t0, 1),
            "x": [round(v, 15) for v in xc]}


if __name__ == "__main__":
    npr = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    d = json.load(open(os.path.join(RC.ROOT, "archive/legacy_workspace/candidate_data.json")))
    tilted = [s["i"] for s in d["squares"] if abs(float(s["theta"])) >= 0.1]
    pairs = [(a, b) for a in tilted for b in tilted if a < b]
    with Pool(npr) as P, open("runs/homotopy.jsonl", "w") as fh:
        for r in P.imap_unordered(one, pairs):
            fh.write(json.dumps(r) + "\n")
            fh.flush()
            print(r["tag"], [c[1] for c in r["curve"]], flush=True)
