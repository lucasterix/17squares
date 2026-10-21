"""make_view.py -- c14r3-moving: build a frozen verification view for both kernels (own helper; no kernel code).

Usage: /opt/homebrew/bin/python3 make_view.py VIEW WORKDIR JOB [JOB ...]
  VIEW    : name; the view is verify/VIEW/
  WORKDIR : work4 or work138 (the producer working directory holding certs/)
  JOB     : job names (level_si_cells_signs) whose records are COMPLETE in WORKDIR/certs/<level>_summary.json
The view holds (as byte COPIES, never hard links): the msingles records and certificate files of the structures
used (records from the merged msingles_summary.json copy; files from c14r2-merge/certs, sha256 checked against
MERGED_R2_CERT_MANIFEST.json), the listed jobs' certificate files and one <level>_summary.json per level with their
records.  The sha256 of every listed job file is added to R3_CERT_MANIFEST.json (never overwritten with a
different value).
"""
import hashlib
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MERGE = os.path.normpath(os.path.join(HERE, "..", "..", "20260923-03", "c14r2-merge"))


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def main():
    view, work, jobs = sys.argv[1], sys.argv[2], sys.argv[3:]
    vd = os.path.join(HERE, "verify", view)
    assert not os.path.exists(vd), ("view exists", vd)
    os.makedirs(vd)
    wc = os.path.join(HERE, work, "certs")
    man2 = json.load(open(os.path.join(MERGE, "MERGED_R2_CERT_MANIFEST.json")))["certs"]["files"]
    mp = os.path.join(HERE, "R3_CERT_MANIFEST.json")
    man3 = json.load(open(mp)) if os.path.exists(mp) else {}
    bylevel, sis = {}, set()
    for j in jobs:
        lv = j.split("_")[0]
        recs = {r["job"]: r for r in json.load(open(os.path.join(wc, lv + "_summary.json")))}
        r = recs[j]
        assert not r["open"], ("job not complete", j)
        bylevel.setdefault(lv, []).append(r)
        sis.add(r["si"])
        dst = os.path.join(vd, j + ".jsonl.gz")
        shutil.copyfile(os.path.join(wc, j + ".jsonl.gz"), dst)
        h = sha(dst)
        assert h == sha(os.path.join(wc, j + ".jsonl.gz"))
        assert man3.get(j + ".jsonl.gz", h) == h, ("manifest conflict", j)
        man3[j + ".jsonl.gz"] = h
    for lv, recs in bylevel.items():
        json.dump(sorted(recs, key=lambda x: x["job"]), open(os.path.join(vd, lv + "_summary.json"), "w"), indent=0)
    ms = [r for r in json.load(open(os.path.join(wc, "msingles_summary.json"))) if r["si"] in sis]
    ms_merged = {r["job"]: r for r in json.load(open(os.path.join(MERGE, "certs", "msingles_summary.json")))}
    nf = 0
    for r in ms:
        assert ms_merged[r["job"]] == r, ("msingles record differs from the merged record", r["job"])
        src = os.path.join(MERGE, "certs", r["job"] + ".jsonl.gz")
        if os.path.exists(src):
            dst = os.path.join(vd, r["job"] + ".jsonl.gz")
            shutil.copyfile(src, dst)
            assert sha(dst) == man2[r["job"] + ".jsonl.gz"]["sha256"], r["job"]
            nf += 1
        else:
            assert r["boxes"] == 0, ("single file missing", r["job"])
    json.dump(ms, open(os.path.join(vd, "msingles_summary.json"), "w"), indent=0)
    with open(mp + ".tmp", "w") as fh:
        json.dump(dict(sorted(man3.items())), fh, indent=0)
    os.replace(mp + ".tmp", mp)
    print("view", view, "jobs", len(jobs), "levels", {k: len(v) for k, v in bylevel.items()},
          "singles records", len(ms), "single files", nf)


if __name__ == "__main__":
    main()
