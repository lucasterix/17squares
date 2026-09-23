"""shard_plan.py (shard const-1, NEW, planning only -- float screen data, not evidence):
from the screens (logs/screen_pairs.json, logs/screen_cpairs.json) decide which open
triples of the verifier closure cannot be closed by any pair sub-multiset, assuming every
non-feasible pair sign-job completes.  Prints the triples and writes jobs_triples.json."""
import itertools
import json
import sys
import c14x_run as R

vj = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "../../c14-struct-decide/certs/verify.json"))
only = [12, 13, 15, 18, 19]
ss = {r["job"]: r for r in json.load(open("certs/singles_summary.json"))}
feas = {}
for f in ("logs/screen_pairs.log", "logs/screen_cpairs_part1.log", "logs/screen_cpairs_part2.log"):
    try:
        for line in open(f):
            w = line.split()
            if len(w) >= 4 and w[3] in ("FEAS", "nofeas"):
                feas[w[0]] = (w[3] == "FEAS")
    except OSError:
        pass


def fmt(r):
    return (r[0], r[2]) if (r[1] == "*" and r[3] == "*") else tuple(r)


def single_done(si, r, g):
    return not ss[R.job_name("singles", si, (r,), (g,))]["open"]


def pair_ok(si, a, b):
    for sg in itertools.product((1, -1), repeat=2):
        if single_done(si, a, sg[0]) or single_done(si, b, sg[1]):
            continue
        n1 = R.job_name("pairs", si, (a, b), sg)
        n2 = R.job_name("cpairs", si, (a, b), sg)
        if feas.get(n1, True) and feas.get(n2, True):
            return False
    return True


out = []
for c in vj["closure"]:
    si = c["si"]
    if si not in only:
        continue
    need = []
    for ms in c["open_multisets"]:
        ms = [fmt(r) for r in ms]
        if any(pair_ok(si, ms[a], ms[b]) for a, b in ((0, 1), (0, 2), (1, 2))):
            continue
        need.append(ms)
    print(si, "open", len(c["open_multisets"]), "need triple jobs:", len(need))
    for ms in need:
        sgs = [sg for sg in itertools.product((1, -1), repeat=3)
               if not any(single_done(si, ms[q], sg[q]) for q in range(3))]
        print("   ", "-".join(R.reg_code(r) for r in ms), len(sgs), "sign jobs")
        for sg in sgs:
            out.append(["triples", si, [list(r) for r in ms], list(sg), 9])
json.dump(out, open("jobs_triples_plan.json", "w"))
print("triple sign-jobs:", len(out))
