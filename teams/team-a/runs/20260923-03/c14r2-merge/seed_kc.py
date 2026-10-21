"""seed_kc.py -- c14r2-merge: seed kc/kc_out/merged/coupled.jsonl with the per-job verdicts of the
non-author coupled kernel c14r2-kernelA-coupled (kc_out/{merge_cbdaffe,r2_*}/coupled.jsonl).

kc_replay.py (byte-identical copy in kc/) skips a seeded job ONLY if the sha256 of its certificate
file and of its summary entry equal the recorded ones (its own resume rule), and re-checks a job
recorded INCOMPLETE that is now complete.  So a seeded verdict is reused only for the same bytes.
Lines without cert_sha256 (INCOMPLETE verdicts) are copied; they are re-checked if the job is now
complete.  Refuses a non-empty target.
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), "c14r2-kernelA-coupled", "kc_out")
TAGS = ["merge_cbdaffe", "r2_const12", "r2_mov-a", "r2_mov-c", "r2_mov-coupled", "r2_mov-d"]
OUT = os.path.join(HERE, "kc", "kc_out", "merged")


def main():
    os.makedirs(OUT, exist_ok=True)
    tgt = os.path.join(OUT, "coupled.jsonl")
    if os.path.exists(tgt) and os.path.getsize(tgt):
        sys.exit("target not empty")
    seen = {}
    for t in TAGS:
        for line in open(os.path.join(SRC, t, "coupled.jsonl")):
            r = json.loads(line)
            if r["job"] in seen and seen[r["job"]][1] != r:
                a, b = seen[r["job"]][1], r
                if (a.get("verdict"), a.get("cert_sha256")) != (b.get("verdict"), b.get("cert_sha256")):
                    print("note: job in two tags with different verdict/hash:", r["job"], seen[r["job"]][0], t)
            seen[r["job"]] = (t, r)
    with open(tgt, "w") as fh:
        for j, (t, r) in seen.items():
            r = dict(r)
            r["seed_from"] = t
            fh.write(json.dumps(r) + "\n")
    cnt = {}
    for t, r in seen.values():
        cnt[r["verdict"]] = cnt.get(r["verdict"], 0) + 1
    print("seeded", len(seen), "jobs", cnt)


if __name__ == "__main__":
    main()
