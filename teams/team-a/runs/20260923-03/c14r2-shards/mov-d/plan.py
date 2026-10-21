"""plan.py (mov-d shard, information only; not part of any certificate).
Adapted from c14-shards/moving-0/plan.py (S changed to [4,136]; decoupled closure by default:
coupled levels count only with --coupled).  Reads certs/<level>_summary.json."""
import itertools, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_run as R
import c14x_tile as TT
S = [4, 136]
C = os.path.join(HERE, "certs")
COUPLED = "--coupled" in sys.argv
def load(n):
    p = os.path.join(C, n)
    if not os.path.exists(p):
        return {}
    for _ in range(20):
        try:
            return {r["job"]: r for r in json.load(open(p))}
        except ValueError:
            time.sleep(0.5)
    raise RuntimeError("cannot read " + p)
def reload():
    global ms, mp, mc, mt, mct
    ms = load("msingles_summary.json"); mp = load("mpairs_summary.json"); mc = load("mcpairs_summary.json")
    mt = load("mtriples_summary.json"); mct = load("mctriples_summary.json")
reload()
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
        if not COUPLED: lv = lv[:1]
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
def pairstat(si, a, b):
    out = []
    for sg in itertools.product((1, -1), repeat=2):
        nm = "".join("p" if g > 0 else "m" for g in sg)
        if scomplete(si, a, sg[0]) or scomplete(si, b, sg[1]):
            out.append(nm + ":S"); continue
        r = mp.get(R.job_name("mpairs", si, (a, b), sg))
        if r is None: out.append(nm + ":-")
        elif r["open"]: out.append(nm + ":I%d/%ds" % (len(r["open"]), r["secs"]))
        else: out.append(nm + ":C")
    return " ".join(out)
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
        if "-v" in sys.argv:
            for a, b in itertools.combinations_with_replacement(openc, 2):
                if fam_closed(si, (a, b)): continue
                hits = sum(1 for t in tr if a in t and b in t and (a != b or t.count(a) >= 2))
                if hits:
                    print("   pair", R.reg_code(a), R.reg_code(b), "open3-hits", hits, pairstat(si, a, b))
    print("total open 3-multisets", tot)
