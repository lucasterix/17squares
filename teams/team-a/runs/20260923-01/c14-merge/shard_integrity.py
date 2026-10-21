"""shard_integrity.py -- c14-merge (Team A run 20260923-01, wave 6).

Information/integrity check, not a certificate check.  Compares the CURRENT sha256 of
every certificate-directory file of the producer and the seven shards with the hash
lists those workers wrote when they finished:
  producer : LARGE_CERT_MANIFEST.json as committed at 08b11ad (git show, read-only)
  shards   : CERT_MANIFEST.json / *SHA256.txt files in each shard directory
A mismatch would mean a file changed after the worker's own verification.  (Both merge
kernels re-verify every used certificate anyway, so a mismatch is a provenance finding,
not a soundness one.)  Writes integrity.json; prints INTEGRITY PASS / FAIL.

Usage (from this directory): /opt/homebrew/bin/python3 shard_integrity.py
"""
import hashlib
import json
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.normpath(os.path.join(HERE, ".."))
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
SHARDS = ["const-0", "const-1", "const-2", "const-3", "moving-0", "moving-1", "moving-2"]
HEX = re.compile(r"^[0-9a-f]{64}$")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def lists_of(shard_dir):
    """basename -> set of listed sha256 (from every hash list in the shard dir)."""
    out = {}
    for f in sorted(os.listdir(shard_dir)):
        p = os.path.join(shard_dir, f)
        if f.endswith("SHA256.txt"):
            for line in open(p):
                t = line.split()
                if len(t) >= 2 and HEX.match(t[0]):
                    out.setdefault(os.path.basename(t[-1]), set()).add(t[0])
        elif f == "CERT_MANIFEST.json":
            d = json.load(open(p))
            for k, v in d.get("files", {}).items():
                out.setdefault(os.path.basename(k), set()).add(v["sha256"])
    return out


def main():
    res = {"producer": {}, "shards": {}}
    fails = []
    # producer vs manifest at 08b11ad
    man = json.loads(subprocess.run([GIT, "-C", RUN, "show",
                                     "08b11ad:teams/team-a/runs/20260923-01/LARGE_CERT_MANIFEST.json"],
                                    capture_output=True, text=True, check=True).stdout)
    pf = {k: v for k, v in man["files"].items() if k.startswith("c14-struct-decide/certs/")}
    pdir = os.path.join(RUN, "c14-struct-decide", "certs")
    on_disk = sorted(os.listdir(pdir))
    bad = [k for k, v in pf.items() if not os.path.exists(os.path.join(RUN, k)) or sha(os.path.join(RUN, k)) != v["sha256"]]
    extra = [f for f in on_disk if "c14-struct-decide/certs/" + f not in pf]
    res["producer"] = {"manifest_entries": len(pf), "files_on_disk": len(on_disk), "mismatch_or_missing": bad, "unlisted": extra}
    if bad or extra:
        fails.append("producer")
    for s in SHARDS:
        sd = os.path.join(RUN, "c14-shards", s)
        lst = lists_of(sd)
        cd = os.path.join(sd, "certs")
        n = nlisted = 0
        mism, unlisted = [], []
        for f in sorted(os.listdir(cd)):
            if not (f.endswith(".jsonl.gz") or f.endswith(".json")):
                continue
            n += 1
            h = sha(os.path.join(cd, f))
            if f in lst:
                nlisted += 1
                if h not in lst[f]:
                    mism.append(f)
            else:
                # hard links to producer files are checked against the producer manifest
                k = "c14-struct-decide/certs/" + f
                if k in pf and pf[k]["sha256"] == h:
                    nlisted += 1
                else:
                    unlisted.append(f)
        res["shards"][s] = {"files": n, "listed_or_producer": nlisted, "mismatch": mism, "unlisted": unlisted}
        if mism:
            fails.append(s)
        print(f"{s}: files {n}, hash-listed {nlisted}, mismatches {len(mism)}, unlisted {len(unlisted)} {unlisted[:4]}")
    print(f"producer: manifest {len(pf)}, on disk {len(on_disk)}, mismatch/missing {len(bad)}, unlisted {len(extra)}")
    res["fails"] = fails
    with open(os.path.join(HERE, "integrity.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    print("INTEGRITY PASS" if not fails else f"INTEGRITY FAIL {fails}")


if __name__ == "__main__":
    main()
