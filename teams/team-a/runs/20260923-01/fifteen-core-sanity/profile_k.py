"""By-product (outside the assignment's class; floats, DISCOVERY / HEURISTIC):
homotopy from E1 into the m-core classes, m = 11..14 (m squares with unsigned
tilt <= 1/64 rad).  E1 has 10 axis squares; a subset C of its 7 tilted squares,
|C| = m - 10, is capped stepwise (same schedule as homotopy.py) down to 1/64 rad;
the other tilted squares stay free.  Reports the final L per subset.
Usage: /opt/homebrew/bin/python3 profile_k.py <m> [nproc]   -> runs/profile_m<m>.jsonl
"""
import itertools, json, math, os, sys, time
from multiprocessing import Pool
import sq
import run_class as RC
from homotopy import CAPS_DEG


def one(capped):
    d = json.load(open(os.path.join(RC.ROOT, "archive/legacy_workspace/candidate_data.json")))
    S = d["squares"]
    U = float(d["L"])
    axis = [s["i"] for s in S if abs(float(s["theta"])) < 0.1]
    tilted = [s["i"] for s in S if abs(float(s["theta"])) >= 0.1]
    free = [k for k in tilted if k not in capped]
    order = axis + list(capped) + free
    nc, nk = 10, len(capped)
    x = []
    for k in order:
        th = float(S[k]["theta"])
        th = th - (math.pi / 2) * round(th / (math.pi / 2))
        x += [float(S[k]["x"]), float(S[k]["y"]), th]
    for k in range(10):
        x[3 * k + 2] = 0.0
    L = U
    curve = []
    t0 = time.time()
    for cap in CAPS_DEG:
        T = math.radians(cap)
        for k in range(10, 10 + nk):
            x[3 * k + 2] = math.asin(max(-1.0, min(1.0, x[3 * k + 2] / T)))
        sq.FORCED = {k: (0.0, T) for k in range(10, 10 + nk)}
        x, L = sq.minimize_L(x, L + 0.02, nc, mus=(1e3, 1e4, 1e5, 1e6, 1e7, 1e8), maxit=3000)
        Lf = L * (1 + 1e-6)
        x, E = sq.feasibilize(x, Lf, nc, maxit=3000)
        for k in range(10, 10 + nk):
            x[3 * k + 2] = T * math.sin(x[3 * k + 2])
        sq.FORCED = {}
        curve.append([round(cap, 4), round(Lf, 7), E < 1e-20])
    th = sq.angles(x, nc)
    ut = sorted(round(math.degrees(min(abs(t) % (math.pi / 2), math.pi / 2 - abs(t) % (math.pi / 2))), 3) for t in th)
    return {"tag": "profile:m%d:capped=%s" % (10 + nk, ",".join(map(str, capped))), "m": 10 + nk,
            "curve": curve, "L_feas": Lf, "E_feas": E, "unsigned_tilts_deg": ut,
            "sec": round(time.time() - t0, 1), "x_theta": [round(v, 15) for v in
                [x[i] if i % 3 != 2 or i // 3 >= 10 else th[i // 3] for i in range(51)]]}


if __name__ == "__main__":
    m = int(sys.argv[1]); npr = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    d = json.load(open(os.path.join(RC.ROOT, "archive/legacy_workspace/candidate_data.json")))
    tilted = [s["i"] for s in d["squares"] if abs(float(s["theta"])) >= 0.1]
    subs = list(itertools.combinations(tilted, m - 10))
    with Pool(npr) as P, open("runs/profile_m%d.jsonl" % m, "w") as fh:
        for r in P.imap_unordered(one, subs):
            fh.write(json.dumps(r) + "\n"); fh.flush()
            print(r["tag"], r["L_feas"], flush=True)
