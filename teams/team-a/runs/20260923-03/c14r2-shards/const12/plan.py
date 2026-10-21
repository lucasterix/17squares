"""plan.py (shard c14r2 const12, NEW; PLANNING ONLY, not evidence).
Reads the FLOAT screens of round-1 shard const-1 (logs/screen_pairs.log, screen_cpairs*.log;
information only) and computes, with the sign-wise refined closure, a small set of pair
sign-jobs covering as many (triple multiset, sign vector) combinations of si 12 as possible.
Writes plan_pairs.json (job list for shard_sched.py) and plan_uncovered.json."""
import glob, itertools, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
L1 = os.path.join(HERE, "../../../20260923-01/c14-shards/const-1/logs")
scr = {}
for fn in [os.path.join(L1, "screen_pairs.log")] + sorted(glob.glob(os.path.join(L1, "screen_cpairs*.log"))):
    for line in open(fn):
        w = line.split()
        if len(w) >= 4 and w[0].split("_")[1] == "12":
            scr[w[0]] = w[3]
cells = [(0, lx, 0, ly) for lx in "01B" for ly in "12B"]
code = lambda c: f"{c[0]}{c[1]}{c[2]}{c[3]}"
sgc = lambda s: "".join("p" if g > 0 else "m" for g in s)
order = {c: i for i, c in enumerate(cells)}

def pjob(level, a, b, sa, sb):
    if order[a] > order[b] or (a == b and sa < sb):
        a, b, sa, sb = b, a, sb, sa
    return f"{level}_12_{code(a)}-{code(b)}_{sgc((sa, sb))}"

def status(level, a, b, sa, sb):
    j = pjob(level, a, b, sa, sb)
    if j in scr:
        return scr[j]
    if a == b:   # same cell: the other order of the signs
        j2 = f"{level}_12_{code(a)}-{code(b)}_{sgc((sb, sa))}"
        return scr.get(j2)
    return None

combos = []   # (triple, signs)
for ms in itertools.combinations_with_replacement(cells, 3):
    for sg in itertools.product((1, -1), repeat=3):
        combos.append((ms, sg))
cand = {}
for ci, (ms, sg) in enumerate(combos):
    for a, b in ((0, 1), (0, 2), (1, 2)):
        for lvl in ("pairs", "cpairs"):
            if status(lvl, ms[a], ms[b], sg[a], sg[b]) == "nofeas":
                cand.setdefault((lvl, pjob(lvl, ms[a], ms[b], sg[a], sg[b])), set()).add(ci)
covered = set().union(*cand.values())
unc = [c for c in range(len(combos)) if c not in covered]
# greedy: prefer decoupled (cheaper, kernel-A verifiable); coupled only for what decoupled cannot cover
chosen = []
rem = set(covered)
for pref in ("pairs", "cpairs"):
    while True:
        best = max((k for k in cand if k[0] == pref), key=lambda k: len(cand[k] & rem), default=None)
        if best is None or not (cand[best] & rem):
            break
        chosen.append((best, len(cand[best] & rem)))
        rem -= cand[best]
print("combos", len(combos), "coverable by screened-nofeas pairs", len(covered), "uncovered", len(unc))
print("chosen pair sign-jobs", len(chosen), "decoupled", sum(1 for c in chosen if c[0][0] == "pairs"))
unc_ms = {}
for c in unc:
    ms, sg = combos[c]
    unc_ms.setdefault(tuple(code(x) for x in ms), []).append(sgc(sg))
for k, v in unc_ms.items():
    print("UNCOVERED", "-".join(k), v)
jobs = []
for (lvl, name), n in chosen:
    parts = name.split("_")
    rs = parts[2].split("-")
    regs = [[int(r[0]), r[1], int(r[2]), r[3]] for r in rs]
    sg = [1 if ch == "p" else -1 for ch in parts[3]]
    jobs.append([lvl, 12, regs, sg, 12, n])
json.dump(jobs, open(os.path.join(HERE, "plan_pairs.json"), "w"))
json.dump({"-".join(k): v for k, v in unc_ms.items()}, open(os.path.join(HERE, "plan_uncovered.json"), "w"), indent=0)
