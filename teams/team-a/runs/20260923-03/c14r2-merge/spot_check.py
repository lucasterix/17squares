"""spot_check.py -- c14r2-merge: re-run BOTH kernels on a deterministic random sample of UNCHANGED base
jobs, to test the reuse of the cbdaffe per-job results (seed_kA.py for kernel A, c14-merge/certs/verify.json
for kernel B) on bytes that r2_integrity.py showed unchanged.

  build   : spot/view/ = hard links of the sampled complete base pairs/mpairs/cpairs jobs + all singles of
            their structures; filtered summaries (records identical to the merged ones).  Sample:
            random.Random(20260924), 30 constant pairs, 60 mpairs, 6 cpairs.
  compare : kernel A (spot/kA_out, via kA_run.py) vs kA_out seeded records; kernel B (spot/view/verify.json)
            vs c14-merge/certs/verify.json: complete flag and exact leaf counts must be identical.
Run: python3 spot_check.py build ; python3 kA_run.py singles 2 spot/view spot/kA_out ; ... msingles, pairs,
     mpairs ; C14X_VERIFY_PROCS=2 python3 kernelB/c14x_verify.py spot/view ; python3 spot_check.py compare
"""
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from r2_closure import merged_jobs, jl, BASEM  # noqa: E402

SPOT = os.path.join(HERE, "spot")
VIEW = os.path.join(SPOT, "view")


def build():
    jobs = merged_jobs()
    rng = random.Random(20260924)
    pick = []
    for lv, k in (("pairs", 30), ("mpairs", 60), ("cpairs", 6)):
        cand = sorted(j for j, (l, r, ch) in jobs.items() if l == lv and not ch and not r.get("open")
                      and os.path.exists(os.path.join(HERE, "certs", j + ".jsonl.gz")))
        pick += [(lv, j) for j in rng.sample(cand, min(k, len(cand)))]
    os.makedirs(VIEW)
    by = {}
    sis = {"": set(), "m": set()}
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
    print({lv: len(v) for lv, v in by.items()})


def compare():
    bad = []
    seeded = {}
    for lv in ("singles", "msingles", "pairs", "mpairs"):
        seeded.update(jl(os.path.join(HERE, "kA_out", lv + ".jsonl")))
    n = 0
    for lv in ("singles", "msingles", "pairs", "mpairs"):
        for j, r in jl(os.path.join(SPOT, "kA_out", lv + ".jsonl")).items():
            s = seeded[j]
            n += 1
            for k in ("complete", "leaves", "boxes", "FAIL"):
                if r.get(k) != s.get(k):
                    bad.append(("A", j, k, r.get(k), s.get(k)))
    base = json.load(open(os.path.join(BASEM, "certs", "verify.json")))["jobs"]
    rep = json.load(open(os.path.join(VIEW, "verify.json")))
    nb = 0
    for j, r in rep["jobs"].items():
        nb += 1
        for k in ("complete", "leaves", "boxes", "checked"):
            if r.get(k) != base[j].get(k):
                bad.append(("B", j, k, r.get(k), base[j].get(k)))
    print("kernel A jobs compared", n, "| kernel B jobs compared", nb, "| kernel B failures", len(rep["fail"]))
    for b in bad[:20]:
        print("  MISMATCH", b)
    print("SPOT CHECK PASS" if not bad and not rep["fail"] and n and nb else "SPOT CHECK FAIL")


if __name__ == "__main__":
    {"build": build, "compare": compare}[sys.argv[1]]()
