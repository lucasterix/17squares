"""r2_integrity.py -- c14r2-merge step 1: integrity of every input certificate directory.

(1) c14-merge/certs (cbdaffe) against its MERGED_CERT_MANIFEST.json: every file's sha256.
(2) every round-2 shard certs/ directory: sha256, size and inode of every file; whether the file is
    the same inode as a c14-merge/certs file (hard link) and whether its bytes equal the manifest
    entry of the same name; whether a shard file shares an inode with a file of ANOTHER shard.
Writes r2_integrity.json (compact) and prints a short summary.  Read-only on all inputs.
Usage: /opt/homebrew/bin/python3 r2_integrity.py
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RUN03 = os.path.dirname(HERE)
BASE = os.path.join(os.path.dirname(RUN03), "20260923-01", "c14-merge")
SHARDS = ["const12", "mov-a", "mov-b", "mov-c", "mov-coupled", "mov-d"]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for ch in iter(lambda: fh.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def main():
    man = json.load(open(os.path.join(BASE, "MERGED_CERT_MANIFEST.json")))["dirs"]["certs"]["files"]
    bdir = os.path.join(BASE, "certs")
    out = {"base": {"manifest_files": len(man), "mismatch": [], "missing": [], "extra": []}, "shards": {}}
    base_inode = {}
    for f in sorted(os.listdir(bdir)):
        p = os.path.join(bdir, f)
        st = os.stat(p)
        base_inode[(st.st_dev, st.st_ino)] = f
        if f not in man:
            out["base"]["extra"].append(f)
            continue
        h = sha(p)
        if h != man[f]["sha256"]:
            out["base"]["mismatch"].append([f, h, man[f]["sha256"]])
    for f in man:
        if not os.path.exists(os.path.join(bdir, f)):
            out["base"]["missing"].append(f)
    print("base c14-merge/certs:", len(man), "manifest files;", "mismatch", len(out["base"]["mismatch"]),
          "missing", len(out["base"]["missing"]), "extra", len(out["base"]["extra"]), flush=True)
    seen_inode = {}
    for s in SHARDS:
        d = os.path.join(RUN03, "c14r2-shards", s, "certs")
        rec = {"files": {}, "n": 0, "base_link": 0, "base_link_changed": [], "base_name_same_bytes": 0,
               "base_name_diff_bytes": [], "new_names": 0, "cross_shard_inode": []}
        for f in sorted(os.listdir(d)):
            p = os.path.join(d, f)
            if not os.path.isfile(p):
                continue
            st = os.stat(p)
            h = sha(p)
            key = (st.st_dev, st.st_ino)
            link = base_inode.get(key)
            e = {"sha256": h, "bytes": st.st_size, "nlink": st.st_nlink}
            if link is not None:
                e["base_link_of"] = link
                rec["base_link"] += 1
                if link not in man or man[link]["sha256"] != h:
                    rec["base_link_changed"].append(f)
            if f in man:
                if man[f]["sha256"] == h:
                    rec["base_name_same_bytes"] += 1
                else:
                    rec["base_name_diff_bytes"].append(f)
            else:
                rec["new_names"] += 1
            if key in seen_inode:
                rec["cross_shard_inode"].append([f, seen_inode[key]])
            else:
                seen_inode[key] = s + "/" + f
            rec["files"][f] = e
            rec["n"] += 1
        out["shards"][s] = rec
        print(f"{s}: files {rec['n']}, hard links into base {rec['base_link']} (changed {len(rec['base_link_changed'])}), "
              f"base-name same bytes {rec['base_name_same_bytes']}, base-name DIFFERENT bytes {len(rec['base_name_diff_bytes'])}, "
              f"new names {rec['new_names']}, inode shared with another shard {len(rec['cross_shard_inode'])}", flush=True)
    json.dump(out, open(os.path.join(HERE, "r2_integrity.json"), "w"), separators=(",", ":"))
    bad = out["base"]["mismatch"] or out["base"]["missing"] or any(r["base_link_changed"] for r in out["shards"].values())
    print("INTEGRITY", "FAIL" if bad else "PASS")


if __name__ == "__main__":
    main()
