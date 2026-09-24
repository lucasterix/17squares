"""make_release.py -- si4-verify task 4 (own helper): list of the verified bytes for the release asset.

Writes RELEASE_SI4_FILES.txt: one line per file 'sha256  bytes  repo-relative-path  role'.
 * the 12 frozen files of c14r3-moving/work4/certs (re-hashed now; must equal FROZEN_SHA256_SPAWNER.txt);
   role = verified-triple (both kernels PASS/complete, from closure_si4.json), summary, or singles-summary;
 * the 24 si-4 msingles certificate files the F-domains come from (already in the round-2 release; listed for
   completeness, sha256 = MERGED_R2_CERT_MANIFEST.json);
 * this worker's verdict files (kernel A coupled.jsonl + msingles.jsonl, kernel B reports) and closure_si4.json.
Refuses (exit 1) if any frozen hash differs or if closure_si4.json does not show both kernels complete on a job.
Usage: /opt/homebrew/bin/python3 make_release.py
"""
import glob
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.normpath(os.path.join(HERE, "..", ".."))
ROOT = os.path.normpath(os.path.join(RUNS, "..", "..", ".."))
MERGE = os.path.join(RUNS, "20260923-03", "c14r2-merge")
W4 = os.path.join(RUNS, "20260924-06", "c14r3-moving", "work4")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    cl = json.load(open(os.path.join(HERE, "closure_si4.json")))
    ok = {p["job"]: p["A"] and p["B"] for p in cl["round3"]}
    rows, bad = [], []
    for ln in open(os.path.join(W4, "FROZEN_SHA256_SPAWNER.txt")):
        h, p = ln.split()
        fp = os.path.join(W4, p)
        if sha(fp) != h:
            bad.append(p)
        f = os.path.basename(p)
        if f.endswith(".jsonl.gz"):
            role = "verified-triple" if ok.get(f[:-9]) else "NOT-VERIFIED"
            if role != "verified-triple":
                bad.append(p)
        else:
            role = "summary"
        rows.append((h, os.path.getsize(fp), os.path.relpath(fp, ROOT), role))
    man2 = json.load(open(os.path.join(MERGE, "MERGED_R2_CERT_MANIFEST.json")))["certs"]["files"]
    ms = [r for r in json.load(open(os.path.join(W4, "certs", "msingles_summary.json"))) if r["si"] == 4]
    for r in ms:
        fp = os.path.join(MERGE, "certs", r["job"] + ".jsonl.gz")
        h = sha(fp)
        if h != man2[r["job"] + ".jsonl.gz"]["sha256"]:
            bad.append(fp)
        rows.append((h, os.path.getsize(fp), os.path.relpath(fp, ROOT), "si4-single (round-2 release)"))
    ver = [os.path.join(HERE, "kernels", "kc", "kc_out", "si4", f) for f in ("coupled.jsonl", "msingles.jsonl")]
    ver += sorted(glob.glob(os.path.join(HERE, "kB_out", "*.json"))) + [os.path.join(HERE, "closure_si4.json")]
    for fp in ver:
        rows.append((sha(fp), os.path.getsize(fp), os.path.relpath(fp, ROOT), "verdict"))
    with open(os.path.join(HERE, "RELEASE_SI4_FILES.txt"), "w") as fh:
        for r in rows:
            fh.write("%s  %d  %s  %s\n" % r)
    print("rows", len(rows), "problems", bad)
    print("RELEASE LIST OK" if not bad else "RELEASE LIST FAIL")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
