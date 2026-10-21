"""verify_jobs.py -- NEW (c14-orbit20-2): run the independent verifier o20_verify.py (tile mode logic:
verify_record on every record, then the exact dyadic coverage test `covered`) on a list of job bases and
write a JSON summary (one entry per job: cells, signs, strong, sym01, derived_from, boxes, exact leaves,
min normalised margin, coverage, sha256 of the certificate and header files).
The verification logic is o20_verify.py's own (imported, unmodified: sha256 recorded in the output).
A per-record cache (out/verify_cache.json, keyed by the sha256 of the verifier file, the header fields that
define the rows, and the record line) avoids re-verifying a record already verified by the same verifier.
Usage: python3 verify_jobs.py OUT.json BASE [BASE ...]"""
import gzip
import hashlib
import json
import os
import sys
import time
from fractions import Fraction as Q

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import o20_verify as OV   # noqa: E402


def rows_used(t, acc):
    """row families used by the leaves and disjunctions branched on (information for the coupled kernel)."""
    if "f" in t:
        for name, _y in t["f"]:
            p = name.split(":")
            fam = p[0]
            if fam == "pk":
                fam = "pk:" + (p[4] if len(p) > 4 else p[3])
            elif fam == "aa":
                fam = "aa:" + p[1] + ":" + p[2]
            acc[fam] = acc.get(fam, 0) + 1
        return
    if "e" in t:
        acc["empty"] = acc.get("empty", 0) + 1
        return
    if "z" in t:
        rows_used(t["lo"], acc)
        rows_used(t["hi"], acc)
        return
    d = "disj:" + t["b"].split(":")[0]
    acc[d] = acc.get(d, 0) + 1
    for sub in t["c"].values():
        rows_used(sub, acc)


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


out, bases = sys.argv[1], sys.argv[2:]
res = json.load(open(out)) if os.path.exists(out) else {}
# per-record cache: key = sha256(verifier sha, holes, cells, signs, strong, record line); a record is verified once
CPATH = os.environ.get("O20_CACHE", os.path.join(HERE, "out", "verify_cache.json"))
NOCACHE = bool(os.environ.get("O20_NOCACHE"))      # O20_NOCACHE=1: verify every record, do not read or write the cache
cache = json.load(open(CPATH)) if (os.path.exists(CPATH) and not NOCACHE) else {}
VSHA = None
res["_verifier_sha256"] = sha(os.path.join(HERE, "o20_verify.py"))
VSHA = res["_verifier_sha256"]
nnew = [0]


def save_cache():
    if NOCACHE:
        return
    tmp = CPATH + ".tmp"
    json.dump(cache, open(tmp, "w"))
    os.replace(tmp, CPATH)
for base in bases:
    t0 = time.time()
    name = os.path.basename(base)
    hdr = json.load(open(base + ".header.json"))
    csha = sha(base + ".jsonl.gz")
    if not NOCACHE and name in res and res[name].get("cert_sha256") == csha and res[name].get("ok"):
        print(name, "unchanged, skipped", flush=True)
        continue
    leaves, tot = [], {"leaves": 0, "z": 0, "b": 0, "minmarg": Q(10 ** 9)}
    used = {}
    sig = json.dumps([VSHA, hdr["holes"], hdr["cells"], hdr["signs"], sorted(hdr["strong"])])
    with gzip.open(base + ".jsonl.gz", "rt") as fh:
        for line in fh:
            key = hashlib.sha256((sig + "\n" + line.strip()).encode()).hexdigest()
            r = json.loads(line)
            if key in cache:
                c = cache[key]
                stt = {"leaves": c["leaves"], "z": c["z"], "b": c["b"], "minmarg": Q(c["minmarg"])}
                for fam, cnt in c["rows_used"].items():
                    used[fam] = used.get(fam, 0) + cnt
            else:
                stt = OV.verify_record(hdr["holes"], hdr["cells"], hdr["signs"], r["box"], hdr["strong"], r["tree"])
                ru = {}
                rows_used(r["tree"], ru)
                for fam, cnt in ru.items():
                    used[fam] = used.get(fam, 0) + cnt
                cache[key] = {"leaves": stt["leaves"], "z": stt["z"], "b": stt["b"], "minmarg": str(stt["minmarg"]), "rows_used": ru}
                nnew[0] += 1
                if nnew[0] % 50 == 0:
                    save_cache()
            leaves.append(r["box"])
            for k in ("leaves", "z", "b"):
                tot[k] += stt[k]
            tot["minmarg"] = min(tot["minmarg"], stt["minmarg"])
    sym = hdr.get("sym01", False)
    if sym:
        assert len(hdr["cells"]) == 2 and hdr["cells"][0] == hdr["cells"][1] and hdr["signs"][0] == hdr["signs"][1]
    cov = OV.covered(leaves, len(hdr["cells"]), sym) if leaves else False
    res[name] = {"path": os.path.relpath(base + ".jsonl.gz", HERE), "cells": hdr["cells"], "signs": hdr["signs"], "holes": hdr["holes"], "strong": hdr["strong"], "sym01": sym,
                 "derived_from": hdr.get("derived_from"), "boxes": len(leaves), "leaves": tot["leaves"],
                 "min_norm_margin": "%.3e" % float(tot["minmarg"]) if leaves else None, "complete": cov, "ok": True,
                 "cert_sha256": csha, "rows_used": dict(sorted(used.items())), "header_sha256": sha(base + ".header.json"), "secs": round(time.time() - t0, 1)}
    print(name, hdr["cells"], hdr["signs"], "boxes", len(leaves), "leaves", tot["leaves"], "minmarg", res[name]["min_norm_margin"],
          "COMPLETE" if cov else "incomplete", "%.0fs" % (time.time() - t0), flush=True)
    json.dump(res, open(out, "w"), indent=1, sort_keys=True)
json.dump(res, open(out, "w"), indent=1, sort_keys=True)
save_cache()
print("records newly verified in this run:", nnew[0])
print("VERIFY_JOBS PASS (all listed certificates valid; completeness per job as printed)")
