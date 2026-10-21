"""sk_closure.py -- per-record verdicts, exact coverage and the si-20 closure, recomputed ONLY from what my
kernel verified (out/verdicts_shard*.jsonl written by sk_verify.py).

Usage: python3 sk_closure.py VERDICTS.json CLOSURE.json [SHARDFILES ...]   (default: out/verdicts_shard*.jsonl[.gz])

Rules (my own; REPORT.txt s4):
 * a record counts only if its verdict is PASS for the CURRENT pinned bytes of its line (sha16 re-checked);
 * types tau = (cell, sign); a single job (N = 1) certifies boxes for tau; a pair job certifies boxes for the
   ordered pair (tau_0, tau_1) of its header; pairs are stored with a canonical order of the two types (box
   coordinates swapped with them), which is exact because the two T squares are told apart by their types;
 * for a pair of EQUAL types, label exchange maps the packing's point (t0, t1) to (t1, t0) of the same job,
   so the swapped box is excluded as well (added for every equal-type job; no other symmetry is used);
 * a type (pair) is CLOSED iff the union of its certified closed boxes, clipped to the domain, equals
   [1/128, 41422/100000]^N exactly (strip sweep with exact Fractions);
 * closure: all multisets of three types from the 18 (cell, sign) types; a multiset is excluded iff one of
   its types is a closed single or one of its three sub-pairs is a closed pair.
"""
import glob
import gzip
import hashlib
import itertools
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sk_strong as SK      # noqa: E402
import sk_verify as SV      # noqa: E402

X = SK.X
LO, HI = X.MMIN, X.MMAX


def tname(t):
    return f"{t[0]}{'+' if t[1] > 0 else '-'}"


def clip(box):
    out = []
    for a, b in box:
        a, b = max(a, LO), min(b, HI)
        if a > b:
            return None
        out.append((a, b))
    return tuple(out)


def cover1(ivs):
    """exact: union of closed intervals covers [LO, HI]?  returns (ok, covered length)."""
    ivs = sorted(i for i in ivs if i is not None)
    cur = LO
    gaps = []
    length = Fr(0)
    for a, b in ivs:
        if a > cur:
            gaps.append((cur, a))
        if b > cur:
            length += b - max(a, cur)
            cur = b
    if cur < HI:
        gaps.append((cur, HI))
    return (not gaps, length, gaps[:3])


def cover2(boxes):
    """exact strip sweep over x; in each strip the closed y-intervals of the boxes spanning it must cover
    [LO, HI].  Returns (ok, area, first uncovered strips)."""
    bs = [b for b in boxes if b is not None and b[0][0] < b[0][1] and b[1][0] < b[1][1]]
    xs = sorted(set([LO, HI] + [b[0][0] for b in bs] + [b[0][1] for b in bs]))
    area = Fr(0)
    bad = []
    for x0, x1 in zip(xs, xs[1:]):
        ivs = [b[1] for b in bs if b[0][0] <= x0 and x1 <= b[0][1]]
        ok, length, gaps = cover1(ivs)
        area += (x1 - x0) * length
        if not ok and len(bad) < 3:
            bad.append({"x": [str(x0), str(x1)], "y_gaps": [[str(a), str(b)] for a, b in gaps]})
    # degenerate boxes (zero width) cannot matter for a closed cover of positive-width strips; every
    # strip [x0, x1] of positive width is covered, and closed strips tile [LO, HI]^2.
    return (not bad, area, bad)


