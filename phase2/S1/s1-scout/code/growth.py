"""p2-s1-scout deliverable (4): growth curve g(delta) over GENUINE packings (FLOAT).

Machinery: copy of a5_break.py (a5-adversarial-review; SLSQP with one separating edge line per pair in vertex
form, lines re-chosen at each round, final all-lines support-form check of a5_model.check_packing).
Chart distance = identity-labelled anchored sup norm of the core deviation (x, y, angle mod pi/2) from E1.

mode 'dir'  : for each delta, every face (j, s) of the 39-dim chart cube, nrep random starts:
              z_j = s*delta fixed, |z|_inf <= delta, minimise L.            -> g(delta) = min over faces
mode 'fib'  : as 'dir' but with pose variables P pinned at their E1 values (fibre growth g'(delta));
              P given as a list of chart coordinate names and/or 'mean0358' / 'mean038' (block-angle mean).
Output: JSON lines, one per run (appended; restart-safe by (delta, j, s, rep) key).
"""
import sys, os, json, time
import numpy as np
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from a5_model import E1, U, CORE, NONCORE, check_packing, chart_z, pair_best, verts, angdiff
from a5_break import unpack, solve, objL, gradL, random_start, NV

CVARS = ["%s%d" % (c, i) for i in CORE for c in "xyt"]   # chart order: (x_i, y_i, t_i) per core square
CIDX = {v: k for k, v in enumerate(CVARS)}


def vidx(name):
    """chart coordinate name 'x1','t7',... -> index into the 52-vector"""
    c, i = name[0], int(name[1:])
    return 3 * i + "xyt".index(c)


# E1 contact inventory (support form) for type comparison
def contacts(X, L, tol=1e-6):
    cp = []
    for i in range(17):
        for j in range(i + 1, 17):
            if np.linalg.norm(X[i, :2] - X[j, :2]) > 1.6:
                continue
            g, line = pair_best(X, i, j)
            if g < tol:
                cp.append([i, j, list(line)])
    wl = []
    for i in range(17):
        V = verts(X, i)
        for k in range(4):
            for w, val in (("x0", V[k, 0]), ("y0", V[k, 1]), ("xL", L - V[k, 0]), ("yL", L - V[k, 1])):
                if val < tol:
                    wl.append([i, k, w])
    return cp, wl


E1_CP, E1_WL = contacts(E1, U)
E1_PAIRS = set((a, b) for a, b, _ in E1_CP)


def type_signature(X, L):
    cp, wl = contacts(X, L)
    pairs = set((a, b) for a, b, _ in cp)
    return dict(lost=sorted(E1_PAIRS - pairs), new=sorted(pairs - E1_PAIRS), ncontacts=len(pairs),
                nwall=len(wl))


def mean_constraint(names):
    idx = [vidx(n) for n in names]
    e1 = np.array([E1[i // 3, 2] for i in idx])

    def f(v):
        return np.array([np.sum(v[idx] - e1)])

    def jac(v):
        g = np.zeros((1, NV)); g[0, idx] = 1.0
        return g
    return {"type": "eq", "fun": f, "jac": jac}


PSETS = {
    "P0b": ["mean0358", "t7"],
    "P1b": ["mean0358", "t7", "x1", "y1", "t1"],
    "P2b": ["mean0358", "t7", "x1", "y1", "t1", "t6"],
    "P3": ["t0", "t3", "t5", "t8", "t7"],
}


def run_one(rng, delta, j, s, pins=(), nrounds=3):
    """z_j = s*delta, |z| <= delta, pinned pose variables; minimise L. returns record"""
    ci = CORE[j // 3]; comp = j % 3
    v0 = random_start(rng, delta * rng.uniform(0.2, 1.0))
    v0[3 * ci + comp] = E1[ci, comp] + s * delta
    extra = []
    fixes = [(j, s * delta)]
    for p in pins:
        if p.startswith("mean"):
            names = ["t%d" % int(ch) for ch in p[4:]]
            extra.append(mean_constraint(names))
        else:
            fixes.append((CORE.index(int(p[1:])) * 3 + "xyt".index(p[0]), 0.0))
    # a5 solve supports one fix; extra pins via bounds -> emulate with equality constraints
    for (jj, val) in fixes[1:]:
        k = 3 * CORE[jj // 3] + jj % 3
        tgt = E1[CORE[jj // 3], jj % 3] + val
        extra.append({"type": "eq", "fun": (lambda v, k=k, tgt=tgt: np.array([v[k] - tgt])),
                      "jac": (lambda v, k=k: np.eye(NV)[k:k + 1])})
        v0[k] = tgt
    v, res = solve(v0, delta, objL, gradL, fix=(j, s * delta), rounds=nrounds, rng=rng, slack=0.0,
                   extra=extra if extra else None)
    X, L = unpack(v)
    ok, wp, ww = check_packing(X, L, tol=1e-9)
    z = chart_z(X)
    dz = float(np.abs(z).max())
    sat = [CVARS[k] + ("+" if z[k] > 0 else "-") for k in np.argsort(-np.abs(z)) if abs(z[k]) > 0.98 * dz][:12]
    rec = dict(delta=delta, j=j, face=CVARS[j] + ("+" if s > 0 else "-"), L_minus_U=float(L - U),
               ratio=float((L - U) / dz) if dz > 0 else None, dz=dz, genuine=bool(ok), worst_pair=float(wp),
               worst_wall=float(ww), sat=sat, z=[float(a) for a in z], success=bool(res.success))
    if ok:
        rec["type"] = type_signature(X, L)
        rec["noncore"] = [[float(a) for a in X[i]] for i in NONCORE]
    return rec


if __name__ == "__main__":
    mode = sys.argv[1]
    deltas = [float(a) for a in sys.argv[2].split(",")]
    nrep = int(sys.argv[3])
    seed = int(sys.argv[4])
    out = sys.argv[5]
    pset = sys.argv[6] if len(sys.argv) > 6 else None
    pins = PSETS[pset] if pset else ()
    pinned_idx = set()
    for p in pins:
        if p.startswith("mean"):
            continue
        pinned_idx.add(CORE.index(int(p[1:])) * 3 + "xyt".index(p[0]))
    done = set()
    if os.path.exists(out):
        for line in open(out):
            r = json.loads(line)
            done.add((r["delta"], r["face"], r.get("rep", 0)))
    rng = np.random.default_rng(seed)
    t0 = time.process_time()
    with open(out, "a") as fh:
        for delta in deltas:
            for rep in range(nrep):
                for j in range(39):
                    if j in pinned_idx:
                        continue
                    for s in (1, -1):
                        face = CVARS[j] + ("+" if s > 0 else "-")
                        if (delta, face, rep) in done:
                            rng.random()
                            continue
                        try:
                            rec = run_one(rng, delta, j, s, pins=pins)
                        except Exception as e:  # keep going
                            rec = dict(delta=delta, j=j, face=face, error=str(e)[:200], genuine=False)
                        rec["rep"] = rep
                        rec["mode"] = mode
                        rec["pset"] = pset
                        rec["cpu"] = time.process_time() - t0
                        fh.write(json.dumps(rec) + "\n"); fh.flush()
                        if rec.get("genuine") and rec["L_minus_U"] < -1e-9:
                            with open(os.path.join(HERE, "..", "ALERT_LOCAL.txt"), "a") as al:
                                al.write(json.dumps(rec) + "\n")
            print("delta", delta, "done cpu %.1f" % (time.process_time() - t0), flush=True)
