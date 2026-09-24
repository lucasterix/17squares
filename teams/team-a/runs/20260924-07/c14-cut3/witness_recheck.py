"""witness_recheck.py -- worker c14-cut3: end-to-end re-check of the no-gain witnesses, written separately from
cut3_compare.py (it imports nothing from it and re-reads every input).

For every open sign class recorded in cut3_result.json and every evidence level of the closure test
(V: singles only, C: + residual jobs with certificate files, U: + all residual jobs), take the recorded witness
m = (m1, m2, m3) (exact rationals) and check, with Fraction arithmetic:
  (a) m lies in the TRUE cut domain: r3 < m_k <= M for all k and at least two m_k > r2;
  (b) each m_k lies strictly inside an open leaf of the single job (orbit, cell_k, sign_k) of the merged
      summaries (so no certified single leaf contains it: leaves of a single job partition [1/128, M]);
  (c) for level U: for EVERY merged job of the orbit (complete or not, every job level admitted at the
      class's evidence level: L2 all levels, L1 decoupled only) whose (cell, sign) key is a sub-multiset of the
      class and for EVERY slot assignment matching the key, the restricted point lies strictly inside one of
      that job's OPEN boxes (so no leaf of that job, certified or not, can contain it).  A complete job has no
      open boxes, so (c) also re-proves that no complete job covers the class.
Summaries are pinned by sha256 against the committed manifest (cff8876f).
Usage (worktree root): /opt/homebrew/bin/python3 teams/team-a/runs/20260924-07/c14-cut3/witness_recheck.py
"""
import hashlib
import itertools
import json
import os
import subprocess
import sys
from collections import Counter
from fractions import Fraction as Q

if not __debug__:
    raise SystemExit("refusing to run under python -O")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
MERGE = "teams/team-a/runs/20260923-03/c14r2-merge"
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
LO3 = Q(110276394, 4294967296)
LO2 = Q(54310919, 1073741824)
TOP = Q(20711, 50000)
COUPLED = {"cpairs", "ctriples", "mcpairs", "mctriples"}


def main():
    man = json.loads(subprocess.run([GIT, "-C", ROOT, "show", f"cff8876f:{MERGE}/MERGED_R2_CERT_MANIFEST.json"],
                                    check=True, capture_output=True).stdout)["certs"]["files"]
    jobs = {}
    for fn in sorted(man):
        if fn.endswith("_summary.json"):
            raw = open(os.path.join(ROOT, MERGE, "certs", fn), "rb").read()
            assert hashlib.sha256(raw).hexdigest() == man[fn]["sha256"], fn
            for r in json.loads(raw):
                jobs[r["job"]] = r

    def cellcode(reg):
        if len(reg) == 2:
            reg = [reg[0], "*", reg[1], "*"]
        return "".join(str(x) for x in reg)

    def tokens(r):
        return [("p" if s > 0 else "m") + cellcode(c) for c, s in zip(r["regions"], r["signs"])]

    def boxes(r):
        out = []
        for e in r.get("open") or []:
            out.append([(Q(x[0]), Q(x[1])) for x in e if isinstance(x, list)])
        return out

    by_orbit = {}
    for j, r in jobs.items():
        lev = j.split("_", 1)[0]
        fam = "moving" if lev.startswith("m") else "constant"
        by_orbit.setdefault((fam, r["si"]), []).append((j, lev, tokens(r), boxes(r)))

    res = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "cut3_result.json")))
    checked = Counter()
    bad = []
    for okey, o in res["orbits"].items():
        lvl, fam, si = okey.split(":")
        si = int(si)
        pool = by_orbit[(fam, si)]
        singles = {tuple(t): b for j, lev, t, b in pool if lev in ("singles", "msingles")}
        for cls, c in o["classes"].items():
            toks = cls.split()
            for level in ("V_singles_only", "C_with_certfile_jobs", "U_all_residual_jobs"):
                e = c[level]
                if e["closes_with_cut"]:
                    bad.append((okey, cls, level, "recorded as closing"))
                    continue
                m = [Q(x) for x in e["witness_m"]]
                # (a) true cut domain
                if not (all(LO3 < x <= TOP for x in m) and sum(1 for x in m if x > LO2) >= 2):
                    bad.append((okey, cls, level, "outside cut domain"))
                # (b) strictly inside an open single leaf
                for k in range(3):
                    sb = singles.get((toks[k],))
                    if sb is None or not any(b[0][0] < m[k] < b[0][1] for b in sb):
                        bad.append((okey, cls, level, f"slot {k} not inside an open single leaf"))
                # (c) level U: every job keyed by a sub-multiset, every assignment
                if level == "U_all_residual_jobs":
                    for j, lev, jt, jb in pool:
                        if lev in ("singles", "msingles"):
                            continue
                        if lvl == "L1" and lev in COUPLED:
                            continue
                        if Counter(jt) - Counter(toks):
                            continue
                        for perm in itertools.permutations(range(3), len(jt)):
                            if any(toks[perm[q]] != jt[q] for q in range(len(jt))):
                                continue
                            pt = [m[perm[q]] for q in range(len(jt))]
                            if not any(all(a < x < b for x, (a, b) in zip(pt, bx)) for bx in jb):
                                bad.append((okey, cls, level, f"covered or on a face in job {j}"))
                            checked["job-assignment checks"] += 1
                checked["witnesses"] += 1
    print("checked:", dict(checked))
    print("failures:", len(bad))
    for b in bad[:20]:
        print("  ", b)
    print("WITNESS RECHECK PASS" if not bad and checked["witnesses"] > 0 else "WITNESS RECHECK FAIL")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
