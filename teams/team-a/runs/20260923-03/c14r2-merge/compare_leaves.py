"""compare_leaves.py -- c14r2-merge: exact leaf counts of every NEW/CHANGED complete job under kernel A
(kA_out for pairs/mpairs, kc for triples and coupled levels) and kernel B (kB_out), plus totals and the
smallest normalised Farkas margins each kernel reports.  Any difference is listed."""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from r2_closure import merged_jobs, jl  # noqa: E402


def main():
    jobs = merged_jobs()
    ka = {}
    for lv in ("singles", "msingles", "pairs", "mpairs"):
        ka.update(jl(os.path.join(HERE, "kA_out", lv + ".jsonl")))
    kc = jl(os.path.join(HERE, "kc", "kc_out", "merged", "coupled.jsonl"))
    kb = {}
    for p in glob.glob(os.path.join(HERE, "kB_out", "*.json")):
        kb.update(json.load(open(p))["jobs"])
    diff = []
    tot = {}
    mmA = mmB = None
    n = 0
    for j, (lv, rec, ch) in jobs.items():
        if not ch or lv.endswith("singles"):
            continue
        b = kb[j]
        if not b["complete"]:
            continue
        n += 1
        base = lv[1:] if lv.startswith("m") else lv
        if base == "pairs":
            a = ka[j]
            la, ma = a.get("leaves"), a.get("minmarg")
        else:
            a = kc[j]
            la, ma = a.get("leaves"), a.get("minmarg")
        lb = b["leaves"]
        if la != lb:
            diff.append((j, la, lb))
        t = tot.setdefault(lv, [0, 0, 0])
        t[0] += 1
        t[1] += la or 0
        t[2] += lb
        if ma is not None and (mmA is None or ma < mmA):
            mmA = ma
        mb = b.get("min_norm_margin")
        if mb is not None and (mmB is None or mb < mmB):
            mmB = mb
    for lv, (c, la, lb) in sorted(tot.items()):
        print(f"{lv:10s} complete new/changed jobs {c:5d}  leaves kernel A {la:>11,d}  kernel B {lb:>11,d}")
    print("total complete new/changed jobs", n, "| leaf-count differences", len(diff))
    print("smallest normalised margin: kernel A %.3g, kernel B %.3g" % (mmA, mmB))
    for d in diff[:20]:
        print("  DIFF", d)
    print("LEAVES AGREE" if not diff else "LEAVES DIFFER")


if __name__ == "__main__":
    main()
