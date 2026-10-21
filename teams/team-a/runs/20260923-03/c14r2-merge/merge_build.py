"""merge_build.py -- c14r2-merge step 2: build certs/ from HARD LINKS.

Base: teams/team-a/runs/20260923-01/c14-merge/certs (cbdaffe; checked by r2_integrity.py against
MERGED_CERT_MANIFEST.json).  Added: every round-2 shard's certs/ (c14r2-shards/<shard>/certs).

Rules
- Certificate files (*.jsonl.gz): every base file is hard-linked; every shard file whose name is
  not a base name is hard-linked.  A shard file with a base name must have the base bytes (it is a
  hard link of it; r2_integrity.py found no exception), otherwise it is a conflict and the build
  stops.  The same new name in two shards with different bytes is a conflict and the build stops.
- Summaries (<level>_summary.json) are NEW files written here: the base records in base order,
  then the shard records.  A shard record for a job the base already lists REPLACES the base record
  only if it differs (logged in merge_log.json with the reason).  Two shards giving different
  records for the same job stop the build.
- verify.json, *.lock and other non-certificate files are never linked (kernel B writes verify.json
  with open(..,'w'); a hard-linked verify.json would be overwritten in place).
Refuses to run on a non-empty certs/.  Writes merge_log.json.
Usage: /opt/homebrew/bin/python3 merge_build.py
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RUN03 = os.path.dirname(HERE)
BASE = os.path.join(os.path.dirname(RUN03), "20260923-01", "c14-merge", "certs")
SHARDS = ["const12", "mov-a", "mov-b", "mov-c", "mov-coupled", "mov-d"]
LEVELS = ["singles", "pairs", "triples", "cpairs", "ctriples",
          "msingles", "mpairs", "mtriples", "mcpairs", "mctriples"]
OUT = os.path.join(HERE, "certs")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for ch in iter(lambda: fh.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def main():
    os.makedirs(OUT, exist_ok=True)
    if os.listdir(OUT):
        sys.exit("certs/ is not empty: refusing")
    log = {"base": BASE, "links_base": 0, "links_shard": {}, "summary_replaced": [], "summary_added": {},
           "stop": None}
    src_of = {}
    for f in sorted(os.listdir(BASE)):
        if f.endswith(".jsonl.gz"):
            os.link(os.path.join(BASE, f), os.path.join(OUT, f))
            src_of[f] = ("base", sha(os.path.join(BASE, f)))
            log["links_base"] += 1
    for s in SHARDS:
        d = os.path.join(RUN03, "c14r2-shards", s, "certs")
        n = 0
        for f in sorted(os.listdir(d)):
            if not f.endswith(".jsonl.gz"):
                continue
            h = sha(os.path.join(d, f))
            if f in src_of:
                if src_of[f][1] != h:
                    sys.exit(f"CONFLICT {f}: {s} bytes differ from {src_of[f][0]}")
                continue
            os.link(os.path.join(d, f), os.path.join(OUT, f))
            src_of[f] = (s, h)
            n += 1
        log["links_shard"][s] = n
    # summaries
    for lv in LEVELS:
        recs, order, owner = {}, [], {}
        bp = os.path.join(BASE, lv + "_summary.json")
        if os.path.exists(bp):
            for r in json.load(open(bp)):
                recs[r["job"]] = r
                order.append(r["job"])
                owner[r["job"]] = "base"
        added = {}
        for s in SHARDS:
            sp = os.path.join(RUN03, "c14r2-shards", s, "certs", lv + "_summary.json")
            if not os.path.exists(sp):
                continue
            for r in json.load(open(sp)):
                j = r["job"]
                if j not in recs:
                    recs[j] = r
                    order.append(j)
                    owner[j] = s
                    added[s] = added.get(s, 0) + 1
                elif recs[j] == r:
                    continue
                elif owner[j] == "base":
                    fp = os.path.join(OUT, j + ".jsonl.gz")
                    if r.get("boxes", 0) and src_of.get(j + ".jsonl.gz", ("none",))[0] != s:
                        sys.exit(f"CONFLICT {j}: {s} replaces a base record but the file is not the shard's")
                    old = recs[j]
                    log["summary_replaced"].append({
                        "level": lv, "job": j, "by": s,
                        "base_open": len(old.get("open", [])), "new_open": len(r.get("open", [])),
                        "base_boxes": old.get("boxes"), "new_boxes": r.get("boxes"),
                        "base_depth": old.get("depth"), "new_depth": r.get("depth"),
                        "file_exists": os.path.exists(fp)})
                    recs[j] = r
                    owner[j] = s
                else:
                    sys.exit(f"CONFLICT {j}: shards {owner[j]} and {s} give different records")
        if not order:
            continue
        with open(os.path.join(OUT, lv + "_summary.json"), "w") as fh:
            json.dump([recs[j] for j in order], fh)
        log["summary_added"][lv] = added
        print(lv, "records", len(order), "added", added, flush=True)
    log["owner_counts"] = {}
    json.dump(log, open(os.path.join(HERE, "merge_log.json"), "w"), indent=1)
    print("links: base", log["links_base"], "shards", log["links_shard"])
    print("replaced base records:", len(log["summary_replaced"]))
    for r in log["summary_replaced"]:
        print("  ", r)
    print("MERGE BUILD DONE")


if __name__ == "__main__":
    main()
