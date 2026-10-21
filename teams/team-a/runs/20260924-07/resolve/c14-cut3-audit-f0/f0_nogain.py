"""f0_nogain.py -- c14-cut3-audit-f0 (resolver, own code; imports no producer/auditor/kernel module).

Checks the REPAIRED statement of CUT3-NOGAIN against the PINNED round-2 merge:
  P1  manifest at cff8876f (git show) has sha256 18af8575...; on-disk manifest identical;
      the 8 on-disk summaries and every certificate file used below equal their manifest sha256;
      open_signs.json on disk equals git show cff8876f.
  P2  class lists (open_signs 'C' for c12/m4/m138; 'D' for m111/m120/m185) equal the class keys of
      cut3_result.json (the producer's witnesses are read as DATA only).
  P3  every witness (339 classes x levels V,C,U) is exact-rational and
        (a) strictly inside S = {r3 < m_i, m_i^2+2m_i-1 < 0, #(m_i > r2) >= 2};
        (b) strictly inside an open leaf of the single job of every slot;
        (c) for the level's job set (V: none; C: keyed non-single jobs with a certificate file;
            U: all keyed non-single jobs), under EVERY injective token-matching slot assignment,
            strictly inside an open box of the job.
      Keyed job: same family (const: singles/pairs/cpairs; moving: m*), same si, signed multiset of
      (region,sign) tokens a sub-multiset of the class; at L1 only decoupled levels.
  P4  certificate files (all keyed jobs incl. singles, on disk and in the manifest): the number of
      lines equals the summary 'boxes', and NO witness projection (every level, every assignment)
      lies in any CLOSED certified box.  Float prefilter: a box is skipped only if some coordinate
      misses by more than 1e-9 in floats (conversion error of these rationals < 1e-15), otherwise
      the test is exact (Fraction).
Usage: /opt/homebrew/bin/python3 f0_nogain.py [--mutate r3|VasU]   (mutants must FAIL; they write no JSON)
"""
import gzip
import hashlib
import itertools
import json
import os
import re
import subprocess
import sys
from fractions import Fraction as F

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 6))
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
MREL = "teams/team-a/runs/20260923-03/c14r2-merge"
MER = os.path.join(ROOT, MREL)
RES = os.path.join(ROOT, "teams/team-a/runs/20260924-07/c14-cut3/cut3_result.json")
PIN = "cff8876f"
MAN_SHA = "18af8575b1748d9d758da402f3efa883e1d789940b9a811fd5c070010a22a77d"
R3 = F(110276394, 2 ** 32)
R2 = F(54310919, 2 ** 30)
LEVELS = ["singles", "pairs", "cpairs", "msingles", "mpairs", "mcpairs", "mtriples", "mctriples"]
COUPLED = {"cpairs", "mcpairs", "mctriples"}
ORBITS = {"L2:constant:12": ("C", "c12"), "L2:moving:4": ("C", "m4"), "L2:moving:138": ("C", "m138"),
          "L1:moving:111": ("D", "m111"), "L1:moving:120": ("D", "m120"), "L1:moving:185": ("D", "m185")}
LVKEY = {"V": "V_singles_only", "C": "C_with_certfile_jobs", "U": "U_all_residual_jobs"}
fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)
        print("FAIL", msg)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def fsha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def gshow(path):
    return subprocess.run([GIT, "-C", ROOT, "show", f"{PIN}:{path}"], capture_output=True, check=True).stdout


def tok(region, sign):
    return ("p" if sign > 0 else "m") + "".join(map(str, region))


def strictly_in(pt, box):
    return all(F(lo) < x < F(hi) for x, (lo, hi) in zip(pt, box))


