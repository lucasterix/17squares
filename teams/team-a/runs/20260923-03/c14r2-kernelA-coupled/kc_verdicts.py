"""kc_verdicts.py -- assemble the per-job verdict file VERDICTS.json from my replay outputs.

Sources (tag -> certs directory):  see SOURCES below.  Only COUPLED levels (cpairs, ctriples, mcpairs,
mctriples) are listed; the decoupled si-20 pairs replayed for the closure are summarised separately.
For c14-merge files the certificate sha256 recorded at verification time is compared with
c14-merge/MERGED_CERT_MANIFEST.json (cbdaffe).  Round-2 files are uncommitted and may still change:
their sha256 at verification time is recorded so the merge can confirm it verifies the SAME bytes.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.normpath(os.path.join(HERE, ".."))
SOURCES = {
    "merge_cbdaffe": "teams/team-a/runs/20260923-01/c14-merge/certs",
}
for d in sorted(os.listdir(os.path.join(RUN, "c14r2-shards"))):
    if os.path.isdir(os.path.join(RUN, "c14r2-shards", d)):
        SOURCES[f"r2_{d}"] = f"teams/team-a/runs/20260923-03/c14r2-shards/{d}/certs"
COUPLED = ("cpairs", "ctriples", "mcpairs", "mctriples")


def main():
    man = {}
    mp = os.path.join(RUN, "..", "20260923-01", "c14-merge", "MERGED_CERT_MANIFEST.json")
    if os.path.exists(mp):
        m = json.load(open(mp))
        man = {k: v["sha256"] for k, v in m["dirs"]["certs"]["files"].items()}
    out = {"generated": time.strftime("%Y-%m-%d %H:%M:%S"), "kernel": "kernel A (xa_lib.py byte-identical) + kc_coupled.py",
           "verdict_meaning": {"PASS": "every record exact-verified with my coupled rows; initial boxes = product of my "
                               "F-domains; leaves tile them exactly",
                               "FAIL": "a check failed; record index, box, branch path and message given",
                               "UNSUPPORTED": "a row/feature outside DERIVATION.md",
                               "INCOMPLETE": "the job's own summary lists open boxes; never usable by any closure; not checked"},
           "sources": {}, "jobs": [], "counts": {}}
    for tag, cdir in SOURCES.items():
        p = os.path.join(HERE, "kc_out", tag, "coupled.jsonl")
        if not os.path.exists(p):
            continue
        out["sources"][tag] = cdir
        rows = {}
        for line in open(p):
            r = json.loads(line)
            if r["level"] not in COUPLED:
                continue
            rows[r["job"]] = r
        for job, r in sorted(rows.items()):
            e = {"source": tag, "job": job, "si": r["si"], "level": r["level"], "verdict": r["verdict"]}
            for k in ("leaves", "records", "empty_leaves", "splits", "core_splits", "leaves_using_ch_lc_hc",
                      "minmarg", "cert_sha256", "summary_entry_sha256", "why", "record", "box", "path"):
                if k in r and r[k] is not None:
                    e[k] = r[k]
            if tag == "merge_cbdaffe" and "cert_sha256" in r:
                e["manifest_sha256_match"] = (man.get(job + ".jsonl.gz") == r["cert_sha256"])
            if "cert_sha256" in r:
                import hashlib as _h
                fp = os.path.join(RUN, "..", "..", "..", "..", cdir, job + ".jsonl.gz")
                cur = _h.sha256(open(fp, "rb").read()).hexdigest() if os.path.exists(fp) else None
                e["file_unchanged_since_verification"] = (cur == r["cert_sha256"])
            out["jobs"].append(e)
            c = out["counts"].setdefault(tag, {})
            c[r["verdict"]] = c.get(r["verdict"], 0) + 1
    # singles used for the F-domains: compare their bytes with the merged manifest (cbdaffe)
    import hashlib
    out["fdomain_singles"] = {}
    for tag, cdir in out["sources"].items():
        used, same, diff, fail = 0, 0, [], []
        for lv in ("singles", "msingles"):
            p = os.path.join(HERE, "kc_out", tag, lv + ".jsonl")
            if not os.path.exists(p):
                continue
            for line in open(p):
                r = json.loads(line)
                used += 1
                if not r.get("ok"):
                    fail.append(r["job"])
                f = os.path.join(RUN, "..", "..", "..", "..", cdir, r["job"] + ".jsonl.gz")
                if os.path.exists(f):
                    h = hashlib.sha256(open(f, "rb").read()).hexdigest()
                    if man.get(r["job"] + ".jsonl.gz") == h:
                        same += 1
                    else:
                        diff.append(r["job"])
        out["fdomain_singles"][tag] = {"checked_by_me": used, "failed": fail, "equal_to_merged_manifest": same,
                                       "differ_or_new": diff}
    # S1/W+/S2-augmented certificates (c14-orbit20 format), verified by kc_strong_replay.py
    out["strong_jobs"] = []
    out["strong_counts"] = {}
    kd = os.path.join(HERE, "kc_out")
    for tag in sorted(os.listdir(kd)):
        p = os.path.join(kd, tag, "strong.jsonl")
        if not os.path.exists(p):
            continue
        rows = {}
        for line in open(p):
            r = json.loads(line)
            rows[r["file"]] = r
        for f, r in sorted(rows.items()):
            e = {"source": tag}
            for k in ("file", "kind", "verdict", "cells", "signs", "strong", "sym01", "records", "leaves",
                      "minmarg", "covered_fraction", "complete", "sha256", "why", "record", "path"):
                if k in r and r[k] is not None:
                    e[k] = r[k]
            fp = os.path.join(HERE, f)
            cur = __import__("hashlib").sha256(open(fp, "rb").read()).hexdigest() if os.path.exists(fp) else None
            e["file_unchanged_since_verification"] = (cur == r.get("sha256"))
            out["strong_jobs"].append(e)
            c = out["strong_counts"].setdefault(tag, {})
            c[r["verdict"]] = c.get(r["verdict"], 0) + 1
    bad = [j["job"] for j in out["jobs"] if j.get("manifest_sha256_match") is False]
    out["manifest_mismatches"] = bad
    out["stale_files"] = [j["source"] + ":" + j["job"] for j in out["jobs"]
                          if j.get("file_unchanged_since_verification") is False] + \
                         [j["source"] + ":" + j["file"] for j in out["strong_jobs"]
                          if j.get("file_unchanged_since_verification") is False]
    json.dump(out, open(os.path.join(HERE, "VERDICTS.json"), "w"), indent=1)
    print(json.dumps(out["counts"]), "strong:", json.dumps(out["strong_counts"]), "manifest mismatches:", len(bad),
          "stale files:", len(out["stale_files"]))


if __name__ == "__main__":
    main()
