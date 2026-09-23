"""cover.py (information only): greedy choice of pair combos (same or cross) whose completion
would close the remaining open 3-multisets of each structure.  Cost proxy = sum over sign
combos of |F(a,s)|*|F(b,s')|; a combo already attempted and incomplete (in the mpairs summary,
or listed in the skip file) is not proposed again.
usage: cover.py OUT [--max N] [--si a,b,...]"""
import itertools, json, sys
import plan as P, c14x_run as R
out = sys.argv[1]
maxsize = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 10**9
only = [int(x) for x in sys.argv[sys.argv.index("--si") + 1].split(",")] if "--si" in sys.argv else P.S
def cost(si, a, b):
    c = 0; tried = False
    for sg in itertools.product((1, -1), repeat=2):
        if P.scomplete(si, a, sg[0]) or P.scomplete(si, b, sg[1]):
            continue
        for lv, d in (("mpairs", P.mp), ("mcpairs", P.mc)):
            r = d.get(R.job_name(lv, si, (a, b), sg))
            if r is not None and r["open"]:
                tried = True
        c += len(P.ms[R.job_name("msingles", si, (a,), (sg[0],))]["open"]) * len(P.ms[R.job_name("msingles", si, (b,), (sg[1],))]["open"])
    return c, tried
sel = []
for si in only:
    cells, openc, tr = P.analyse(si)
    tr = [set(itertools.combinations(t, 2)) for t in tr]   # t is in driver (cells) order
    cand = {}
    for t in tr:
        for e in t:
            if e not in cand:
                c, tried = cost(si, *e)
                if not tried and c <= maxsize and not P.fam_closed(si, e):
                    cand[e] = c
    chosen = []
    left = list(tr)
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
    print(si, "open3", len(tr), "chosen", len(chosen), "uncoverable", len(left))
json.dump(sel, open(out, "w"))
print(len(sel), "combos")
