"""xa_bb.py -- adversary's own branch and bound for  m_W(t) >= theta  (xaudit-rd-area).

Certified statement for one job (weight file WF, tangent interval [M1, M2], theta):
   for every t with tan t in [M1, M2] (orientation +t) and every centre z in o + [0, s/2]^2,
        I_W(z + R_t Q0) >= theta.
By the symmetry reduction (REPORT.txt, own proof) this extends to both orientations +-t and all
centres z in R^2.  Each accepted leaf (tangent cell [m1,m2], box z0 + [-r,r]^2) satisfies
I_W(K) >= theta EXACTLY for the inner square K of xa_kernel.inner_poly (Lemma IR'); children of a
split cover their parent; a leaf below the size limits that is not accepted makes the job FAIL.
Floats only decide whether to try the exact test and where to split.

Usage:  python3 xa_bb.py JOBS.txt NPROC OUTDIR
JOBS.txt lines:  NAME  WEIGHT.json  M1  M2  THETA  [RMIN TMIN]   (rationals; M2 may be 'tan:DEG'
                 meaning xa_kernel.tan_upper(DEG); RMIN/TMIN override the size limits 1e-7 / 1e-10 and
                 are used only by negative controls)
Imports only xa_kernel (own code) and the standard library.
"""
import sys, os, json, time, hashlib
from fractions import Fraction as Fr
from multiprocessing import Pool
from xa_kernel import (S, O, load_weight_json, Weight, tilt_cell, inner_poly, inner_poly_float,
                       green_integral, tan_upper)

def parse_q(v):
    if v.startswith("tan:"):
        return tan_upper(Fr(v[4:]))
    return Fr(v)

def run_job(args):
    name, wfn, M1s, M2s, ths, outdir, lims = args
    out = os.path.join(outdir, name + ".json")
    if os.path.exists(out):
        J = json.load(open(out))
        return name, J["status"], "cached"
    raw = open(wfn, "rb").read()
    X = load_weight_json(json.loads(raw))
    Wt = Weight(X)
    M1, M2, theta = parse_q(M1s), parse_q(M2s), Fr(ths)
    thf = float(theta)
    n0 = 8
    r0 = S / (4 * n0)
    stack = [(M1, M2, (O + r0 * (2 * i + 1), O + r0 * (2 * j + 1)), r0)
             for i in range(n0) for j in range(n0)]
    rmin, tmin = Fr(1, 10 ** 7), Fr(1, 10 ** 10)
    if lims:                                   # optional coarse limits (negative controls only)
        rmin, tmin = Fr(lims[0]), Fr(lims[1])
    cache = {}
    leaves = exact_calls = exact_rejects = 0
    worst = None
    fails = []
    hsh = hashlib.sha256()
    t0 = time.time()
    while stack:
        m1, m2, z0, r = stack.pop()
        key = (m1, m2)
        if key not in cache:
            T0, lam, qlo, qhi = tilt_cell(m1, m2)
            cache[key] = (T0, lam, qlo, qhi, float(T0), float(lam), float(qlo), float(qhi))
        T0, lam, qlo, qhi, T0f, lamf, qlof, qhif = cache[key]
        rf = float(r)
        Pf = inner_poly_float((float(z0[0]), float(z0[1])), rf, T0f, lamf, qlof, qhif)
        fl = green_integral(Pf, Wt, exact=False) if Pf is not None else 0.0
        if fl >= thf + 1e-12:
            P = inner_poly(z0, r, T0, lam, qlo, qhi)
            exact_calls += 1
            if P is not None:
                ex = green_integral(P, Wt, exact=True)
                if ex >= theta:
                    leaves += 1
                    hsh.update(f"{m1}|{m2}|{z0[0]}|{z0[1]}|{r};".encode())
                    if worst is None or ex < worst:
                        worst = ex
                    continue
            exact_rejects += 1
        et = (1 - lamf) / 2
        eb = rf * (1 + T0f) * qhif
        if et > eb and (m2 - m1) > tmin:
            mid = (m1 + m2) / 2
            stack.append((m1, mid, z0, r)); stack.append((mid, m2, z0, r))
        elif r > rmin:
            r2 = r / 2
            for dx in (-1, 1):
                for dy in (-1, 1):
                    stack.append((m1, m2, (z0[0] + dx * r2, z0[1] + dy * r2), r2))
        elif (m2 - m1) > tmin:
            mid = (m1 + m2) / 2
            stack.append((m1, mid, z0, r)); stack.append((mid, m2, z0, r))
        else:
            fails.append([str(m1), str(m2), float(z0[0]), float(z0[1]), str(r), fl])
            if len(fails) > 10:
                break
    res = {"name": name, "weight_file": wfn, "size_limits": [str(rmin), str(tmin)], "weight_sha256": hashlib.sha256(raw).hexdigest(),
           "M1": str(M1), "M2": str(M2), "theta": str(theta), "leaves": leaves,
           "exact_calls": exact_calls, "exact_rejects": exact_rejects,
           "worst_exact_leaf_float": (float(worst) if worst is not None else None),
           "worst_exact_ge_theta": (worst is not None and worst >= theta),
           "leaf_hash": hsh.hexdigest(), "status": "PASS" if (not fails and leaves > 0) else "FAIL",
           "fails": fails[:5], "seconds": round(time.time() - t0, 1)}
    json.dump(res, open(out, "w"), indent=1)
    return name, res["status"], res["seconds"]

if __name__ == "__main__":
    jobsfile, nproc, outdir = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    os.makedirs(outdir, exist_ok=True)
    jobs = []
    for line in open(jobsfile):
        line = line.split("#")[0].split()
        if line:
            jobs.append(tuple(line[:5]) + (outdir, tuple(line[5:7])))
    with Pool(nproc) as P:
        for name, st, sec in P.imap_unordered(run_job, jobs):
            print(f"{name}: {st} ({sec})", flush=True)