def main():
    outv, outc = sys.argv[1], sys.argv[2]
    shards = sys.argv[3:] or sorted(glob.glob(os.path.join(HERE, "out", "verdicts_shard*.jsonl*")))
    pins = SV.pinned()
    recs = {}
    for sp in shards:
        fh = gzip.open(sp, "rt") if sp.endswith(".gz") else open(sp)
        for line in fh:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            recs[(r["job"], r["i"])] = r
    jobs = SV.default_jobs(pins)
    verd = {"worker": "si20-kernel-check", "kernel": "sk_strong.py on kernel/kc_coupled.py + kernel/xa_lib.py",
            "producer_commit": "431e83c", "jobs": {}}
    cov = {}
    totals = {"records": 0, "PASS": 0, "FAIL": 0, "UNSUPPORTED": 0, "MISSING": 0, "leaves": 0, "empty_leaves": 0}
    rowuse_all = {}
    minm = None
    universe, _ = SK.cell_universe([[1, 1], [2, 2]])
    types = [(c, g) for c in universe for g in (1, -1)]
    order = {t: q for q, t in enumerate(types)}
    for base in jobs:
        job = os.path.basename(base)
        hp, dp = base + ".header.json", base + ".jsonl.gz"
        relh, reld = os.path.relpath(hp, SV.PROD), os.path.relpath(dp, SV.PROD)
        hs, ds = SV.sha_file(hp), SV.sha_file(dp)
        if pins.get(relh) != hs or pins.get(reld) != ds:
            raise SystemExit("pinned bytes changed: " + job)
        hdr = json.load(open(hp))
        with gzip.open(dp, "rb") as g:
            lines = g.read().split(b"\n")
        if lines and lines[-1] == b"":
            lines.pop()
        N = len(hdr["cells"])
        tys = [(c, g) for c, g in zip(hdr["cells"], hdr["signs"])]
        j = {"file": reld, "sha256": ds, "header_sha256": hs, "cells": hdr["cells"], "signs": hdr["signs"],
             "strong": hdr["strong"], "records": len(lines), "pass": 0, "fail": 0, "unsupported": 0,
             "missing": 0, "leaves": 0, "empty_leaves": 0, "minmarg": None, "rowuse": {}, "per_record": [],
             "failures": []}
        if N == 1:
            key = ("S", tys[0])
            perm = (0,)
        else:
            a, b = tys
            if order[a] <= order[b]:
                key, perm = ("P", a, b), (0, 1)
            else:
                key, perm = ("P", b, a), (1, 0)
        cb = cov.setdefault(key, {"boxes": [], "jobs": []})
        cb["jobs"].append(job)
        for i, raw in enumerate(lines):
            h = hashlib.sha256(raw).hexdigest()[:16]
            r = recs.get((job, i))
            totals["records"] += 1
            if r is None or r["sha"] != h:
                j["missing"] += 1
                totals["MISSING"] += 1
                j["per_record"].append([i, "MISSING", 0, None, h])
                continue
            v = r["v"]
            totals[v] += 1
            j["per_record"].append([i, v, r.get("n", 0), r.get("mm"), h])
            if v != "PASS":
                j["fail" if v == "FAIL" else "unsupported"] += 1
                j["failures"].append({"i": i, "verdict": v, "why": r.get("why"), "path": r.get("path")})
                continue
            j["pass"] += 1
            j["leaves"] += r["n"]
            j["empty_leaves"] += r.get("e", 0)
            totals["leaves"] += r["n"]
            totals["empty_leaves"] += r.get("e", 0)
            if r.get("mm") is not None:
                mmv = float(r["mm"])
                j["minmarg"] = mmv if j["minmarg"] is None else min(j["minmarg"], mmv)
                minm = mmv if minm is None else min(minm, mmv)
            for k, vv in r.get("ru", {}).items():
                j["rowuse"][k] = j["rowuse"].get(k, 0) + vv
                rowuse_all[k] = rowuse_all.get(k, 0) + vv
            box = tuple((Fr(x), Fr(y)) for x, y in r["box"])
            box = tuple(box[q] for q in perm)
            cb["boxes"].append(box)
            if N == 2 and tys[0] == tys[1]:
                cb["boxes"].append((box[1], box[0]))           # label exchange (equal types only)
        if not j["failures"]:
            del j["failures"]
        verd["jobs"][job] = j
    verd["totals"] = totals
    verd["rowuse"] = rowuse_all
    verd["min_normalised_margin"] = minm
    verd["per_record_format"] = "[record index, verdict, exact leaves, min normalised margin (float), sha256(line)[:16]]"
    json.dump(verd, open(outv, "w"), separators=(",", ":"))

    # ---------------- coverage and closure
    cres = {}
    closed_s, closed_p = set(), set()
    for key, cb in sorted(cov.items(), key=lambda kv: str(kv[0])):
        cl = [clip(b) for b in cb["boxes"]]
        if key[0] == "S":
            ok, length, gaps = cover1([c[0] for c in cl if c is not None])
            frac = float(length / (HI - LO))
            name = tname(key[1])
            if ok:
                closed_s.add(key[1])
        else:
            ok, area, gaps = cover2(cl)
            frac = float(area / (HI - LO) ** 2)
            name = tname(key[1]) + "," + tname(key[2])
            if ok:
                closed_p.add((key[1], key[2]))
        cres[name] = {"kind": "single" if key[0] == "S" else "pair", "jobs": cb["jobs"],
                      "certified_boxes_incl_swaps": len(cb["boxes"]), "covered_fraction": frac,
                      "COMPLETE": ok, "first_gaps": None if ok else [str(g) for g in gaps][:3]}
    ms = list(itertools.combinations_with_replacement(range(len(types)), 3))
    open_ms = []
    witness = []
    for m in ms:
        tys3 = [types[q] for q in m]
        label = ",".join(tname(t) for t in tys3)
        cs = [t for t in tys3 if t in closed_s]
        if cs:
            witness.append([label, "single " + tname(cs[0])])
            continue
        hit = None
        for x, y in ((0, 1), (0, 2), (1, 2)):
            a, b = tys3[x], tys3[y]
            pr = (a, b) if order[a] <= order[b] else (b, a)
            if pr in closed_p:
                hit = pr
                break
        if hit is None:
            open_ms.append([tname(t) for t in tys3])
            witness.append([label, "OPEN"])
        else:
            witness.append([label, "pair " + tname(hit[0]) + "," + tname(hit[1])])
    clo = {"domain_m": [str(LO), str(HI)], "types": [tname(t) for t in types],
           "closed_single_types": sorted(tname(t) for t in closed_s),
           "closed_pair_types": sorted(tname(a) + "," + tname(b) for a, b in closed_p),
           "coverage": cres, "multisets_total": len(ms), "multisets_open": len(open_ms),
           "open_multisets": open_ms[:50], "records_used": totals["PASS"],
           "rule": "excluded iff some type is a closed single or some sub-pair is a closed pair",
           "per_multiset_witness": witness}
    with open(outc, "w") as fh:
        body = {k: v for k, v in clo.items() if k != "per_multiset_witness"}
        s = json.dumps(body, indent=1)
        fh.write(s[:-2] + ',\n "per_multiset_witness": [\n' +
                 ",\n".join(json.dumps(w) for w in witness) + "\n ]\n}\n")
    print("records", totals)
    print("closed singles", len(closed_s), sorted(tname(t) for t in closed_s))
    print("closed pairs", len(closed_p), sorted(tname(a) + "," + tname(b) for a, b in closed_p))
    for n_, c_ in cres.items():
        if not c_["COMPLETE"]:
            print("INCOMPLETE", n_, "%.6f" % c_["covered_fraction"])
    print("open multisets of three (cell, sign) types:", len(open_ms), "of", len(ms))


if __name__ == "__main__":
    main()
