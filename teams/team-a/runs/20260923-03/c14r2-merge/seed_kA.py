"""seed_kA.py -- c14r2-merge: seed kA_out/ with the cbdaffe kernel-A results of UNCHANGED base jobs.

Source: teams/team-a/runs/20260923-01/c14-merge/kernelA_out/{singles,msingles,pairs,mpairs}.jsonl,
produced by the same byte-identical xa_replay.py on c14-merge/certs, whose bytes r2_integrity.py
re-checked against MERGED_CERT_MANIFEST.json (0 mismatches).  A result line is copied only if
(a) its job's record in our merged summary is IDENTICAL to the base summary record, and
(b) its certificate file in our certs/ is the same inode as the base file (hard link) or absent in both.
Everything else (new or changed jobs) is left for kA_run.py to check.  Refuses a non-empty kA_out/.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASEM = os.path.join(os.path.dirname(os.path.dirname(HERE)), "20260923-01", "c14-merge")
OUT = os.path.join(HERE, "kA_out")


def main():
    os.makedirs(OUT, exist_ok=True)
    if os.listdir(OUT):
        sys.exit("kA_out/ not empty")
    for lv in ("singles", "msingles", "pairs", "mpairs"):
        base = {r["job"]: r for r in json.load(open(os.path.join(BASEM, "certs", lv + "_summary.json")))}
        mine = {r["job"]: r for r in json.load(open(os.path.join(HERE, "certs", lv + "_summary.json")))}
        n = skip = 0
        with open(os.path.join(OUT, lv + ".jsonl"), "w") as out:
            for line in open(os.path.join(BASEM, "kernelA_out", lv + ".jsonl")):
                r = json.loads(line)
                j = r["job"]
                bp = os.path.join(BASEM, "certs", j + ".jsonl.gz")
                mp_ = os.path.join(HERE, "certs", j + ".jsonl.gz")
                same_file = (not os.path.exists(bp) and not os.path.exists(mp_)) or \
                    (os.path.exists(bp) and os.path.exists(mp_) and os.path.samefile(bp, mp_))
                if j in base and j in mine and base[j] == mine[j] and same_file:
                    out.write(line if line.endswith("\n") else line + "\n")
                    n += 1
                else:
                    skip += 1
        print(lv, "seeded", n, "left to check (changed/new or not identical)", skip,
              "merged records", len(mine), flush=True)


if __name__ == "__main__":
    main()
