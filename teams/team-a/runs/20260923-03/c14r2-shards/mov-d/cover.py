"""cover.py (mov-d shard, information only): greedy choice of pair combos whose completion
would close the remaining open 3-multisets (decoupled closure).  Adapted from
c14-shards/moving-0/cover.py: candidates whose float centre test was feasible for some sign in
the discovery files disc_pairs_<si>.jsonl are excluded (they cannot complete decoupled), and
combos already attempted and incomplete are excluded unless --retry.
Cost proxy = sum over sign combos of |F(a,s)|*|F(b,s')|.
usage: cover.py OUT --si a,b [--max N] [--retry]"""
import itertools, json, os, sys
import plan as P, c14x_run as R
out = sys.argv[1]
maxsize = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 10**9
only = [int(x) for x in sys.argv[sys.argv.index("--si") + 1].split(",")]
retry = "--retry" in sys.argv
feas = set()
for si in only:
    p = "disc_pairs_%d.jsonl" % si
    if os.path.exists(p):
        for l in open(p):
            r = json.loads(l)
            if r["feasible_centres"]:
                feas.add((si, tuple(tuple(x) for x in r["regions"])))
def cost(si, a, b):
    c = 0; tried = False
    for sg in itertools.product((1, -1), repeat=2):
        if P.scomplete(si, a, sg[0]) or P.scomplete(si, b, sg[1]):
            continue
        r = P.mp.get(R.job_name("mpairs", si, (a, b), sg))
        if r is not None and r["open"]:
            tried = True
        if r is not None and not r["open"]:
            continue
        c += len(P.ms[R.job_name("msingles", si, (a,), (sg[0],))]["open"]) * len(P.ms[R.job_name("msingles", si, (b,), (sg[1],))]["open"])
    return c, tried
sel = []
for si in only:
    cells, openc, tr = P.analyse(si)
    tr = [set(itertools.combinations(t, 2)) for t in tr]
    cand = {}
    for t in tr:
        for e in t:
            if e not in cand and (si, e) not in feas:
                c, tried = cost(si, *e)
                if (retry or not tried) and c <= maxsize and not P.fam_closed(si, e):
                    cand[e] = c
    chosen = []; left = list(tr)
    while left:
        best = None
        for e, c in cand.items():
            hits = sum(1 for t in left if e in t)
            if hits and (best is None or hits / max(c, 1) > best[0]):
                best = (hits / max(c, 1), e)
        if best is None:
            break
        e = best[1]; chosen.append(e); del cand[e]
        left = [t for t in left if e not in t]
    for a, b in chosen:
        sel.append([si, [list(a), list(b)]])
    print(si, "open3", len(tr), "chosen", len(chosen), [R.reg_code(a) + "-" + R.reg_code(b) for a, b in chosen], "uncoverable", len(left))
json.dump(sel, open(out, "w"))
print(len(sel), "combos")
