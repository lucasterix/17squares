"""worklist.py (shard moving-2, discovery/bookkeeping only; not evidence).
Builds the --select file of pair multisets needed by the open triple multisets of this
shard's structures, from the producer's verified closure (information only; the
verifier recomputes the closure from certificates)."""
import itertools, json, sys
MINE = [2,5,15,22,29,30,41,53,54,58,74,76,90,118,122,135,137,138,139,143,147,153,158,161,164,165,166,168,174,177,182,183]
vj = json.load(open(sys.argv[1]))
ss = {r["job"]: r for r in json.load(open("certs/msingles_summary.json"))}
def jn(si, r, g):
    return f"msingles_{si:02d}_{r[0]}{r[1]}{r[2]}{r[3]}_{'p' if g > 0 else 'm'}"
sel = []; njobs = 0; per = {}
for c in vj["closure_moving"]:
    si = c["si"]
    if si not in MINE:
        continue
    pairs = set()
    for ms in c["open_multisets"]:
        ms = [tuple(r) for r in ms]
        for a, b in ((0, 1), (0, 2), (1, 2)):
            pairs.add(tuple(sorted((ms[a], ms[b]))))
    nj = 0
    for p in sorted(pairs):
        k = 0
        for sg in itertools.product((1, -1), repeat=2):
            if all(ss[jn(si, p[q], sg[q])]["open"] for q in range(2)):
                k += 1
        if k:
            sel.append([si, [list(r) for r in p]]); nj += k
    per[si] = (len(c["open_multisets"]), len(pairs), nj); njobs += nj
json.dump(sel, open(sys.argv[2], "w"))
for si in MINE:
    print(si, "open3", per[si][0], "pairs", per[si][1], "jobs", per[si][2])
print("selected pair multisets", len(sel), "pair jobs", njobs)
