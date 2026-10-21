"""Fixed rational tilt grid scan of the modelled system (fat containment, walls, pokes,
poke sums, disjointness) for the five representative types.  Feasible LP points are
evaluated with myR (all atoms).  Output: scan_fixed.json (summary only)."""
import sys, os, json, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from fractions import Fraction as Fr
from multiprocessing import Pool
import joint_lp as J, myR

TYPES = [("const",0,0),("const",0,1),("const",1,1),("switch",None,0),("switch",None,1)]
N = int(sys.argv[1]) if len(sys.argv) > 1 else 10
MS = [J.MMAX * i / N for i in range(N + 1)]

def frame(m, sigma):
    return (J.c_of(m), sigma * J.a_of(m))

def job(args):
    kind, k, r, i1, s1, i2, s2 = args
    m1, m2 = MS[i1], MS[i2]
    tp = J.make_type(kind, k=k, r=r)
    t0 = time.time()
    out, st = J.decide2(tp, J.Tilt(s1, m1, m1), J.Tilt(s2, m2, m2))
    rec = dict(kind=kind, k=k, r=r, m1=str(m1), s1=s1, m2=str(m2), s2=s2, status=out[0], lps=st["lps"], secs=round(time.time()-t0,2))
    if out[0] == "feasible":
        z = out[1]
        sq1 = ((z[0], z[1]), frame(m1, s1)); sq2 = ((z[2], z[3]), frame(m2, s2))
        breaks = {0: (J.S, J.S, J.S), 1: (J.D, J.S, J.S), 2: (J.D, J.D, J.S), 3: (J.D, J.D, J.D)}[k] if kind == 'const' else (J.D, z[4], J.S)
        atoms = myR.evaluate(sq1, sq2, r, breaks)
        bad = myR.violated(atoms)
        rec["point"] = [str(t) for t in z]
        rec["labels"] = out[2]
        rec["myR_violated"] = [(b["name"], str(b["excess"]), float(b["excess"])) for b in bad]
        rec["myR_total"] = float(myR.total_excess(atoms))
    return rec

if __name__ == "__main__":
    jobs = []
    for kind, k, r in TYPES:
        for i1 in range(N + 1):
            for s1 in (1, -1):
                for i2 in range(N + 1):
                    for s2 in (1, -1):
                        if kind == "const" and (s1, i1) > (s2, i2):
                            continue   # square swap symmetry
                        jobs.append((kind, k, r, i1, s1, i2, s2))
    print("jobs:", len(jobs), flush=True)
    t0 = time.time()
    out = []
    with Pool(10) as pool:
        for n, rec in enumerate(pool.imap_unordered(job, jobs, chunksize=2)):
            out.append(rec)
            if rec["status"] == "feasible":
                print("FEASIBLE", rec["kind"], rec["k"], rec["r"], rec["m1"], rec["s1"], rec["m2"], rec["s2"], "myR viol:", len(rec["myR_violated"]), "total %.3g" % rec["myR_total"], flush=True)
            if (n + 1) % 100 == 0:
                print("done", n + 1, "of", len(jobs), "%.0fs" % (time.time() - t0), flush=True)
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(out, open(os.path.join(here, "scan_fixed.json"), "w"), indent=0)
    feas = [r for r in out if r["status"] == "feasible"]
    print("total", len(out), "feasible", len(feas), "time %.0fs" % (time.time() - t0))
