"""setup_views.py -- si4-verify (Team A run 20260924-10). Own helper; no kernel arithmetic.

1. Copies the two kernels (byte copies) from c14r2-merge into kernels/ and checks every sha256 against
   c14r2-merge/CODE_SHA256.txt (the pin named in the brief).
2. Builds restartable verification views under views/ (never inside the frozen certs directory):
   - views/kc_all/        : all 10 frozen si-4 triple certificates (for kernel A = kc_replay --dm 4);
   - views/kB_<job>/      : one frozen triple certificate each (for kernel B, one run per job).
   Every view holds HARD LINKS of the frozen certificate files (mode r--r--r--; the kernels only read),
   hard links of the 24 si-4 msingles certificate files of c14r2-merge/certs (sha256 checked against
   MERGED_R2_CERT_MANIFEST.json), and NEW filtered summaries whose records are byte-for-byte (as JSON values)
   the frozen records: msingles_summary.json = the 24 si-4 records of the frozen msingles_summary.json;
   mtriples_summary.json = the records of the view's jobs from the frozen mtriples_summary.json.
   A job's verification by either kernel depends only on its certificate file, its summary record and the
   F-domains of its si-4 singles (all identical in the view), so a view verdict is the verdict on the
   frozen set for that job.
Refuses to overwrite an existing view.  Usage: /opt/homebrew/bin/python3 setup_views.py
"""
import hashlib
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.normpath(os.path.join(HERE, "..", ".."))
MERGE = os.path.join(RUNS, "20260923-03", "c14r2-merge")
W4 = os.path.join(RUNS, "20260924-06", "c14r3-moving", "work4")
FROZ = os.path.join(W4, "certs")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def frozen_list():
    out = {}
    for ln in open(os.path.join(W4, "FROZEN_SHA256_SPAWNER.txt")):
        h, p = ln.split()
        out[os.path.basename(p)] = h
    return out


def main():
    fz = frozen_list()
    for f, h in fz.items():
        assert sha(os.path.join(FROZ, f)) == h, ("frozen file changed", f)
    # kernels
    pins = {}
    for ln in open(os.path.join(MERGE, "CODE_SHA256.txt")):
        h, p = ln.split()
        pins[p] = h
    for p, h in pins.items():
        dst = os.path.join(HERE, "kernels", p)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if not os.path.exists(dst):
            shutil.copyfile(os.path.join(MERGE, p), dst)
        assert sha(dst) == h, ("kernel copy differs from pin", p)
    print("kernels: %d files copied, sha256 equal to c14r2-merge/CODE_SHA256.txt" % len(pins))
    man2 = json.load(open(os.path.join(MERGE, "MERGED_R2_CERT_MANIFEST.json")))["certs"]["files"]
    ms = [r for r in json.load(open(os.path.join(FROZ, "msingles_summary.json"))) if r["si"] == 4]
    assert len(ms) == 24
    trip = {r["job"]: r for r in json.load(open(os.path.join(FROZ, "mtriples_summary.json")))}
    new_jobs = sorted(f[:-len(".jsonl.gz")] for f in fz if f.endswith(".jsonl.gz"))
    assert len(new_jobs) == 10
    for j in new_jobs:
        assert not trip[j]["open"], j
    views = [("kc_all", new_jobs)] + [("kB_" + j.split("_", 2)[2], [j]) for j in new_jobs]
    for name, jobs in views:
        d = os.path.join(HERE, "views", name)
        if os.path.exists(d):
            sys.exit("view exists: " + name)
        os.makedirs(d)
        for r in ms:
            src = os.path.join(MERGE, "certs", r["job"] + ".jsonl.gz")
            assert sha(src) == man2[r["job"] + ".jsonl.gz"]["sha256"], r["job"]
            os.link(src, os.path.join(d, r["job"] + ".jsonl.gz"))
        with open(os.path.join(d, "msingles_summary.json"), "w") as fh:
            json.dump(ms, fh)
        for j in jobs:
            os.link(os.path.join(FROZ, j + ".jsonl.gz"), os.path.join(d, j + ".jsonl.gz"))
        with open(os.path.join(d, "mtriples_summary.json"), "w") as fh:
            json.dump([trip[j] for j in jobs], fh)
        print("view", name, "jobs", len(jobs), "msingles", len(ms))


if __name__ == "__main__":
    main()
