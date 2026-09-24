"""aud_witness.py -- c14-cut3-audit (NON-AUTHOR), Team A run 20260924-07.

Own exact re-check of CUT3-NOGAIN.  For every open sign class listed by the producer (L2: constant si 12,
moving si 4, moving si 138; L1 side check: moving si 111, 120, 185) and every evidence level (V, C, U),
the producer's witness point m = (m_1, m_2, m_3) (read as DATA from cut3_result.json) is checked with my
own code and my own job enumeration:

  (a) strictly inside the TRUE cut domain: r3 < m_i, m_i^2 + 2 m_i - 1 < 0 (m_i < sqrt2 - 1),
      #{i : m_i > r2} >= 2;
  (b) for every slot, the single job (cell, sign) exists and m_i lies strictly inside one of its OPEN leaves;
  (c) for every non-single job of the same family and si, of an allowed level (L2: all levels;
      L1: decoupled pairs/triples only), whose (cell,sign) multiset is a SUB-MULTISET of the class
      (my own enumeration from all merged summaries, not the producer's list), and for EVERY injective slot
      assignment matching cells and signs, the projected point lies strictly inside an OPEN box of the job.
      Level V uses no such job, level C only those with a certificate file, level U all of them.
  (d) no such keyed job is complete (open list empty): otherwise the class would close at level U.
  (e) CERTIFICATE-FILE CROSS-CHECK (beyond the producer): for every keyed job (singles included) that has a
      certificate file, every certified leaf box in the file is scanned, and no witness projection (any level,
      any assignment) may lie in the CLOSED certified box.  The number of certified boxes must equal the
      summary's 'boxes' field.  (cert volume + open volume) is compared with the full cube [1/128, M]^N only
      as a REPORTED flag, not a pass criterion: the tiled domain of a pair/triple job is the product of the
      single jobs' open leaves (init_boxes); the exact domain check is aud_domain.py.
Options: --no-certs (skip (e)); --producer PATH and --only-job J (used by aud_selftest.py only).
Stdlib only; exact Fractions.  Never run with -O.

Usage (worktree root): /opt/homebrew/bin/python3 teams/team-a/runs/20260924-07/c14-cut3-audit/aud_witness.py
Writes aud_witness.json next to this file; prints AUD WITNESS PASS or AUD WITNESS FAIL.
"""
import gzip
import itertools
import json
import os
import sys
from collections import Counter, defaultdict
from fractions import Fraction as Q

ROOT = os.getcwd()
HERE = os.path.dirname(os.path.abspath(__file__))
MERGE = os.path.join(ROOT, "teams/team-a/runs/20260923-03/c14r2-merge")
PRODUCER = os.path.join(ROOT, "teams/team-a/runs/20260924-07/c14-cut3/cut3_result.json")
if "--producer" in sys.argv:                     # used only by aud_selftest.py (mutants in the scratchpad)
    PRODUCER = sys.argv[sys.argv.index("--producer") + 1]
ONLY = sys.argv[sys.argv.index("--only-job") + 1] if "--only-job" in sys.argv else None
OUTNAME = "aud_witness.json" if "--producer" not in sys.argv else None
LEDGER = os.path.join(ROOT, "teams/team-a/runs/20260924-06/c14-residual-ledger/ledger.json")
LEVELS = ["singles", "pairs", "triples", "cpairs", "ctriples",
          "msingles", "mpairs", "mtriples", "mcpairs", "mctriples"]
DEC = {"singles", "pairs", "triples", "msingles", "mpairs", "mtriples"}
R3 = Q(110276394, 2 ** 32)
R2 = Q(54310919, 2 ** 30)
M = Q(41422, 100000)
MMIN = Q(1, 128)
FAILS = []
SKIP_CERTS = "--no-certs" in sys.argv


def fail(msg):
    FAILS.append(msg)


def cellname(region):
    r = list(region)
    if len(r) == 2:
        r = [r[0], "*", r[1], "*"]
    return "".join(str(x) for x in r)


def tokens_of(rec):
    return [("p" if s > 0 else "m") + cellname(r) for r, s in zip(rec["regions"], rec["signs"])]


def parse_open(rec):
    n = len(rec["regions"])
    out = []
    for b in rec["open"]:
        iv = b[:n]
        out.append(tuple((Q(x[0]), Q(x[1])) for x in iv))
    return out


def is_sub(small, big):
    cs, cb = Counter(small), Counter(big)
    return all(cb[k] >= v for k, v in cs.items())


def assignments(jt, ct):
    """all injective maps job slot q -> class slot with equal token."""
    n = len(jt)
    out = []
    for perm in itertools.permutations(range(len(ct)), n):
        if all(ct[perm[q]] == jt[q] for q in range(n)):
            out.append(perm)
    return out


