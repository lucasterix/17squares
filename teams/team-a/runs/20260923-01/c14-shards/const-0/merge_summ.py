"""merge_summ.py -- shard const-0 helper: move per-job summaries certs/<job>.summary.json
(written by `c14x_run.py batch`) and symm_staged/<job>.summary.json (c14x_symm.py) into
certs/<level>_summary.json, as c14x_run.main's collect() does.  Run only while no driver
of that level is running.  Usage: python3 merge_summ.py"""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(HERE, "certs")
files = sorted(glob.glob(os.path.join(C, "*.summary.json")) + glob.glob(os.path.join(HERE, "symm_staged", "*.summary.json")))
by = {}
for f in files:
    r = json.load(open(f))
    lvl = r["job"].split("_")[0]
    assert os.path.exists(os.path.join(C, r["job"] + ".jsonl.gz")), r["job"]
    by.setdefault(lvl, []).append((f, r))
for lvl, lst in by.items():
    sp = os.path.join(C, f"{lvl}_summary.json")
    assert os.stat(sp).st_nlink == 1 if os.path.exists(sp) else True, "summary is a hard link"
    done = {}
    if os.path.exists(sp):
        done = {r["job"]: r for r in json.load(open(sp))}
    for f, r in lst:
        done[r["job"]] = r
    with open(sp, "w") as fh:
        json.dump(sorted(done.values(), key=lambda r: r["job"]), fh, indent=0)
    for f, r in lst:
        os.remove(f)
    print(lvl, "merged", len(lst), "total", len(done))
