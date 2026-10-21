"""aud_boxes.py -- c14-cut3-audit (NON-AUTHOR), Team A run 20260924-07.

Own exact (Fraction) re-derivation of
  (1) the cut constants (CUT3-DOMAIN arithmetic),
  (2) the residual job list of the L2 residual orbits (constant si 12, moving si 4, moving si 138),
  (3) the classification of EVERY open box of those jobs against the closed cut domain D_N,
      the strict (open-boundary) variant, the r3-only and r2-only variants, and exact kept volumes,
  (4) a comparison with the producer's cut3_result.json (read as DATA only).
No producer, kernel or auditor module is imported.  Stdlib only.  Never run with -O (no asserts are
load-bearing: every check is an explicit comparison that is counted and reported).

Usage (worktree root):  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-07/c14-cut3-audit/aud_boxes.py
Writes aud_boxes.json next to this file; prints AUD BOXES PASS or AUD BOXES FAIL.
"""
import hashlib
import json
import os
import sys
from collections import Counter, defaultdict
from fractions import Fraction as Q

ROOT = os.getcwd()
HERE = os.path.dirname(os.path.abspath(__file__))
MERGE = os.path.join(ROOT, "teams/team-a/runs/20260923-03/c14r2-merge")
LEDGER = os.path.join(ROOT, "teams/team-a/runs/20260924-06/c14-residual-ledger/ledger.json")
PRODUCER = os.path.join(ROOT, "teams/team-a/runs/20260924-07/c14-cut3/cut3_result.json")

PINS = {  # sha256 pinned in the brief / committed manifests (checked below)
    "MERGED_R2_CERT_MANIFEST.json": "18af8575b1748d9d758da402f3efa883e1d789940b9a811fd5c070010a22a77d",
    "open_signs.json": "5069793836f49da26bd0fd462d22e43c7742e3af1f4c794e4160708b3c191e97",
    "ledger.json": "627ee0d1bbdfcbd1bce6bd853df4b683e1134c48b7c445b7e63a004c779dc754",
}
LEVELS = ["singles", "pairs", "triples", "cpairs", "ctriples",
          "msingles", "mpairs", "mtriples", "mcpairs", "mctriples"]

# ---------------------------------------------------------------- constants
R3 = Q(110276394, 2 ** 32)
R2 = Q(54310919, 2 ** 30)
M = Q(41422, 100000)
MMIN = Q(1, 128)
W1 = Q(21, 20)
W0 = Q(5479, 5000)
FAILS = []


def check(cond, msg):
    if not cond:
        FAILS.append(msg)
    return bool(cond)


def w_of(m):
    """w = cos t + sin t with m = tan(t/2): (1 + 2m - m^2)/(1 + m^2)."""
    return (1 + 2 * m - m * m) / (1 + m * m)


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def constants():
    out = {}
    # A squares: t <= 1/64 => w = cos t + sin t <= 1 + sin t <= 1 + t <= 65/64
    out["65/64 < 21/20 < 5479/5000"] = check(Q(65, 64) < W1 < W0, "A-square width order")
    out["w(r3) < 21/20"] = check(w_of(R3) < W1, "w(r3) < 21/20")
    out["w(r2) < 5479/5000"] = check(w_of(R2) < W0, "w(r2) < W0")
    # w increasing on [0, sqrt2-1]: w'(m) = 2(1-2m-m^2)/(1+m^2)^2; r3 < r2 < sqrt2-1 <= M
    out["1/128 < r3 < r2"] = check(MMIN < R3 < R2, "MMIN<r3<r2")
    out["r2^2+2r2-1 < 0"] = check(R2 * R2 + 2 * R2 - 1 < 0, "r2 < sqrt2-1")
    out["M^2+2M-1 > 0"] = check(M * M + 2 * M - 1 > 0, "M > sqrt2-1")
    # roots: w(m) = 21/20 <=> 41 m^2 - 40 m + 1 = 0 ; w(m) = 5479/5000 <=> 10479 m^2 - 10000 m + 479 = 0
    p1 = lambda m: 41 * m * m - 40 * m + 1
    p0 = lambda m: 10479 * m * m - 10000 * m + 479
    out["p1(r3) > 0 and r3 < 20/41 (r3 below smaller root)"] = check(p1(R3) > 0 and R3 < Q(20, 41), "r3 root side")
    out["p0(r2) > 0 and r2 < 5000/10479 (r2 below smaller root)"] = check(p0(R2) > 0 and R2 < Q(5000, 10479), "r2 root side")
    # gaps to the exact thresholds (display only): smallest m with w(m) >= 21/20 is (20 - sqrt359)/41
    out["approx"] = {"r3": float(R3), "m*(21/20)": (20 - 359 ** 0.5) / 41, "r2": float(R2),
                     "m**(5479/5000)": (10000 - (10 ** 8 - 4 * 10479 * 479) ** 0.5) / (2 * 10479),
                     "note": "floats are display only"}
    return out


