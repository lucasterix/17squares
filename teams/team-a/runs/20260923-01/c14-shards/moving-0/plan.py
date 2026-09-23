"""plan.py (moving-0 shard, information only; not part of any certificate).
For each assigned moving-hole structure: open cells (single jobs with a nonempty F-domain for
some sign), the open 3-multisets after single closure, and the pair jobs whose completion
would close them. Reads certs/msingles_summary.json, certs/mpairs_summary.json (if any),
certs/mcpairs_summary.json (if any), and the producer's unverified_jobs.json (timings only)."""
import itertools, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_run as R
import c14x_tile as TT
S = [0,4,12,14,21,28,34,49,51,69,110,113,121,131,134,136,141,145,150,152,156,160,162,163,170,176,179,184,185,187,188,189]
C = os.path.join(HERE, "certs")
def load(n):
    p = os.path.join(C, n)
    if not os.path.exists(p):
        return {}
    import time
    for _ in range(20):                       # the driver may be rewriting the file
        try:
            return {r["job"]: r for r in json.load(open(p))}
        except ValueError:
            time.sleep(0.5)
    raise RuntimeError("cannot read " + p)
ms = load("msingles_summary.json"); mp = load("mpairs_summary.json"); mc = load("mcpairs_summary.json")
mt = load("mtriples_summary.json"); mct = load("mctriples_summary.json")
try:
    UV = {r["job"]: r for r in json.load(open(os.path.join(HERE, "../../c14-struct-decide/certs/unverified_jobs.json")))}
except Exception:
    UV = {}
sts = TT.load_patterns()
def scomplete(si, c, g):
    r = ms.get(R.job_name("msingles", si, (c,), (g,)))
    return r is not None and not r["open"]
def jdone(level, si, rs, sg):
    d = {"mpairs": mp, "mcpairs": mc, "mtriples": mt, "mctriples": mct}[level]
    r = d.get(R.job_name(level, si, rs, sg))
    return r is not None and not r["open"]
def fam_closed(si, rs):
    N = len(rs)
    for sg in itertools.product((1, -1), repeat=N):
        if N == 1:
            if not scomplete(si, rs[0], sg[0]): return False
            continue
        if any(scomplete(si, rs[q], sg[q]) for q in range(N)): continue
        lv = ("mpairs", "mcpairs") if N == 2 else ("mtriples", "mctriples")
        if any(jdone(l, si, rs, sg) for l in lv): continue
        return False
    return True
def analyse(si):
    st = sts[si]
    cells = R.elabeled_regions(st)
    openc = [c for c in cells if not fam_closed(si, (c,))]
    tr = [ms3 for ms3 in itertools.combinations_with_replacement(openc, 3)
          if not any(fam_closed(si, (ms3[a], ms3[b])) for a, b in ((0, 1), (0, 2), (1, 2))) and not fam_closed(si, ms3)]
    return cells, openc, tr
if __name__ == "__main__":
    tot = 0
    for si in S:
        cells, openc, tr = analyse(si)
        tot += len(tr)
        det = []
        for c in openc:
            fs = [len(ms[R.job_name("msingles", si, (c,), (g,))]["open"]) for g in (1, -1)]
            det.append(R.reg_code(c) + ":" + "/".join(map(str, fs)))
        print(si, "cells", len(cells), "open", len(openc), "open3", len(tr), " ".join(det))
    print("total open 3-multisets", tot)
