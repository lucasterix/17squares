"""spotc.py -- c14r2-merge: fresh re-check, by the non-author coupled kernel copy (kc/kc_replay.py), of a
deterministic random sample of coupled/triple verdicts that were REUSED from c14r2-kernelA-coupled (seeded,
hash-pinned; see seed_kc.py), to test that reuse.
  build   : spot/viewc/ = hard links of the sampled jobs + all singles of their structures, filtered summaries.
            random.Random(424242): 4 cpairs (base), 6 mcpairs, 4 mctriples, 4 mtriples among seeded PASS jobs.
  compare : kc/kc_out/spotc/coupled.jsonl vs the seeded verdicts (verdict and exact leaf count).
Run: python3 spotc.py build ; python3 kc/kc_replay.py spot/viewc spotc 2 --dm <si list printed by build> ;
     python3 spotc.py compare
"""
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from r2_closure import merged_jobs, jl  # noqa: E402

VIEW = os.path.join(HERE, "spot", "viewc")


def build():
    jobs = merged_jobs()
    kc = jl(os.path.join(HERE, "kc", "kc_out", "merged", "coupled.jsonl"))
    rng = random.Random(424242)
    pick = []
    for lv, k in (("cpairs", 4), ("mcpairs", 6), ("mctriples", 4), ("mtriples", 4)):
        cand = sorted(j for j, r in kc.items() if r.get("level") == lv and r["verdict"] == "PASS" and "seed_from" in r
                      and r.get("leaves", 0) < 400000)
        pick += [(lv, j) for j in rng.sample(cand, min(k, len(cand)))]
    os.makedirs(VIEW)
    by, sis = {}, {"": set(), "m": set()}
    for lv, j in pick:
        by.setdefault(lv, []).append(jobs[j][1])
        sis["m" if lv.startswith("m") else ""].add(jobs[j][1]["si"])
    for pre, ss in sis.items():
        for r in json.load(open(os.path.join(HERE, "certs", pre + "singles_summary.json"))):
            if r["si"] in ss:
                by.setdefault(pre + "singles", []).append(r)
    for lv, recs in by.items():
        json.dump(recs, open(os.path.join(VIEW, lv + "_summary.json"), "w"))
        for r in recs:
            f = os.path.join(HERE, "certs", r["job"] + ".jsonl.gz")
            if os.path.exists(f):
                os.link(f, os.path.join(VIEW, r["job"] + ".jsonl.gz"))
    print({lv: len(v) for lv, v in by.items()}, "decoupled-triple si:",
          ",".join(str(jobs[j][1]["si"]) for lv, j in pick if lv == "mtriples"))


def compare():
    seed = jl(os.path.join(HERE, "kc", "kc_out", "merged", "coupled.jsonl"))
    new = jl(os.path.join(HERE, "kc", "kc_out", "spotc", "coupled.jsonl"))
    bad = [(j, r["verdict"], r.get("leaves"), seed[j]["verdict"], seed[j].get("leaves"))
           for j, r in new.items() if (r["verdict"], r.get("leaves")) != (seed[j]["verdict"], seed[j].get("leaves"))]
    print("re-checked", len(new), "reused verdicts; mismatches", len(bad))
    for b in bad:
        print("  MISMATCH", b)
    print("SPOTC PASS" if new and not bad else "SPOTC FAIL")


if __name__ == "__main__":
    {"build": build, "compare": compare}[sys.argv[1]]()