# ---------------------------------------------------------------- inputs
def cellname(region):
    r = list(region)
    if len(r) == 2:
        r = [r[0], "*", r[1], "*"]
    return "".join(str(x) for x in r)


def tokens_of(rec):
    return [("p" if s > 0 else "m") + cellname(r) for r, s in zip(rec["regions"], rec["signs"])]


def load_jobs():
    jobs = {}
    for lv in LEVELS:
        p = os.path.join(MERGE, "certs", lv + "_summary.json")
        if not os.path.exists(p):
            continue
        for r in json.load(open(p)):
            check(r["job"] not in jobs, "duplicate job " + r["job"])
            jobs[r["job"]] = (lv, r)
    return jobs


def parse_open(rec):
    """list of (box as tuple of (a,b) Fractions, tag) ; tag '-' when absent."""
    n = len(rec["regions"])
    out = []
    for b in rec["open"]:
        if len(b) == n:
            iv, tag = b, "-"
        elif len(b) == n + 1:
            iv, tag = b[:n], b[n]
        else:
            FAILS.append("bad open entry in " + rec["job"])
            continue
        box = tuple((Q(x[0]), Q(x[1])) for x in iv)
        for a, c in box:
            check(MMIN <= a < c <= M, "box outside [1/128,M] or empty in " + rec["job"])
        out.append((box, tag))
    return out


def is_submultiset(small, big):
    cs, cb = Counter(small), Counter(big)
    return all(cb[k] >= v for k, v in cs.items())


# ---------------------------------------------------------------- classification
def need(n):
    """number of coordinates that must be >= r2 in D_n (1 -> 0, 2 -> 1, 3 -> 2)."""
    return max(0, n - 1)


def classify(box, use_r3=True, use_r2=True, strict=False):
    """exact: 'removed' (B cap D empty), 'unchanged' (B subset D), 'reduced' otherwise.
    D = [lo,M]^n cap {#(m_i >= r2) >= n-1}, lo = r3 (or MMIN when r3 disabled); r2 disabled -> no count condition.
    strict: removal against the open-boundary set {m_i > r3, #(m_i > r2) >= n-1} (actual tilts; m <= sqrt2-1 < M)."""
    n = len(box)
    lo = R3 if use_r3 else MMIN
    k = need(n) if use_r2 else 0
    a = [x[0] for x in box]
    b = [x[1] for x in box]
    if strict:
        meets = all(x > lo for x in b) if use_r3 else True
        meets = meets and sum(1 for x in b if x > R2) >= k
    else:
        meets = all(x >= lo for x in b) and sum(1 for x in b if x >= R2) >= k
    if not meets:
        return "removed"
    inside = all(x >= lo for x in a) and sum(1 for x in a if x >= R2) >= k
    return "unchanged" if inside else "reduced"


def kept_volume(box):
    """exact volume of B cap D_n (closed, combined cut)."""
    n = len(box)
    lo_len, hi_len = [], []
    for a, b in box:
        lo_len.append(max(Q(0), min(b, R2) - max(a, R3)))
        hi_len.append(max(Q(0), min(b, M) - max(a, R2)))
    tot = Q(0)
    for mask in range(1 << n):
        S = [i for i in range(n) if mask >> i & 1]
        if len(S) < need(n):
            continue
        v = Q(1)
        for i in range(n):
            v *= hi_len[i] if i in S else lo_len[i]
        tot += v
    return tot


def volume(box):
    v = Q(1)
    for a, b in box:
        v *= b - a
    return v


