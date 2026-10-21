"""manifest_r2.py -- c14r2-merge: sha256 manifest of the merged round-2 certificate set certs/.
For every file: sha256, bytes, and its origin: 'base' (hard link of c14-merge/certs, cbdaffe) or the shard
directory it is a hard link of; summaries are marked 'written by merge_build.py'.  Also records the
sha256 of the kernel code copies and of the per-kernel verdict files.  Writes MERGED_R2_CERT_MANIFEST.json.
"""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
RUN03 = os.path.dirname(HERE)
BASE = os.path.join(os.path.dirname(RUN03), "20260923-01", "c14-merge", "certs")
SHARDS = ["const12", "mov-a", "mov-b", "mov-c", "mov-coupled", "mov-d"]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for ch in iter(lambda: fh.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def main():
    ino = {}
    for f in os.listdir(BASE):
        st = os.stat(os.path.join(BASE, f))
        ino[(st.st_dev, st.st_ino)] = "teams/team-a/runs/20260923-01/c14-merge/certs/" + f
    for s in SHARDS:
        d = os.path.join(RUN03, "c14r2-shards", s, "certs")
        for f in os.listdir(d):
            st = os.stat(os.path.join(d, f))
            ino.setdefault((st.st_dev, st.st_ino), f"teams/team-a/runs/20260923-03/c14r2-shards/{s}/certs/" + f)
    used = set()
    for lv in ("singles", "pairs", "triples", "cpairs", "ctriples",
               "msingles", "mpairs", "mtriples", "mcpairs", "mctriples"):
        sp = os.path.join(HERE, "certs", lv + "_summary.json")
        if os.path.exists(sp):
            for r in json.load(open(sp)):
                if lv.endswith("singles") or not r.get("open"):
                    used.add(r["job"] + ".jsonl.gz")
    files = {}
    tot = 0
    for f in sorted(os.listdir(os.path.join(HERE, "certs"))):
        p = os.path.join(HERE, "certs", f)
        st = os.stat(p)
        e = {"sha256": sha(p), "bytes": st.st_size}
        o = ino.get((st.st_dev, st.st_ino))
        e["origin"] = o if o else "written by merge_build.py (or kernel B report)"
        e["load_bearing"] = f in used or f.endswith("_summary.json")
        files[f] = e
        tot += st.st_size
    extra = {}
    for sub in ("kernelA", "kernelB", "kc"):
        for f in sorted(os.listdir(os.path.join(HERE, sub))):
            if f.endswith(".py") or f.endswith(".json"):
                extra[f"{sub}/{f}"] = sha(os.path.join(HERE, sub, f))
    for rel in ["kA_out/singles.jsonl", "kA_out/msingles.jsonl", "kA_out/pairs.jsonl", "kA_out/mpairs.jsonl",
                "kc/kc_out/merged/coupled.jsonl", "r2_closure.json"] + \
            sorted("kB_out/" + f for f in os.listdir(os.path.join(HERE, "kB_out"))):
        p = os.path.join(HERE, rel)
        if os.path.exists(p):
            extra[rel] = sha(p)
    out = {"note": "c14r2-merge merged certificate set (Team A run 20260923-04). Certificate files are HARD LINKS "
                   "of c14-merge/certs (cbdaffe) or of round-2 shard files (working tree); summaries are new files "
                   "written by merge_build.py. Kept local (size); intended for the compressed release package.",
           "certs": {"n_files": len(files), "total_bytes": tot, "files": files},
           "code_and_verdicts_sha256": extra}
    json.dump(out, open(os.path.join(HERE, "MERGED_R2_CERT_MANIFEST.json"), "w"), indent=0)
    lb = [e for e in files.values() if e["load_bearing"]]
    nb = [e for e in files.values() if not e["origin"].startswith("teams/team-a/runs/20260923-01")]
    print("files", len(files), "bytes", tot, "| load-bearing files", len(lb), "bytes", sum(e["bytes"] for e in lb),
          "| round-2 (non-base) files", len(nb), "bytes", sum(e["bytes"] for e in nb))


if __name__ == "__main__":
    main()
