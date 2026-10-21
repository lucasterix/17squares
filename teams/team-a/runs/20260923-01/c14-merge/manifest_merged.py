"""manifest_merged.py -- c14-merge: sha256 manifest of the merged certificate set.

For every file in certs/ and certs_alt/: sha256, bytes, and provenance (the source
directory whose file has the same inode, i.e. the hard-link origin; summaries and
verify.json are this worker's own files).  Writes MERGED_CERT_MANIFEST.json.
Usage (from this directory): /opt/homebrew/bin/python3 manifest_merged.py
"""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.normpath(os.path.join(HERE, ".."))
SRC = [("c14-struct-decide/certs", os.path.join(RUN, "c14-struct-decide", "certs"))] + \
    [(f"c14-shards/{s}/certs", os.path.join(RUN, "c14-shards", s, "certs"))
     for s in ("const-0", "const-1", "const-2", "const-3", "moving-0", "moving-1", "moving-2")]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def main():
    ino = {}
    for tag, d in SRC:
        for f in os.listdir(d):
            st = os.stat(os.path.join(d, f))
            ino.setdefault((st.st_dev, st.st_ino), []).append(f"{tag}/{f}")
    out = {"note": ("c14-merge merged certificate set (Team A run 20260923-01, wave 6). Certificate files are HARD "
                    "LINKS to producer (c14-struct-decide @ 08b11ad, LARGE_CERT_MANIFEST.json) or shard files; "
                    "*_summary.json are merged records written by merge_build.py; certs/verify.json was written "
                    "by kernel B (byte-identical c14x_verify.py). Files are kept local (size), like the producer's."),
           "dirs": {}}
    for sub in ("certs", "certs_alt"):
        d = os.path.join(HERE, sub)
        files = {}
        for f in sorted(os.listdir(d)):
            p = os.path.join(d, f)
            st = os.stat(p)
            origin = ino.get((st.st_dev, st.st_ino))
            files[f] = {"sha256": sha(p), "bytes": st.st_size,
                        "hard_link_of": origin if origin else None}
        out["dirs"][sub] = {"n_files": len(files),
                            "n_hard_links": sum(1 for v in files.values() if v["hard_link_of"]),
                            "total_bytes": sum(v["bytes"] for v in files.values()),
                            "files": files}
        print(sub, out["dirs"][sub]["n_files"], "files,", out["dirs"][sub]["n_hard_links"], "hard links,",
              out["dirs"][sub]["total_bytes"], "bytes")
    with open(os.path.join(HERE, "MERGED_CERT_MANIFEST.json"), "w") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
