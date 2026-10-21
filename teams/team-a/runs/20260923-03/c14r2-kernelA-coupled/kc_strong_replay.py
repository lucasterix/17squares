"""kc_strong_replay.py -- per-file verification of S1/W+/S2-augmented (c14-orbit20 format) certificates with
kc_strong.py, resumable, results in kc_out/TAG/strong.jsonl (one JSON line per certificate file).

Usage: python3 kc_strong_replay.py DIR TAG [--snapshot]
  --snapshot : DIR is a LIVE directory of a running producer.  Every file is first copied byte-for-byte into
               kc_out/TAG/snap/ and the COPY is verified; a tile file whose gzip stream ends mid-record (the
               producer was writing) is verified up to its last complete record and marked truncated.
  DIR : a directory holding point certificates (*.json with a "tree") and/or tile files
        (BASE.header.json + BASE.jsonl.gz); searched non-recursively.
A file whose sha256 is unchanged since a recorded verdict is skipped.  Verdicts:
  PASS        every tree exact-verified; for tile files also the exact covered fraction (COMPLETE iff 1)
  FAIL        a check failed (record index, message, branch path)
  UNSUPPORTED a row / strengthening / feature outside DERIVATION.md + DERIVATION_STRONG.md
"""
import glob
import gzip
import hashlib
import json
import os
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_lib as X          # noqa: E402
import kc_coupled as KC     # noqa: E402
import kc_strong as KS      # noqa: E402


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def holes_of(c):
    if "holes" in c:
        h = [list(x) for x in c["holes"]]
        if "si" in c:
            rep = [list(x) for x in X.hole_orbits()[c["si"]][0]]
            if sorted(map(tuple, rep)) != sorted(map(tuple, h)):
                raise AssertionError("si / holes mismatch")
        return h
    return [list(x) for x in X.hole_orbits()[c["si"]][0]]


def verify_point(p):
    c = json.load(open(p))
    st = KS.check_record(holes_of(c), c["cells"], c["signs"], c["box"], c.get("strong", []), c["tree"])
    return {"kind": "point", "cells": c["cells"], "signs": c["signs"], "box": c["box"], "strong": c.get("strong", []),
            "leaves": st["leaves"], "rowuse": st["rowuse"],
            "minmarg": None if st["minmarg"] is None else float(st["minmarg"])}


ALLOW_TRUNC = False


def verify_tile(base):
    hdr = json.load(open(base + ".header.json"))
    holes = holes_of(hdr)
    N = len(hdr["cells"])
    boxes, tl, mm, rowuse = [], 0, None, {}
    rec_i = -1
    truncated = False
    try:
        with gzip.open(base + ".jsonl.gz", "rt") as fh:
            lines = []
            try:
                for line in fh:
                    lines.append(line)
            except (EOFError, gzip.BadGzipFile, OSError):
                if not ALLOW_TRUNC:
                    raise AssertionError("gzip stream truncated")
                truncated = True
            if truncated and lines and not lines[-1].endswith("\n"):
                lines.pop()
            for rec_i, line in enumerate(lines):
                r = json.loads(line)
                if len(r["box"]) != N:
                    raise AssertionError("box dimension")
                st = KS.check_record(holes, hdr["cells"], hdr["signs"], r["box"], hdr["strong"], r["tree"])
                tl += st["leaves"]
                for k, v in st["rowuse"].items():
                    rowuse[k] = rowuse.get(k, 0) + v
                if st["minmarg"] is not None and (mm is None or st["minmarg"] < mm):
                    mm = st["minmarg"]
                boxes.append(tuple((Fr(a), Fr(b)) for a, b in r["box"]))
    except (AssertionError, KC.Unsupported) as e:
        e.record = rec_i
        raise
    cov = list(boxes)
    if hdr.get("sym01"):
        if not (N == 2 and hdr["cells"][0] == hdr["cells"][1] and hdr["signs"][0] == hdr["signs"][1]):
            raise AssertionError("sym01 without equal cells and signs")
        cov += [(b[1], b[0]) for b in boxes]
    out = {"kind": "tile", "cells": hdr["cells"], "signs": hdr["signs"], "strong": hdr["strong"],
           "sym01": bool(hdr.get("sym01")), "records": len(boxes), "leaves": tl, "rowuse": rowuse,
           "minmarg": None if mm is None else float(mm), "truncated_snapshot": truncated}
    known = {"job", "si", "holes", "cells", "signs", "init", "depth", "sym01", "strong", "aa_pairs", "ta_cores",
             "half", "seeds"}
    out["header_flags_not_used_for_coverage"] = sorted(k for k, v in hdr.items()
                                                       if k not in ("sym01",) and v is True) + \
        sorted(k for k in hdr if k not in known)
    if N == 2:
        cl = [b for b in (KS.clip(b) for b in cov) if b is not None]
        area = KS.union_area(cl)
        dom = (X.MMAX - X.MMIN) ** 2
        out["covered_fraction"] = float(area / dom)
        out["complete"] = (area == dom)
    else:
        out["covered_fraction"] = None
        out["complete"] = None
        out["coverage_note"] = "coverage measure implemented for N = 2 only"
    return out