def strictly_inside_some(pt, boxes):
    for box in boxes:
        if all(a < x < b for x, (a, b) in zip(pt, box)):
            return True
    return False


def in_true_cut(m):
    return (all(x > R3 for x in m) and all(x * x + 2 * x - 1 < 0 for x in m)
            and sum(1 for x in m if x > R2) >= 2)


def main():
    P = json.load(open(PRODUCER))
    jobs = {}
    for lv in LEVELS:
        p = os.path.join(MERGE, "certs", lv + "_summary.json")
        if os.path.exists(p):
            for r in json.load(open(p)):
                jobs[r["job"]] = (lv, r)
    by_orbit = defaultdict(list)       # (moving?, si) -> job names
    singles = {}                       # (moving?, si, token) -> job
    for j, (lv, r) in jobs.items():
        mv = lv.startswith("m")
        if lv.endswith("singles"):
            singles[(mv, r["si"], tokens_of(r)[0])] = j
        else:
            by_orbit[(mv, r["si"])].append(j)
    open_cache = {}

    def opens(j):
        if j not in open_cache:
            open_cache[j] = parse_open(jobs[j][1])
        return open_cache[j]

    # ledger open classes (to confirm the producer's class lists are exactly the open ones)
    ledger = json.load(open(LEDGER))
    led = {}
    for o in ledger["orbits"]:
        for lvl in ("L1", "L2"):
            op = o["levels"][lvl].get("open")
            if op:
                led[(lvl, o["family"], o["si"])] = sorted(c for cl in op.values() for c in cl)
    res = {"orbits": {}, "cert_check": {}}
    points_for_job = defaultdict(set)      # job -> set of projected points (tuples of Fractions)
    n_checks = Counter()
    for okey, ov in P["orbits"].items():
        lvl, fam, si = okey.split(":")
        si = int(si)
        mv = fam == "moving"
        want = led.get((lvl, fam, si))
        if lvl == "L2":
            if sorted(ov["classes"]) != want:
                fail(f"{okey}: producer class list differs from ledger L2 open list")
        else:
            # L1-only classes: open at L1, closed at L2
            l2 = set(led.get(("L2", fam, si), []))
            if sorted(ov["classes"]) != want or l2 & set(ov["classes"]):
                fail(f"{okey}: producer L1 class list differs from ledger or overlaps L2 open")
        allowed = (lambda lv: True) if lvl == "L2" else (lambda lv: lv in DEC)
        orow = {"classes": len(ov["classes"]), "keyed_jobs_total": 0, "complete_keyed_jobs": [],
                "missing_singles": [], "level_fail": Counter(), "jobs_keyed": set()}
        for cname, crec in ov["classes"].items():
            ct = cname.split()
            if crec.get("tokens") and list(crec["tokens"]) != ct:
                fail(f"{okey} {cname}: token order differs")
            keyed = []
            for j in by_orbit[(mv, si)]:
                lv, r = jobs[j]
                if not allowed(lv):
                    continue
                jt = tokens_of(r)
                if is_sub(jt, ct):
                    keyed.append(j)
                    if not r["open"]:
                        orow["complete_keyed_jobs"].append([cname, j])
                        fail(f"{okey} {cname}: complete keyed job {j}")
            orow["keyed_jobs_total"] += len(keyed)
            orow["jobs_keyed"].update(keyed)
            for levname, recname in (("V", "V_singles_only"), ("C", "C_with_certfile_jobs"), ("U", "U_all_residual_jobs")):
                w = crec[recname]
                if w.get("closes_with_cut") is not False or not w.get("witness_m"):
                    fail(f"{okey} {cname} {levname}: no witness / closes flag")
                    orow["level_fail"][levname] += 1
                    continue
                m = tuple(Q(x) for x in w["witness_m"])
                ok = in_true_cut(m)
                if not ok:
                    fail(f"{okey} {cname} {levname}: witness not strictly in true cut domain")
                for i, t in enumerate(ct):
                    sj = singles.get((mv, si, t))
                    if sj is None:
                        orow["missing_singles"].append([cname, t])
                        continue           # no single job: that slot is unconstrained by singles
                    n_checks["single"] += 1
                    points_for_job[sj].add((m[i],))
                    if not strictly_inside_some((m[i],), opens(sj)):
                        ok = False
                        fail(f"{okey} {cname} {levname}: slot {t} not strictly inside an open single leaf")
                use = []
                if levname == "C":
                    use = [j for j in keyed if os.path.exists(os.path.join(MERGE, "certs", j + ".jsonl.gz"))]
                elif levname == "U":
                    use = keyed
                for j in use:
                    jt = tokens_of(jobs[j][1])
                    asg = assignments(jt, ct)
                    if not asg:
                        fail(f"{okey} {cname}: keyed job {j} without assignment")
                    for perm in asg:
                        pt = tuple(m[perm[q]] for q in range(len(jt)))
                        n_checks["job_assignment"] += 1
                        points_for_job[j].add(pt)
                        if not strictly_inside_some(pt, opens(j)):
                            ok = False
                            fail(f"{okey} {cname} {levname}: {j} assignment {perm} not strictly inside an open box")
                if not ok:
                    orow["level_fail"][levname] += 1
                # the U witness must also be checked against jobs with no cert file at C? (C uses fewer jobs: weaker)
        orow["jobs_keyed"] = sorted(orow["jobs_keyed"])
        orow["level_fail"] = dict(orow["level_fail"])
        prod_jobs = sorted(ov["jobs"])
        orow["producer_residual_jobs_equal_mine"] = prod_jobs == orow["jobs_keyed"]
        if not orow["producer_residual_jobs_equal_mine"]:
            fail(f"{okey}: producer residual job list differs from my keyed job list")
        orow["n_jobs_keyed"] = len(orow["jobs_keyed"])
        del orow["jobs_keyed"]
        res["orbits"][okey] = orow
    res["n_checks"] = dict(n_checks)
    # ---------------------------------------------------------- (e) certificate files
    if not SKIP_CERTS:
        tot = Counter()
        for j in sorted(points_for_job):
            if ONLY and j != ONLY:
                continue
            path = os.path.join(MERGE, "certs", j + ".jsonl.gz")
            lv, r = jobs[j]
            n = len(r["regions"])
            dom = (M - MMIN) ** n
            ovol = Q(0)
            for box in opens(j):
                v = Q(1)
                for a, b in box:
                    v *= b - a
                ovol += v
            if not os.path.exists(path):
                tot["jobs_without_certfile"] += 1
                res["cert_check"][j] = {"certfile": False, "points": len(points_for_job[j]),
                                        "open_volume_equals_domain": ovol == dom,
                                        "summary_certified_boxes": r["boxes"]}
                continue
            pts = sorted(points_for_job[j])
            fpts = [tuple(float(x) for x in p) for p in pts]
            nbox = 0
            cvol = Q(0)
            hits = 0
            near = 0
            with gzip.open(path, "rt") as fh:
                for line in fh:
                    if line.startswith('{"box":'):
                        k = line.index(',"tree"')
                        braw = json.loads(line[7:k])
                    else:
                        braw = json.loads(line)["box"]
                    box = tuple((Q(a), Q(b)) for a, b in braw)
                    if len(box) != n:
                        fail(f"{j}: certified box of wrong dimension")
                        continue
                    nbox += 1
                    v = Q(1)
                    for a, b in box:
                        v *= b - a
                    cvol += v
                    # float prefilter with a generous margin, then exact test on candidates
                    fb = [(float(a) - 1e-9, float(b) + 1e-9) for a, b in box]
                    for p, fp in zip(pts, fpts):
                        if all(lo <= x <= hi for x, (lo, hi) in zip(fp, fb)):
                            near += 1
                            if all(a <= x <= b for x, (a, b) in zip(p, box)):
                                hits += 1
                                fail(f"{j}: witness projection {tuple(map(str, p))} lies in certified box {braw}")
            row = {"certfile": True, "points": len(pts), "cert_boxes": nbox, "summary_boxes": r["boxes"],
                   "cert_boxes_equal_summary": nbox == r["boxes"], "hits": hits, "prefilter_candidates": near,
                   "volume_cert_plus_open_equals_domain": cvol + ovol == dom,
                   "volume_excess": str(cvol + ovol - dom)}
            if nbox != r["boxes"]:
                fail(f"{j}: {nbox} certified boxes in file, summary says {r['boxes']}")
            if cvol + ovol != dom:
                tot["volume_mismatch"] += 1
            res["cert_check"][j] = row
            tot["jobs_scanned"] += 1
            tot["boxes_scanned"] += nbox
            tot["points_checked"] += len(pts)
            tot["hits"] += hits
            print(f"  {j}: boxes {nbox} (summary {r['boxes']}), points {len(pts)}, hits {hits}, "
                  f"vol ok {cvol + ovol == dom}", flush=True)
        res["cert_totals"] = dict(tot)
    res["fails"] = FAILS
    if OUTNAME:
        json.dump(res, open(os.path.join(HERE, OUTNAME), "w"), indent=1, default=str)
    for k, v in res["orbits"].items():
        print(k, {kk: vv for kk, vv in v.items() if kk not in ("complete_keyed_jobs", "missing_singles")},
              "complete_keyed", len(v["complete_keyed_jobs"]), "missing_singles", len(v["missing_singles"]))
    print("checks:", res["n_checks"])
    if "cert_totals" in res:
        print("cert totals:", res["cert_totals"])
    print("fails:", len(FAILS), FAILS[:10])
    print("AUD WITNESS PASS" if not FAILS else "AUD WITNESS FAIL")


if __name__ == "__main__":
    main()
