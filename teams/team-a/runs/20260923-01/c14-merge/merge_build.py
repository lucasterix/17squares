"""merge_build.py -- c14-merge (Team A run 20260923-01, wave 6).

Builds c14-merge/certs/ (and certs_alt/) from HARD LINKS (os.link, never copies) to
  * the producer's certificates, c14-struct-decide/certs/ (all jobs of its 5 summaries;
    all were verified by the producer's final run, and all 3672 files match
    LARGE_CERT_MANIFEST.json at 08b11ad), and
  * every shard job that the shard's own final verify.json lists (verified by the
    shard's byte-identical copy of c14x_verify.py).
Summary files <level>_summary.json are NEW files (merged job records), never links,
because both c14x_run.py and c14x_verify.py rewrite files in certs/ with open(...,'w'),
which through a hard link would overwrite the source worker's file.  verify.json is not
taken from any source.

Merge rule for a job name that occurs in more than one source (a "conflict" when the
certificate files differ; identical inodes/sha256 are not conflicts):
  producer vs shard : keep the shard version only if its sha256 differs and the shard
                      verified it (checked and complete); otherwise keep the producer's.
  shard vs shard    : keep the version of the shard ASSIGNED that structure in
                      launch_wave6.js if it is checked and complete; else the complete one;
                      the other complete version goes to certs_alt/ (verified separately).
Incomplete pair-level jobs (open boxes) are carried as summary records only (no file
linked): neither kernel opens them and the closure never uses them.

Writes: certs/*, certs_alt/*, merge_log.json.  Refuses to run if certs/ is non-empty.
Usage (from this directory): /opt/homebrew/bin/python3 merge_build.py
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(HERE, "certs")
ALT = os.path.join(HERE, "certs_alt")
SOURCES = [("producer", os.path.join(RUN, "c14-struct-decide", "certs"))] + \
    [(s, os.path.join(RUN, "c14-shards", s, "certs"))
     for s in ("const-0", "const-1", "const-2", "const-3", "moving-0", "moving-1", "moving-2")]
# assignment of launch_wave6.js (SHARDS constant)
ASSIGN = {"const-0": ("c", [3, 20]), "const-1": ("c", [12, 19]), "const-2": ("c", [10, 15]),
          "const-3": ("c", [13, 18]),
          "moving-0": ("m", [0, 4, 12, 14, 21, 28, 34, 49, 51, 69, 110, 113, 121, 131, 134, 136, 141, 145,
                             150, 152, 156, 160, 162, 163, 170, 176, 179, 184, 185, 187, 188, 189]),
          "moving-1": ("m", [3, 8, 16, 26, 31, 32, 33, 42, 50, 66, 75, 77, 111, 112, 120, 123, 133, 140, 142,
                             144, 148, 154, 155, 157, 159, 167, 169, 172, 175, 178, 186]),
          "moving-2": ("m", [2, 5, 15, 22, 29, 30, 41, 53, 54, 58, 74, 76, 90, 118, 122, 135, 137, 138, 139,
                             143, 147, 153, 158, 161, 164, 165, 166, 168, 174, 177, 182, 183])}


def sha(p):
    if p is None or not os.path.exists(p):
        return None
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def assigned(src, level, si):
    if src not in ASSIGN:
        return False
    kind, sis = ASSIGN[src]
    return (level.startswith("m") == (kind == "m")) and si in sis


def main():
    if os.path.exists(OUT) and os.listdir(OUT):
        sys.exit("certs/ is not empty; refusing to rebuild")
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(ALT, exist_ok=True)
    merged = {}          # level -> list of names in order
    kept = {}            # name -> dict(src, level, rec, path, sha, verified, complete)
    conflicts, identical, skipped, alt = [], 0, [], []
    for src, cdir in SOURCES:
        vj = json.load(open(os.path.join(cdir, "verify.json")))
        vjobs, vfail = vj["jobs"], set(n for n, _ in vj["fail"])
        assert not vfail, (src, "source verify.json has failures")
        for f in sorted(os.listdir(cdir)):
            if not f.endswith("_summary.json"):
                continue
            level = f[:-len("_summary.json")]
            for rec in json.load(open(os.path.join(cdir, f))):
                name = rec["job"]
                v = vjobs.get(name)
                if v is None:
                    skipped.append([src, name, "not in the source's verify.json"])
                    continue
                pairlevel = not level.endswith("singles")
                verified = v["checked"] and (v["complete"] or not pairlevel)
                path = os.path.join(cdir, name + ".jsonl.gz")
                have = os.path.exists(path)
                use_file = have and verified
                if pairlevel and rec["open"]:
                    use_file = False           # incomplete: record only, never opened
                if not pairlevel and rec.get("boxes", 0) > 0:
                    assert have, (src, name, "single without its certificate file")
                cand = {"src": src, "level": level, "rec": rec, "path": path if use_file else None,
                        "sha": sha(path) if use_file else None, "verified": verified,
                        "complete": bool(v["complete"]), "si": rec["si"]}
                if name not in kept:
                    kept[name] = cand
                    merged.setdefault(level, []).append(name)
                    continue
                old = kept[name]
                assert old["level"] == level
                same_file = (old["path"] is not None and cand["path"] is not None and
                             os.stat(old["path"]).st_ino == os.stat(cand["path"]).st_ino) or \
                    (old["sha"] is not None and old["sha"] == cand["sha"])
                if same_file or (old["path"] is None and cand["path"] is None and
                                 old["complete"] == cand["complete"] and not cand["verified"] and not old["verified"]
                                 and old["src"] == "producer"):
                    if same_file:
                        identical += 1
                        continue
                entry = {"job": name, "level": level,
                         "versions": [{"src": x["src"], "sha256_used": x["sha"],
                                       "sha256_on_disk": sha(os.path.join(dict(SOURCES)[x["src"]], name + ".jsonl.gz")),
                                       "verified_complete": x["verified"] and x["complete"]}
                                      for x in (old, cand)]}
                if old["src"] == "producer":
                    if cand["verified"] and cand["complete"] and cand["sha"] != old["sha"]:
                        kept[name] = cand
                        entry["kept"], entry["why"] = cand["src"], "shard verified complete; producer version incomplete/different"
                    else:
                        entry["kept"], entry["why"] = "producer", "shard version not verified-complete"
                else:
                    oc = old["verified"] and old["complete"]
                    cc = cand["verified"] and cand["complete"]
                    if cc and (not oc or (assigned(cand["src"], level, cand["si"]) and not assigned(old["src"], level, old["si"]))):
                        loser = old
                        kept[name] = cand
                        entry["kept"] = cand["src"]
                    else:
                        loser = cand
                        entry["kept"] = old["src"]
                    entry["why"] = "shard vs shard: assigned shard's verified-complete version kept"
                    if loser["verified"] and loser["complete"] and loser["path"]:
                        alt.append(loser)
                        entry["other_version_in"] = "certs_alt/"
                conflicts.append(entry)
    # write merged summaries and hard links
    nlinks = 0
    for level, names in merged.items():
        recs = [kept[n]["rec"] for n in names]
        with open(os.path.join(OUT, level + "_summary.json"), "w") as fh:
            json.dump(recs, fh)
        for n in names:
            k = kept[n]
            if k["path"] is not None:
                os.link(k["path"], os.path.join(OUT, n + ".jsonl.gz"))
                nlinks += 1
    # certs_alt: the losing complete versions + all constant singles (F-domains)
    altrecs = {}
    for a in alt:
        os.link(a["path"], os.path.join(ALT, a["rec"]["job"] + ".jsonl.gz"))
        altrecs.setdefault(a["level"], []).append(a["rec"])
    if altrecs:
        for lvl in ("singles", "msingles"):
            if any(l.startswith("m") == lvl.startswith("m") for l in altrecs):
                recs = [kept[n]["rec"] for n in merged[lvl]]
                with open(os.path.join(ALT, lvl + "_summary.json"), "w") as fh:
                    json.dump(recs, fh)
                for n in merged[lvl]:
                    if kept[n]["path"] is not None:
                        os.link(kept[n]["path"], os.path.join(ALT, n + ".jsonl.gz"))
        for lvl, recs in altrecs.items():
            with open(os.path.join(ALT, lvl + "_summary.json"), "w") as fh:
                json.dump(recs, fh)
    counts = {lvl: {"jobs": len(ns), "files": sum(1 for n in ns if kept[n]["path"]),
                    "complete_verified_by_source": sum(1 for n in ns if kept[n]["verified"] and kept[n]["complete"])}
              for lvl, ns in sorted(merged.items())}
    bysrc = {}
    for n, k in kept.items():
        bysrc.setdefault(k["src"], 0)
        bysrc[k["src"]] += 1
    log = {"counts": counts, "kept_by_source": bysrc, "hard_links": nlinks, "identical_duplicates": identical,
           "conflicts": conflicts, "alt_versions": [a["rec"]["job"] for a in alt],
           "skipped": skipped}
    with open(os.path.join(HERE, "merge_log.json"), "w") as fh:
        json.dump(log, fh, indent=1)
    for lvl, c in counts.items():
        print(lvl, c)
    print("kept by source", bysrc)
    print("hard links", nlinks, "identical duplicates", identical, "conflicts", len(conflicts),
          "alt versions", len(alt), "skipped", len(skipped))
    kinds = {}
    for c in conflicts:
        key = (c["versions"][0]["src"] == "producer", c["kept"])
        kinds[key] = kinds.get(key, 0) + 1
    print("conflicts (producer-involved?, kept):", kinds)


if __name__ == "__main__":
    main()
