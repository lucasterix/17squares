"""need.py (run 04, NEW; PLANNING ONLY): for every refined-open multiset of si 12, each uncovered
sign vector with its alternative sub-jobs that have been RUN but are incomplete (or not run)."""
import itertools, json, os, sys
import c14x_run as R
cells = [(0, lx, 0, ly) for lx in "01B" for ly in "12B"]
code = lambda c: f"{c[0]}{c[1]}{c[2]}{c[3]}"
st = {}
for lvl in ("pairs", "cpairs", "triples", "ctriples"):
    p = f"certs/{lvl}_summary.json"
    if os.path.exists(p):
        for r in json.load(open(p)):
            st[r["job"]] = len(r["open"])
def names(cs, sg):
    out = set()
    lv = {2: ("pairs", "cpairs"), 3: ("triples", "ctriples")}[len(cs)]
    for perm in itertools.permutations(range(len(cs))):
        for l in lv:
            out.add(R.job_name(l, 12, [cs[p] for p in perm], [sg[p] for p in perm]))
    return out
for ms in itertools.combinations_with_replacement(cells, 3):
    rows = []
    for sg in itertools.product((1, -1), repeat=3):
        alts = []; ok = False
        for sub in list(itertools.combinations(range(3), 2)) + [(0, 1, 2)]:
            for n in names([ms[q] for q in sub], [sg[q] for q in sub]):
                if n in st:
                    if st[n] == 0: ok = True
                    else: alts.append(f"{n}({st[n]})")
        if not ok:
            rows.append("".join("p" if g > 0 else "m" for g in sg) + ":" + (",".join(sorted(set(alts))) or "NONE"))
    if rows:
        print("-".join(code(c) for c in ms)); [print("   ", r) for r in rows]