def main():
    res = {"constants": constants(), "pins": {}}
    for name, pth in (("MERGED_R2_CERT_MANIFEST.json", os.path.join(MERGE, "MERGED_R2_CERT_MANIFEST.json")),
                      ("open_signs.json", os.path.join(MERGE, "open_signs.json")),
                      ("ledger.json", LEDGER)):
        h = sha(pth)
        res["pins"][name] = check(h == PINS[name], "pin " + name) and h
    man = json.load(open(os.path.join(MERGE, "MERGED_R2_CERT_MANIFEST.json")))["certs"]["files"]
    for lv in LEVELS:
        fn = lv + "_summary.json"
        p = os.path.join(MERGE, "certs", fn)
        if os.path.exists(p):
            res["pins"][fn] = check(sha(p) == man[fn]["sha256"], "summary pin " + fn)
    jobs = load_jobs()
    ledger = json.load(open(LEDGER))
    osg = json.load(open(os.path.join(MERGE, "open_signs.json")))
    orbit_keys = {("constant", 12), ("moving", 4), ("moving", 138)}
    res["orbits"] = {}
    tot = Counter()
    per_variant = defaultdict(Counter)
    removed_detail = Counter()
    reduced_shape_ok = 0
    reduced_n = 0
    touching = 0
    job_rows = {}
    for o in ledger["orbits"]:
        key = (o["family"], o["si"])
        if key not in orbit_keys:
            continue
        L2 = o["levels"]["L2"]
        open_classes = [c.split() for ms, cl in L2["open"].items() for c in cl]
        moving = o["family"] == "moving"
        # own residual job list: non-single jobs of this family and si keyed by a sub-multiset of an open class
        mine = []
        for j, (lv, rec) in jobs.items():
            if lv.startswith("m") != moving or rec["si"] != o["si"] or lv.endswith("singles"):
                continue
            tk = tokens_of(rec)
            if any(is_submultiset(tk, c) for c in open_classes):
                mine.append(j)
        ledger_list = sorted(x["job"] for x in L2["attempted_incomplete_jobs"])
        check(sorted(mine) == ledger_list, f"residual list differs from ledger for {key}")
        # every residual job must be incomplete (else the class would be closed if verified)
        n_complete = sum(1 for j in mine if not jobs[j][1]["open"])
        check(n_complete == 0, f"complete job keyed by an open class in {key}")
        cls_count = len(open_classes)
        orow = {"n_open_classes": cls_count, "n_open_multisets": len(L2["open"]), "residual_jobs": len(mine),
                "jobs": {}}
        for j in sorted(mine):
            lv, rec = jobs[j]
            boxes = parse_open(rec)
            cnt = Counter()
            ov = Q(0)
            kv = Q(0)
            tags = Counter()
            certfile = os.path.exists(os.path.join(MERGE, "certs", j + ".jsonl.gz"))
            for box, tag in boxes:
                c = classify(box)
                cnt[c] += 1
                tags[(tag, c)] += 1
                for var, kw in (("closed", {}), ("strict", {"strict": True}), ("r3_only", {"use_r2": False}),
                                ("r2_only", {"use_r3": False}), ("r2_only_strict", {"use_r3": False, "strict": True}),
                                ("r3_only_strict", {"use_r2": False, "strict": True})):
                    per_variant[var][classify(box, **kw)] += 1
                for a, b in box:
                    for x in (a, b):
                        if x == R3 or x == R2:
                            touching += 1
                ov += volume(box)
                kvol = kept_volume(box)
                kv += kvol
                if c == "removed":
                    check(kvol == 0, "removed box with kept volume " + j)
                    # which coordinate(s) lie wholly below r3
                    low = [i for i, (a, b) in enumerate(box) if b < R3]
                    cells = [tokens_of(rec)[i][1:] for i in low]
                    removed_detail[(j, tag, tuple(cells))] += 1
                elif c == "unchanged":
                    check(kvol == volume(box), "unchanged box with smaller kept volume " + j)
                else:
                    reduced_n += 1
                    check(0 < kvol < volume(box), "reduced box kept volume not strictly between " + j)
                    straddle = [i for i, (a, b) in enumerate(box) if a < R3 < b]
                    others_hi = all(box[i][0] >= R2 for i in range(len(box)) if i not in straddle)
                    if len(straddle) == 1 and others_hi:
                        reduced_shape_ok += 1
                        # then B cap D is the single box with that coordinate cut to [r3, b]
                        i = straddle[0]
                        piece = list(box)
                        piece[i] = (R3, box[i][1])
                        check(volume(tuple(piece)) == kvol, "reduced piece volume mismatch " + j)
            row = {"level": lv, "tokens": tokens_of(rec), "n_open": len(boxes), "removed": cnt["removed"],
                   "reduced": cnt["reduced"], "unchanged": cnt["unchanged"], "open_volume": str(ov),
                   "kept_volume": str(kv), "kept_fraction_approx": round(float(kv / ov), 6) if ov else None,
                   "certfile": certfile, "by_tag": {f"{t}:{c}": v for (t, c), v in sorted(tags.items())}}
            orow["jobs"][j] = row
            job_rows[j] = row
            tot.update(cnt)
        res["orbits"][f"{o['family']}:{o['si']}"] = orow
    res["totals_closed"] = dict(tot)
    res["variants"] = {k: dict(v) for k, v in per_variant.items()}
    res["n_jobs"] = len(job_rows)
    res["n_open_boxes"] = sum(r["n_open"] for r in job_rows.values())
    res["endpoints_equal_r3_or_r2"] = touching
    res["reduced_boxes"] = reduced_n
    res["reduced_single_straddle_others_ge_r2"] = reduced_shape_ok
    res["removed_detail"] = [[j, t, list(c), n] for (j, t, c), n in sorted(removed_detail.items())]
    res["n_summary_only_jobs"] = sum(1 for r in job_rows.values() if not r["certfile"])
    # ------------------------------------------------ compare with producer data
    cmp = {"job_count_mismatch": [], "volume_mismatch": []}
    if os.path.exists(PRODUCER):
        P = json.load(open(PRODUCER))
        pj = {}
        for ok, ov in P["orbits"].items():
            if ok.startswith("L2:"):
                pj.update(ov["jobs"])
        check(sorted(pj) == sorted(job_rows), "producer L2 job set differs")
        for j, r in job_rows.items():
            p = pj.get(j)
            if p is None:
                continue
            if (p["removed"], p["reduced"], p["unchanged"], p["n_open"]) != (r["removed"], r["reduced"], r["unchanged"], r["n_open"]):
                cmp["job_count_mismatch"].append(j)
            if Q(p["kept_volume_after_cut"]) != Q(r["kept_volume"]) or Q(p["open_volume"]) != Q(r["open_volume"]):
                cmp["volume_mismatch"].append(j)
        pt = P["totals"]["by_level"]["L2"]
        cmp["producer_L2_totals"] = pt
        check(pt.get("removed", 0) == tot["removed"] and pt.get("reduced", 0) == tot["reduced"]
              and pt.get("unchanged", 0) == tot["unchanged"], "producer totals differ")
        check(not cmp["job_count_mismatch"], "producer per-job counts differ")
        check(not cmp["volume_mismatch"], "producer per-job volumes differ")
    res["producer_comparison"] = cmp
    res["fails"] = FAILS
    json.dump(res, open(os.path.join(HERE, "aud_boxes.json"), "w"), indent=1)
    print("constants:", {k: v for k, v in res["constants"].items() if k != "approx"})
    print("approx:", res["constants"]["approx"])
    print("jobs", res["n_jobs"], "open boxes", res["n_open_boxes"], "summary-only jobs", res["n_summary_only_jobs"])
    print("closed combined:", res["totals_closed"])
    for k, v in res["variants"].items():
        print(f"  variant {k}: {v}")
    print("endpoints equal to r3 or r2:", touching)
    print("reduced:", reduced_n, "of which single-straddle-with-others>=r2:", reduced_shape_ok)
    agg = Counter()
    for j, t, c, n in res["removed_detail"]:
        agg[(t, tuple(c))] += n
    print("removed by (tag, cells wholly below r3):", dict(agg))
    print("removed by job:", Counter({j: 0 for j in []}) or {j: sum(n for jj, t, c, n in res["removed_detail"] if jj == j)
                                                             for j in sorted({x[0] for x in res["removed_detail"]})})
    for ok, orow in res["orbits"].items():
        c = Counter()
        for r in orow["jobs"].values():
            c.update({"removed": r["removed"], "reduced": r["reduced"], "unchanged": r["unchanged"]})
        print(f"orbit {ok}: classes {orow['n_open_classes']} multisets {orow['n_open_multisets']} "
              f"residual jobs {orow['residual_jobs']} boxes {dict(c)}")
    print("producer comparison:", {k: v for k, v in cmp.items()})
    print("fails:", FAILS[:20])
    print("AUD BOXES PASS" if not FAILS else "AUD BOXES FAIL")


if __name__ == "__main__":
    main()
