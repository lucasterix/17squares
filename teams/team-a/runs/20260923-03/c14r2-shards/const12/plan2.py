"""plan2.py (NEW; PLANNING ONLY): refined-closure projection for si 12 given a set of job names
assumed complete (complete jobs in certs/*_summary.json plus the job lists given as arguments),
and, for every multiset left open, the sign vectors not covered and the candidate sub-jobs.
usage: python3 plan2.py [jobs.json ...]"""
import itertools, json, os, sys
import c14x_run as R
cells = [(0, lx, 0, ly) for lx in "01B" for ly in "12B"]
code = lambda c: f"{c[0]}{c[1]}{c[2]}{c[3]}"
avail = set()
for lvl in ("pairs", "cpairs", "triples", "ctriples"):
    p = f"certs/{lvl}_summary.json"
    if os.path.exists(p):
        for r in json.load(open(p)):
            if not r["open"]:
                avail.add(r["job"])
for f in sys.argv[1:]:
    for x in json.load(open(f)):
        avail.add(R.job_name(x[0], 12, [tuple(r) for r in x[2]], x[3]))
def names(cs, sg):
    out = set()
    lv = {2: ("pairs", "cpairs"), 3: ("triples", "ctriples")}[len(cs)]
    for perm in itertools.permutations(range(len(cs))):
        for l in lv:
            out.add(R.job_name(l, 12, [cs[p] for p in perm], [sg[p] for p in perm]))
    return out
openms = []
for ms in itertools.combinations_with_replacement(cells, 3):
    bad = []
    for sg in itertools.product((1, -1), repeat=3):
        ok = False
        for sub in list(itertools.combinations(range(3), 2)) + [(0, 1, 2)]:
            if names([ms[q] for q in sub], [sg[q] for q in sub]) & avail:
                ok = True; break
        if not ok:
            bad.append("".join("p" if g > 0 else "m" for g in sg))
    if bad:
        openms.append(("-".join(code(c) for c in ms), bad))
print("projected refined-open multisets:", len(openms))
for k, b in openms:
    print(" ", k, b)
