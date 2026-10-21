"""mincover.py (information only): exact minimum-cost set of pair combos whose completion
closes all open 3-multisets of SI (decoupled), excluding centre-feasible pairs (discovery
files).  Cost of a pair = number of its sign jobs not yet complete (weight per cell optional).
usage: mincover.py SI OUT [--heavy CELL=W,...]"""
import itertools, json, os, sys
import plan as P, c14x_run as R
si = int(sys.argv[1]); out = sys.argv[2]
heavy = {}
if "--heavy" in sys.argv:
    for kv in sys.argv[sys.argv.index("--heavy") + 1].split(","):
        k, v = kv.split("="); heavy[k] = float(v)
feas = set()
for l in open("disc_pairs_%d.jsonl" % si):
    r = json.loads(l)
    if r["feasible_centres"]:
        feas.add(tuple(tuple(x) for x in r["regions"]))
cells, openc, tr = P.analyse(si)
pairs = sorted(set(e for t in tr for e in itertools.combinations(t, 2)))
def cost(e):
    n = 0
    for sg in itertools.product((1, -1), repeat=2):
        if P.scomplete(si, e[0], sg[0]) or P.scomplete(si, e[1], sg[1]) or P.jdone("mpairs", si, e, sg):
            continue
        n += 1
    w = max(heavy.get(R.reg_code(e[0]), 1.0), heavy.get(R.reg_code(e[1]), 1.0))
    return n * w
cand = [e for e in pairs if e not in feas]
tsets = [set(itertools.combinations(t, 2)) for t in tr]
best = [float("inf"), None]
cand.sort(key=lambda e: -sum(1 for t in tsets if e in t))
def rec(i, chosen, c):
    if c >= best[0]:
        return
    left = [t for t in tsets if not (t & chosen)]
    if not left:
        best[0] = c; best[1] = set(chosen); return
    if i >= len(cand):
        return
    # branch on a pair of the first uncovered triple
    t = left[0]
    opts = [e for e in cand if e in t]
    for e in opts:
        rec(i, chosen | {e}, c + cost(e))
rec(0, set(), 0.0)
sel = [[si, [list(a), list(b)]] for a, b in sorted(best[1])]
json.dump(sel, open(out, "w"))
print("min cost", best[0], "pairs", len(sel), [R.reg_code(a) + "-" + R.reg_code(b) + ":%g" % cost((a, b)) for a, b in sorted(best[1])])
