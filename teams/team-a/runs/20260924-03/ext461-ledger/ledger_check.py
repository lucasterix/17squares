#!/usr/bin/env python3
"""ext461-ledger: bookkeeping consistency check across the EXT461 evidence.

Standard library only; never run with -O (explicit checks, no asserts).
Reads recorded OUTPUTS only. It imports and executes no EXT461 code and no
worker checker. It establishes no new mathematics. It checks that the numbers
the ledger cites are the numbers in the recorded files, that every file hash
matches its record, and that the independent per-row results agree row by row.

usage: python3 ledger_check.py E WORKTREE OUT.json
  E        = .../scratchpad/ext461   (acquired repo + run outputs)
  WORKTREE = the 17squares-team-a worktree root
"""
import hashlib
import json
import os
import sys
from fractions import Fraction

CERT_SHA = "0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec"
GAMMA = 1000020517
M = 16998427356
NROWS = 7853
SENT = {2 ** 60, 2 ** 53 - 1}

fails = []


def need(cond, msg):
    if not cond:
        fails.append(msg)
    return cond


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def jl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def main():
    E, W, out = sys.argv[1], sys.argv[2], sys.argv[3]
    rep = {}
    repo = os.path.join(E, "repo")
    r2 = os.path.join(E, "runs/ext461-replay-2/r2")
    r1 = os.path.join(E, "runs/ext461-replay/r1")

    # 0. certificate pin
    c = sha(os.path.join(repo, "global-certificate.json"))
    need(c == CERT_SHA, "certificate sha mismatch")
    rep["certificate_sha256_ok"] = c == CERT_SHA

    # 1. r2 output hashes vs recorded 10-output-hashes.txt
    recorded = {}
    with open(os.path.join(r2, "logs/10-output-hashes.txt")) as f:
        for line in f:
            h, p = line.split()
            recorded[os.path.relpath(p, r2)] = h
    hashes_ok = {}
    for rel, h in sorted(recorded.items()):
        hashes_ok[rel] = need(sha(os.path.join(r2, rel)) == h, "r2 hash " + rel)
    rep["r2_output_hashes_match_record"] = hashes_ok
    small = os.path.join(W, "teams/team-a/runs/20260924-04/ext461-replay-2/r2_small")
    rep["r2_small_verify_RESULT_equal"] = need(
        sha(os.path.join(small, "verify_RESULT.json")) == recorded["out/verify/RESULT.json"],
        "r2_small verify_RESULT differs")

    # 2. r2 verdict, python engine rows, JS engine
    res = json.load(open(os.path.join(r2, "out/verify/RESULT.json")))
    need(res["status"] == "PASS_TWO_COMPLETE_EXACT_REPLAYS", "r2 status")
    need(res["certificate_sha256"] == CERT_SHA, "r2 cert")
    need(res["intervals"] == NROWS, "r2 intervals")
    need(res["strict_lower_bound"] == "461300/99853", "r2 bound")
    need(res["minimum_charge_units"] == GAMMA and res["budget_units"] == M, "r2 gamma/M")
    need(res["minimum_containment_margin"] == "1/1000000000000", "r2 margin")
    need(res["histograms_identical"] is True, "r2 hist flag")
    rep["r2_RESULT"] = res

    py = json.load(open(os.path.join(r2, "out/verify/python.json")))
    rows = py["rows"]
    need([r["row"] for r in rows] == list(range(NROWS)), "r2 python rows not exactly 0..7852 in order")
    r2min = {r["row"]: r["minimum_units"] for r in rows}
    need(all(GAMMA <= v < 2 ** 53 and v not in SENT for v in r2min.values()), "r2 python row value range")
    need(all(r["slabs"] > 0 and r["cells"] > 0 for r in rows), "r2 python slabs/cells")
    hist = {}
    for v in r2min.values():
        hist[v] = hist.get(v, 0) + 1
    pyhist = {int(k): v for k, v in py["histogram"].items()}
    need(hist == pyhist, "r2 python histogram != rows")
    js = json.load(open(os.path.join(r2, "out/verify/secondary/RESULT.json")))
    jshist = {int(k): v for k, v in js["histogram"].items()}
    need(js["status"] == "PASS_FULL_EXACT_BIGINT_REPLAY" and js["range"] == [0, NROWS]
         and js["escape_rows"] == [] and js["minimum_units"] == GAMMA, "r2 js fields")
    need(jshist == pyhist, "r2 js histogram != python histogram")
    argmin = sorted(k for k, v in r2min.items() if v == GAMMA)
    rep["r2_python"] = {"rows": len(rows), "min": min(r2min.values()), "argmin_rows": argmin,
                        "distinct": len(hist), "slabs": py["slabs"], "cells": py["cells"],
                        "seconds": round(py["seconds"], 1)}
    rep["r2_js"] = {"center_slabs": js["center_slabs"], "ranges": js["ranges"],
                    "seconds": round(js["seconds"], 1), "hist_equal_python": jshist == pyhist}

    # 3. shipped per-row evidence (comparison target only)
    sp = json.load(open(os.path.join(repo, "evidence/release-replay/python.json")))
    spmin = {r["row"]: r["minimum_units"] for r in sp["rows"]}
    rep["shipped_rows_equal_r2"] = need(spmin == r2min, "shipped rows != r2 rows")
    rep["seconds_differ_from_shipped"] = need(abs(sp["seconds"] - py["seconds"]) > 1, "same seconds")

    # 4. r1 JS (fresh, --jobs 1) vs r2 JS
    r1js = json.load(open(os.path.join(r1, "out/verify/secondary/RESULT.json")))
    need({int(k): v for k, v in r1js["histogram"].items()} == jshist
         and r1js["minimum_units"] == GAMMA and r1js["center_slabs"] == js["center_slabs"],
         "r1 JS != r2 JS")
    rep["r1_js_equal_r2_js"] = not any(f.startswith("r1 JS") for f in fails)
    rep["r1_python_json_exists"] = os.path.exists(os.path.join(r1, "out/verify/python.json"))

    # 5. ext461-indep full independent cover (own algorithm)
    ind = os.path.join(E, "runs/ext461-indep")
    parts = {"fullA.jsonl": "dfc2497bed8a5d79dee5059a7ef0f12dedf359a3af8fa7a3f15b0958f23ceb84",
             "fullB.jsonl": "6aa5108c07f93ca129fb90d8081b68502f02a02677744d96436da21a5455d6ac"}
    irows = []
    for name, h in parts.items():
        need(sha(os.path.join(ind, name)) == h, "indep part hash " + name)
        irows += jl(os.path.join(ind, name))
    ids = [r["row"] for r in irows]
    need(sorted(ids) == list(range(NROWS)), "indep rows not exactly once")
    imin = {r["row"]: r["min_units"] for r in irows}
    need(all(r["argmin_verified"] is True and r["witness_agree"] is True for r in irows),
         "indep witness flags")
    need(imin == r2min, "indep rows != r2 rows")
    rep["indep_full_cover"] = {"rows": len(irows), "unique": len(set(ids)),
                               "all_rows_equal_r2_fresh": imin == r2min,
                               "witnesses": sum(r["witnesses"] for r in irows),
                               "min": min(imin.values())}

    # 6. xaudit own cover: PARTIAL (report section 3c is PENDING)
    xa = os.path.join(E, "runs/xaudit-ext461-indep")
    xrows = []
    for p in ("full_A.jsonl", "full_B.jsonl"):
        fp = os.path.join(xa, p)
        if os.path.exists(fp):
            xrows += jl(fp)
    xids = [r["row"] for r in xrows]
    xeq = all(r["min"] == r2min[r["row"]] and r["argmin_direct"] == r["min"]
              and r["witness_ok"] is True and r["sha"] == CERT_SHA[:16] for r in xrows)
    need(len(xids) == len(set(xids)), "xaudit duplicate rows")
    need(xeq, "xaudit partial rows disagree")
    done_marker = False
    for p in ("full_A.log", "full_B.log"):
        fp = os.path.join(xa, p)
        if os.path.exists(fp):
            done_marker = done_marker or ("DONE" in open(fp).read())
    rep["xaudit_own_cover"] = {"rows_present": len(set(xids)), "of": NROWS,
                               "ranges": [[min(x for x in xids if x < 3927), max(x for x in xids if x < 3927)],
                                          [min(x for x in xids if x >= 3927), max(x for x in xids if x >= 3927)]]
                               if xids else [],
                               "all_present_rows_equal_r2": xeq, "complete": len(set(xids)) == NROWS,
                               "done_marker": done_marker}

    # 7. exact arithmetic and negative control (Fraction)
    b = Fraction(461300, 99853)
    need(b == Fraction(4613, 1000) / Fraction(99853, 100000), "bound != L/A")
    need(17 * GAMMA - M == 1921433, "surplus")
    U = Fraction(json.load(open(os.path.join(W, "archive/legacy_workspace/candidate_data.json")))["L"])
    V = Fraction(11689, 2500)
    wp = Fraction(147, 32)
    chain = wp < b < Fraction(46755, 10000) < U < V
    need(chain, "147/32 < bound < 4.6755 < U < V fails")
    rep["arithmetic"] = {"surplus": 17 * GAMMA - M, "bound_eq_L_over_A": True,
                         "chain_147/32<bound<4.6755<U<V": chain,
                         "U_minus_bound_floor_1e6": str(Fraction(int((U - b) * 10 ** 6), 10 ** 6)),
                         "bound_minus_147/32_floor_1e6": str(Fraction(int((b - wp) * 10 ** 6), 10 ** 6))}

    rep["fails"] = fails
    rep["status"] = "LEDGER_CHECK_PASS" if not fails else "LEDGER_CHECK_FAIL"
    with open(out, "w") as f:
        json.dump(rep, f, indent=1, sort_keys=True)
    print(rep["status"], "fails=%d" % len(fails),
          "indep_rows_equal=%s" % rep["indep_full_cover"]["all_rows_equal_r2_fresh"],
          "xaudit_rows=%d/%d" % (rep["xaudit_own_cover"]["rows_present"], NROWS))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