def main():
    global ALLOW_TRUNC
    d, tag = os.path.abspath(sys.argv[1]), sys.argv[2]
    od = os.path.join(HERE, "kc_out", tag)
    os.makedirs(od, exist_ok=True)
    if "--snapshot" in sys.argv:
        import shutil
        ALLOW_TRUNC = True
        sd = os.path.join(od, "snap")
        os.makedirs(sd, exist_ok=True)
        for p in sorted(glob.glob(os.path.join(d, "*.json")) + glob.glob(os.path.join(d, "*.jsonl.gz"))):
            shutil.copyfile(p, os.path.join(sd, os.path.basename(p)))
        d = sd
    outp = os.path.join(od, "strong.jsonl")
    done = {}
    if os.path.exists(outp):
        for line in open(outp):
            r = json.loads(line)
            done[r["file"]] = r
    items = []
    for p in sorted(glob.glob(os.path.join(d, "*.header.json"))):
        base = p[: -len(".header.json")]
        if os.path.exists(base + ".jsonl.gz"):
            items.append(("tile", base, base + ".jsonl.gz"))
    for p in sorted(glob.glob(os.path.join(d, "*.json"))):
        if p.endswith(".header.json"):
            continue
        try:
            c = json.load(open(p))
        except Exception:
            continue
        if isinstance(c, dict) and "tree" in c and "cells" in c:
            items.append(("point", p, p))
    cnt = {}
    with open(outp, "a") as fh:
        for kind, key, dataf in items:
            rel = os.path.relpath(dataf, HERE)
            h = sha(dataf)
            hh = sha(key + ".header.json") if kind == "tile" else None
            prev = done.get(rel)
            if prev and prev.get("sha256") == h and prev.get("header_sha256") == hh:
                cnt[prev["verdict"]] = cnt.get(prev["verdict"], 0) + 1
                continue
            t0 = time.time()
            base = {"file": rel, "sha256": h, "header_sha256": hh}
            try:
                r = verify_point(key) if kind == "point" else verify_tile(key)
                base.update(r)
                base["verdict"] = "PASS"
            except KC.Unsupported as e:
                base.update({"verdict": "UNSUPPORTED", "why": str(e)[:300], "record": getattr(e, "record", None)})
            except KC.LeafFail as e:
                base.update({"verdict": "FAIL", "why": str(e.args[0])[:300],
                             "path": (e.args[1] if len(e.args) > 1 else [])[:40], "record": getattr(e, "record", None)})
            except (AssertionError, KeyError, ValueError) as e:
                base.update({"verdict": "FAIL", "why": str(e)[:300], "record": getattr(e, "record", None)})
            base["secs"] = round(time.time() - t0, 1)
            fh.write(json.dumps(base) + "\n")
            fh.flush()
            cnt[base["verdict"]] = cnt.get(base["verdict"], 0) + 1
            print(os.path.basename(key), base["verdict"], base.get("leaves", ""), base.get("covered_fraction", ""),
                  base.get("why", "")[:120], flush=True)
    print("strong verdicts:", cnt, flush=True)


if __name__ == "__main__":
    main()