def main():
    # ---- P1 pins
    mb = gshow(f"{MREL}/MERGED_R2_CERT_MANIFEST.json")
    check(sha(mb) == MAN_SHA, "manifest at cff8876f hash")
    check(fsha(os.path.join(MER, "MERGED_R2_CERT_MANIFEST.json")) == MAN_SHA, "on-disk manifest hash")
    man = json.loads(mb)["certs"]["files"]
    osb = gshow(f"{MREL}/open_signs.json")
    check(fsha(os.path.join(MER, "open_signs.json")) == sha(osb), "open_signs on disk == cff8876f")
    opens = json.loads(osb)
    jobs = {}
    for lv in LEVELS:
        p = os.path.join(MER, "certs", lv + "_summary.json")
        check(fsha(p) == man[lv + "_summary.json"]["sha256"], f"summary {lv} pinned")
        for r in json.load(open(p)):
            check(r["job"] not in jobs, f"duplicate job {r['job']}")
            r["_lv"] = lv
            r["_fam"] = "m" if lv.startswith("m") else "c"
            r["_toks"] = [tok(g, s) for g, s in zip(r["regions"], r["signs"])]
            jobs[r["job"]] = r
    print("P1 pins: manifest", MAN_SHA[:8], "summaries 8 pinned; jobs", len(jobs))

    res = json.load(open(RES))
    mut = sys.argv[sys.argv.index("--mutate") + 1] if "--mutate" in sys.argv else None
    if mut == "r3":      # mutant 1: one U witness coordinate put ON r3 (must fail S)
        c0 = sorted(res["orbits"]["L2:constant:12"]["classes"])[0]
        res["orbits"]["L2:constant:12"]["classes"][c0]["U_all_residual_jobs"]["witness_m"][0] = str(R3)
    elif mut == "VasU":  # mutant 2: every c12 U witness replaced by its V witness (must fail open-box/cert tests)
        for c, rec in res["orbits"]["L2:constant:12"]["classes"].items():
            rec["U_all_residual_jobs"]["witness_m"] = list(rec["V_singles_only"]["witness_m"])
    stats = {"witness": 0, "single_checks": 0, "job_assign_checks": 0, "certfiles": 0, "certboxes": 0,
             "cert_point_tests": 0, "cert_exact_tests": 0, "cert_hits": 0, "classes": 0, "multisets": 0}
    per_orbit = {}
    cert_targets = {}   # job -> list of projected points
    for okey, (mode, lab) in ORBITS.items():
        fam, si = lab[0], int(lab[1:])
        l1 = okey.startswith("L1")
        ocl = opens[mode][lab]
        cls_ref = sorted(c for lst in ocl.values() for c in lst)
        cls_res = res["orbits"][okey]["classes"]
        check(sorted(cls_res) == cls_ref, f"P2 class list {okey}")
        stats["classes"] += len(cls_ref)
        stats["multisets"] += len(ocl)
        singles = {}
        keyed_pool = []
        for j, r in jobs.items():
            if r["_fam"] != fam or r["si"] != si:
                continue
            if len(r["_toks"]) == 1:
                singles.setdefault(r["_toks"][0], []).append(r)
            else:
                if l1 and r["_lv"] in COUPLED:
                    continue
                keyed_pool.append(r)
        nkeyed = set()
        incomplete = set()
        for c in cls_ref:
            toks = c.split(" ")
            rec = cls_res[c]
            check(rec["tokens"] == toks if "tokens" in rec else True, f"token order {c}")
            keyed = []
            for r in keyed_pool:
                need = list(toks)
                ok = True
                for t in r["_toks"]:
                    if t in need:
                        need.remove(t)
                    else:
                        ok = False
                        break
                if ok:
                    keyed.append(r)
                    nkeyed.add(r["job"])
                    if r["open"]:
                        incomplete.add(r["job"])
                    else:
                        check(False, f"keyed job complete {r['job']} for class {c}")
            for lvl in ("V", "C", "U"):
                w = [F(x) for x in rec[LVKEY[lvl]]["witness_m"]]
                check(rec[LVKEY[lvl]]["closes_with_cut"] is False, f"{c} {lvl} flag")
                stats["witness"] += 1
                # (a) strict S
                check(all(R3 < x and x * x + 2 * x - 1 < 0 for x in w) and sum(x > R2 for x in w) >= 2,
                      f"S {okey} {c} {lvl}")
                # (b) singles
                for i, t in enumerate(toks):
                    sj = singles.get(t, [])
                    check(len(sj) >= 1, f"single missing {t}")
                    for r in sj:
                        stats["single_checks"] += 1
                        check(any(strictly_in([w[i]], ob[:1]) for ob in r["open"]), f"single leaf {c} {lvl} {t}")
                        cert_targets.setdefault(r["job"], {}).setdefault((w[i],), set()).add(lvl)
                # (c) keyed jobs
                for r in keyed:
                    hasfile = os.path.exists(os.path.join(MER, "certs", r["job"] + ".jsonl.gz"))
                    use = (lvl == "U") or (lvl == "C" and hasfile)
                    for perm in itertools.permutations(range(3), len(r["_toks"])):
                        if any(toks[perm[q]] != r["_toks"][q] for q in range(len(perm))):
                            continue
                        pt = tuple(w[perm[q]] for q in range(len(perm)))
                        cert_targets.setdefault(r["job"], {}).setdefault(pt, set()).add(lvl)
                        if not use:
                            continue
                        stats["job_assign_checks"] += 1
                        n = len(perm)
                        check(any(strictly_in(pt, ob[:n]) for ob in r["open"]), f"open box {c} {lvl} {r['job']} {perm}")
        per_orbit[okey] = {"classes": len(cls_ref), "multisets": len(ocl), "keyed_jobs": len(nkeyed),
                           "incomplete_keyed": len(incomplete)}
        print("orbit", okey, per_orbit[okey])
    # ---- P4 certificate-file scan
    boxre = re.compile(r'^\{"box":(\[\[.*?\]\]),"tree"')
    for j in sorted(cert_targets):
        p = os.path.join(MER, "certs", j + ".jsonl.gz")
        if not os.path.exists(p):
            continue
        check(fsha(p) == man[j + ".jsonl.gz"]["sha256"], f"cert pinned {j}")
        stats["certfiles"] += 1
        pts = sorted(cert_targets[j])
        lvls = [cert_targets[j][pt] for pt in pts]
        fl = [[float(x) for x in pt] for pt in pts]
        nb = 0
        with gzip.open(p, "rt") as g:
            for line in g:
                m = boxre.match(line)
                check(m is not None, f"box parse {j}")
                box = json.loads(m.group(1))
                nb += 1
                bf = [(float(F(a)), float(F(b))) for a, b in box]
                for pt, pf, lv in zip(pts, fl, lvls):
                    stats["cert_point_tests"] += 1
                    if any(x < lo - 1e-9 or x > hi + 1e-9 for x, (lo, hi) in zip(pf, bf)):
                        continue
                    stats["cert_exact_tests"] += 1
                    if all(F(a) <= x <= F(b) for x, (a, b) in zip(pt, box)):
                        # a hit matters only for a level whose constraint set contains job j:
                        # singles belong to every level; a keyed job with a file to levels C and U.
                        bad = lv if len(pt) == 1 else (lv & {"C", "U"})
                        stats["cert_hits"] += 1
                        stats.setdefault("hits_by_levelset", {}).setdefault("".join(sorted(lv)), 0)
                        stats["hits_by_levelset"]["".join(sorted(lv))] += 1
                        check(not bad, f"witness in closed certified box {j} levels {sorted(lv)} {box}")
        check(nb == jobs[j]["boxes"], f"cert box count {j} {nb} vs {jobs[j]['boxes']}")
        stats["certboxes"] += nb
    print("stats", json.dumps(stats))
    out = {"per_orbit": per_orbit, "stats": stats, "fails": fails[:50], "n_fails": len(fails),
           "manifest_sha256": MAN_SHA, "pin": PIN}
    if mut is None:
        json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "f0_nogain.json"), "w"), indent=1)
    print("F0 NOGAIN", "PASS" if not fails else f"FAIL ({len(fails)})")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
