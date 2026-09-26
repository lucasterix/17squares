"""rv-strut4: GLOBAL COUNTEREXAMPLE SEARCH (FLOAT) for Theorem 1 of strut4_lemma.tex, own code.

Minimise h = -v8.(P_{16,1} - a8) over the relaxed model of the theorem:
  poses of the seven core squares 8,16,5,0,12,3,11 free in their E1 delta-boxes (centre max-norm, angle),
  Q = (x, y, theta) with centre in [5/2,39/10] x [27/20,57/20], theta in Theta (window), uB.(aQ - a8^E1) >= umin,
  Q interior-disjoint from each of the seven squares.
Disjointness is handled by a separating-line assignment: for each pair one of the 8 edge lines is chosen and the
smooth constraint "all 4 vertices of the other square beyond that line" is imposed (stronger than disjointness, so
every feasible point of the subproblem is a genuine configuration). The assignment is re-chosen from the current
iterate (line with the largest separation value) in 4 rounds; random restarts include random line assignments and
random starting poses of Q (angle over the whole window). Final validation with ALL lines (vertex form).
Any validated configuration with h < 3/2 - 1e-9 would refute the theorem for that domain.
Usage: counterex.py delta umin thlo thhi nstarts seed
"""
import sys, json, math, time
import numpy as np
from scipy.optimize import minimize
E1PATH = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json"
_d = json.load(open(E1PATH))
E1 = {}
for s in _d["squares"]:
    x, y, c, sn = s["float"]
    E1[s["i"]] = np.array([x, y, math.atan2(sn, c)])
THB = E1[8][2]; UB = np.array([math.cos(THB), math.sin(THB)])
CORE = [8, 16, 5, 0, 12, 3, 11]
EPS = [(1, 1), (-1, 1), (-1, -1), (1, -1)]


def verts(p):
    c, s = math.cos(p[2]), math.sin(p[2])
    u = np.array([c, s]); v = np.array([-s, c])
    return [p[:2] + (e1 * u + e2 * v) / 2 for e1, e2 in EPS], [u, v, -u, -v]


def line_val(o, m, q):
    """min over vertices of q of n_{o,m}.(p - a_o) - 1/2 (>= 0 iff line (o,m) separates q)."""
    Vq, _ = verts(q); _, No = verts(o)
    n = No[m]
    return min(n @ (p - o[:2]) for p in Vq) - 0.5


def all_lines(P, Q):
    return [line_val(P, m, Q) for m in range(4)] + [line_val(Q, m, P) for m in range(4)]


def unpack(v):
    poses = {s: E1[s] + v[3 * i:3 * i + 3] for i, s in enumerate(CORE)}
    poses[4] = v[21:24].copy()
    return poses


def hval(poses):
    V16, _ = verts(poses[16]); P = V16[1]; p8 = poses[8]
    n8 = np.array([math.sin(p8[2]), -math.cos(p8[2])])
    return n8 @ (P - p8[:2])


def run(delta, umin, thlo, thhi, nstarts, seed):
    rng = np.random.default_rng(seed)
    bounds = [(-delta, delta)] * 21 + [(2.5, 3.9), (1.35, 2.85), (thlo, thhi)]
    best = None; nvalid = 0; hist = []
    for st in range(nstarts):
        v = np.zeros(24)
        v[:21] = rng.uniform(-delta, delta, 21)
        # start Q near E1's square 4, random slide and angle
        v[21:23] = E1[4][:2] + rng.normal(0, 0.15, 2)
        v[23] = rng.uniform(thlo, thhi) if rng.random() < 0.5 else THB + rng.normal(0, 0.1)
        v[23] = min(max(v[23], thlo), thhi)
        assign = None
        for rd in range(5):
            poses = unpack(v)
            if assign is None or rd > 0:
                assign = {}
                for s in CORE:
                    vals = all_lines(poses[s], poses[4])
                    if rd == 0 and rng.random() < 0.3:
                        assign[s] = int(rng.integers(0, 8))
                    else:
                        assign[s] = int(np.argmax(vals))
            cons = []
            for s in CORE:
                k = assign[s]
                if k < 4:
                    cons.append({"type": "ineq", "fun": (lambda w, s=s, k=k: line_val(unpack(w)[s], k, unpack(w)[4]))})
                else:
                    cons.append({"type": "ineq", "fun": (lambda w, s=s, k=k: line_val(unpack(w)[4], k - 4, unpack(w)[s]))})
            cons.append({"type": "ineq", "fun": lambda w: UB @ (w[21:23] - E1[8][:2]) - umin})
            try:
                res = minimize(lambda w: hval(unpack(w)), v, method="SLSQP", bounds=bounds, constraints=cons,
                               options={"maxiter": 300, "ftol": 1e-13})
                v = np.clip(res.x, [b[0] for b in bounds], [b[1] for b in bounds])
            except Exception:
                break
        poses = unpack(v)
        margins = [max(all_lines(poses[s], poses[4])) for s in CORE]
        u = UB @ (poses[4][:2] - E1[8][:2])
        ok = min(margins) >= -1e-12 and u >= umin - 1e-12
        h = hval(poses)
        if ok:
            nvalid += 1
            hist.append(h)
            if best is None or h < best["h"]:
                best = {"h": float(h), "u": float(u), "phi_deg": float(math.degrees(poses[4][2] - poses[8][2])),
                        "min_margin": float(min(margins)), "Q": poses[4].tolist(),
                        "poses": {str(s): poses[s].tolist() for s in CORE}, "start": st}
    return best, nvalid, hist


if __name__ == "__main__":
    delta, umin, thlo, thhi = map(float, sys.argv[1:5]); nstarts = int(sys.argv[5]); seed = int(sys.argv[6])
    t0 = time.process_time()
    best, nvalid, hist = run(delta, umin, thlo, thhi, nstarts, seed)
    hs = sorted(hist)
    print(json.dumps({"delta": delta, "umin": umin, "theta": [thlo, thhi], "nstarts": nstarts, "valid": nvalid,
                      "best": best, "h_quantiles": [hs[0], hs[len(hs) // 10], hs[len(hs) // 2]] if hs else None,
                      "n_below_1.5": int(sum(1 for h in hs if h < 1.5 - 1e-9)), "cpu_s": round(time.process_time() - t0, 1)}))
