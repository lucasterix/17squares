"""kB_views.py -- c14r2-merge: split the kernel-B (producer verifier) work on NEW or CHANGED jobs into
restartable chunks ("views").  Each view kB_views/<name>/ holds HARD LINKS of the merged certs/ files
of its jobs plus ALL single jobs of the structures involved (they define the F-domains), and NEW
filtered <level>_summary.json files whose records are byte-for-byte the merged records.  Kernel B
(kernelB/c14x_verify.py, byte-identical, sha256 930223c9...) is then run unchanged on each view
(kB_run.sh), and its report is copied to kB_out/<name>.json.  A job's verification depends only on
its certificate file, its summary record and the F-domains of its singles, all identical in the view,
so the union of the view reports equals kernel B's verdicts on the merged set for those jobs.
Jobs whose merged record and file equal the cbdaffe base are covered by c14-merge/certs/verify.json.
Usage: /opt/homebrew/bin/python3 kB_views.py   (refuses to overwrite an existing view)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from r2_closure import merged_jobs  # noqa: E402

CERTS = os.path.join(HERE, "certs")
TARGET = 5_500_000      # leaves per view (summary farkas_leaves), about 20 min at 2 procs


def main():
    jobs = merged_jobs()
    todo = {}
    for j, (lv, r, ch) in jobs.items():
        if ch and not lv.endswith("singles"):
            todo[j] = (lv, r)
    groups = [("const12", lambda lv, r: not lv.startswith("m")),
              ("m30_138", lambda lv, r: lv.startswith("m") and r["si"] in (30, 138)),
              ("m166_168_182_185", lambda lv, r: lv.startswith("m") and r["si"] in (166, 168, 182, 185)),
              ("mcoupled", lambda lv, r: lv.startswith("m") and r["si"] in (8, 111, 112, 120, 123, 155, 186)),
              ("m4_136", lambda lv, r: lv.startswith("m") and r["si"] in (4, 136))]
    views = []
    rest = dict(todo)
    for name, pred in groups:
        sel = [(j, lv, r) for j, (lv, r) in rest.items() if pred(lv, r)]
        for j, _, _ in sel:
            del rest[j]
        sel.sort(key=lambda t: -(0 if t[2].get("open") else t[2].get("farkas_leaves", 0)))
        bins = []
        for t in sel:
            w = 0 if t[2].get("open") else t[2].get("farkas_leaves", 0)
            for b in bins:
                if b[0] + w <= TARGET:
                    b[0] += w
                    b[1].append(t)
                    break
            else:
                bins.append([w, [t]])
        for k, (w, items) in enumerate(bins):
            views.append((f"{name}_{k}", w, items))
    if rest:
        sys.exit(f"unassigned jobs: {sorted(rest)[:5]}")
    os.makedirs(os.path.join(HERE, "kB_views"), exist_ok=True)
    plan = []
    for name, w, items in views:
        d = os.path.join(HERE, "kB_views", name)
        if os.path.exists(d):
            sys.exit(f"view {name} exists")
        os.makedirs(d)
        by_level = {}
        sis = {}
        for j, lv, r in items:
            by_level.setdefault(lv, []).append(r)
            sis.setdefault("m" if lv.startswith("m") else "", set()).add(r["si"])
        for pre, ss in sis.items():
            for r in json.load(open(os.path.join(CERTS, pre + "singles_summary.json"))):
                if r["si"] in ss:
                    by_level.setdefault(pre + "singles", []).append(r)
        for lv, recs in by_level.items():
            # keep the merged file order
            order = [r["job"] for r in json.load(open(os.path.join(CERTS, lv + "_summary.json")))]
            pos = {j: i for i, j in enumerate(order)}
            recs.sort(key=lambda r: pos[r["job"]])
            with open(os.path.join(d, lv + "_summary.json"), "w") as fh:
                json.dump(recs, fh)
            for r in recs:
                f = os.path.join(CERTS, r["job"] + ".jsonl.gz")
                if os.path.exists(f):
                    os.link(f, os.path.join(d, r["job"] + ".jsonl.gz"))
        plan.append({"view": name, "leaves": w, "jobs": len(items),
                     "levels": {lv: len(v) for lv, v in by_level.items()}})
        print(name, "leaves", w, "jobs", len(items), {lv: len(v) for lv, v in by_level.items()}, flush=True)
    json.dump(plan, open(os.path.join(HERE, "kB_views_plan.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
