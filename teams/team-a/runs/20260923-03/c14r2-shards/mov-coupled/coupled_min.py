"""coupled_min.py -- from certs/verify.json and closure_report.json: a small (greedy) set of
coupled sub-pair families (each = its four sign jobs, or fewer where a complete single closes a
sign) that, together with the decoupled verified jobs, closes every multiset of this shard that
the decoupled jobs leave open.  Writes coupled_minimal.json (job names) for the non-author
coupled-row kernel."""
import json, os, sys, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from c14x_run import job_name
vj = json.load(open(os.path.join(HERE, "certs", "verify.json")))
cr = json.load(open(os.path.join(HERE, "closure_report.json")))["per_structure"]
def jc(level, si, regs, sg):
    j = vj["jobs"].get(job_name(level, si, regs, sg))
    return bool(j and j["complete"])
def fam(si, rs):
    """coupled jobs needed for sub-pair rs, or None if not closable with coupled+decoupled+singles"""
    jobs = []
    for sg in itertools.product((1, -1), repeat=2):
        if jc("mpairs", si, rs, sg) or any(jc("msingles", si, (r,), (g,)) for r, g in zip(rs, sg)):
            continue
        if jc("mcpairs", si, rs, sg):
            jobs.append(job_name("mcpairs", si, rs, sg))
        else:
            return None
    return jobs
chosen = {}
for si, d in cr.items():
    si = int(si)
    todo = [[tuple(r) for r in m] for m in d["open_decoupled_list"]]
    while todo:
        cand = {}
        for m in todo:
            for a, b in ((0, 1), (0, 2), (1, 2)):
                rs = (m[a], m[b])
                f = fam(si, rs)
                if f is not None:
                    cand.setdefault(rs, [f, 0])[1] += 1
        best = max(cand.items(), key=lambda kv: (kv[1][1], -len(kv[1][0])))
        rs, (f, _) = best
        chosen[(si, rs)] = f
        todo = [m for m in todo if not any((m[a], m[b]) == rs for a, b in ((0, 1), (0, 2), (1, 2)))]
jobs = sorted(j for f in chosen.values() for j in f)
for (si, rs), f in chosen.items():
    print(si, "+".join("".join(map(str, r)) for r in rs), len(f), "jobs")
print("minimal coupled jobs:", len(jobs))
json.dump(jobs, open(os.path.join(HERE, "coupled_minimal.json"), "w"), indent=0)
