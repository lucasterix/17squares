"""p2-s1-scout: pocket margin along pose rays (FLOAT).
For P0a = (theta_B = mean(phi0,phi3,phi8), phi7): pin (theta_B, phi7) = r*(cos a, sin a) (radians), fibre free with
|w|_inf <= cap (cap = r: chart distance r; or a fixed cap), minimise L over genuine packings.  m(p) = min L - U.
Also records the fibre displacement |W(p)|_inf of the minimiser.
Usage: pray.py <radii comma> <nang> <nstart> <cap: 'r' or float> <seed> <out.jsonl>
"""
import sys, os, json, time
import numpy as np
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from a5_model import E1, U, CORE, NONCORE, check_packing, chart_z
from a5_break import unpack, solve, objL, gradL, random_start, NV
from growth import CVARS, CIDX, type_signature

IDX = {n: 3 * int(n[1:]) + "xyt".index(n[0]) for n in ("t0", "t3", "t8", "t7", "t5")}


def eqc(k, tgt):
    return {"type": "eq", "fun": (lambda v, k=k, tgt=tgt: np.array([v[k] - tgt])),
            "jac": (lambda v, k=k: np.eye(NV)[k:k + 1])}


def meanc(tb):
    idx = [IDX["t0"], IDX["t3"], IDX["t8"]]
    e1 = np.array([E1[i // 3, 2] for i in idx])
    return {"type": "eq", "fun": lambda v: np.array([np.sum(v[idx] - e1) - 3 * tb]),
            "jac": lambda v: np.array([[1.0 if k in idx else 0.0 for k in range(NV)]])}


def run(rng, tb, p7, cap):
    box = max(cap, abs(tb), abs(p7)) + 1e-12
    v0 = random_start(rng, cap * rng.uniform(0.1, 1.0))
    for n in ("t0", "t3", "t8"):
        v0[IDX[n]] = E1[IDX[n] // 3, 2] + tb
    v0[IDX["t7"]] = E1[7, 2] + p7
    extra = [meanc(tb), eqc(IDX["t7"], E1[7, 2] + p7)]
    v, res = solve(v0, box, objL, gradL, fix=None, rounds=3, rng=rng, slack=0.0, extra=extra)
    X, L = unpack(v)
    ok, wp, ww = check_packing(X, L, tol=1e-9)
    z = chart_z(X)
    # fibre part: deviations from the pinned pose
    w = z.copy()
    w[CIDX["t7"]] -= p7
    for n in ("t0", "t3", "t8"):
        w[CIDX[n]] -= tb
    return dict(tb=tb, p7=p7, cap=cap, L_minus_U=float(L - U), genuine=bool(ok), dz=float(np.abs(z).max()),
                wfib=float(np.abs(w).max()), wargmax=CVARS[int(np.argmax(np.abs(w)))],
                meancheck=float(z[CIDX["t0"]] + z[CIDX["t3"]] + z[CIDX["t8"]] - 3 * tb),
                p7check=float(z[CIDX["t7"]] - p7), type=type_signature(X, L) if ok else None)


if __name__ == "__main__":
    radii = [float(r) for r in sys.argv[1].split(",")]
    nang, nstart = int(sys.argv[2]), int(sys.argv[3])
    capmode = sys.argv[4]
    seed = int(sys.argv[5]); out = sys.argv[6]
    rng = np.random.default_rng(seed)
    t0 = time.process_time()
    with open(out, "a") as fh:
        for r in radii:
            for ia in range(nang):
                a = 2 * np.pi * ia / nang
                tb, p7 = r * np.cos(a), r * np.sin(a)
                # sup-norm ray: scale so that max(|tb|,|p7|) = r
                sc = r / max(abs(tb), abs(p7))
                tb, p7 = tb * sc, p7 * sc
                cap = r if capmode == "r" else float(capmode)
                best = None
                for s in range(nstart):
                    rec = run(rng, tb, p7, cap)
                    if rec["genuine"] and abs(rec["meancheck"]) < 1e-7 and abs(rec["p7check"]) < 1e-7 and \
                            (best is None or rec["L_minus_U"] < best["L_minus_U"]):
                        best = rec
                if best is None:
                    best = dict(tb=tb, p7=p7, cap=cap, genuine=False)
                best["r"] = r; best["angle_deg"] = float(np.degrees(a)); best["cpu"] = time.process_time() - t0
                fh.write(json.dumps(best) + "\n"); fh.flush()
                if best.get("genuine"):
                    print("r %.3f ang %5.1f tb %+.4f p7 %+.4f  L-U %.3e  ratio %.4f  |w| %.4f (%s)" % (
                        r, np.degrees(a), tb, p7, best["L_minus_U"], best["L_minus_U"] / r, best["wfib"], best["wargmax"]),
                          flush=True)
                if best.get("genuine") and best["L_minus_U"] < -1e-9:
                    open(os.path.join(HERE, "..", "ALERT_LOCAL.txt"), "a").write(json.dumps(best) + "\n")
