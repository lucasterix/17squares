"""r2_closure.py -- c14r2-merge: per-kernel closure of the merged C14 certificate set (own code).

Verdict sources (a job counts only if its kernel says it is a VERIFIED COMPLETE tiling):
  kernel A (non-author): kA_out/{singles,msingles,pairs,mpairs}.jsonl (xa_replay.py via kA_run.py; base
      jobs seeded from the cbdaffe run, see seed_kA.py) and kc/kc_out/merged/coupled.jsonl
      (kc_replay.py: coupled levels with the c14r2-kernelA-coupled extension, and decoupled TRIPLES
      with kernel A's own check_tree; seeded verdicts are hash-pinned, see seed_kc.py).
  kernel B (producer verifier c14x_verify.py): the cbdaffe report c14-merge/certs/verify.json for jobs
      whose merged summary record is identical to the base record and whose file is the base file
      (hard link), and kB_out/*.json (reports of our own restricted runs) for every other job.
Structures and cells are rebuilt from EACH kernel's own code (kernel A: xa_lib; kernel B: c14x_verify)
and the two cell lists are compared.

Closure rules (proof in REPORT.txt, section "Proof"): write a T square as (cell, sign).  A job with
N = 1, 2, 3 T squares is keyed by the multiset {(cell_q, sign_q)} (order-free: the relaxation rows are
per square or per unordered pair, so any bijection of the actual T squares onto the job's slots that
matches cells and signs gives a point of the job's relaxation).
  std     : multiset M excluded iff some nonempty sub-multiset S of M is closed, i.e. for EVERY sign
            vector s of S either the job (S, s) is complete or (|S| >= 2) the single of one member with
            its sign is complete  (the rule of both kernels' own closure programs).
  refined : M excluded iff for EVERY sign vector s of M some nonempty sub-multiset S has a complete
            job (S, s|S).   std => refined.
Modes: D = decoupled jobs only (singles, pairs, triples); C = D plus coupled (cpairs, ctriples).
Usage: /opt/homebrew/bin/python3 r2_closure.py [--out r2_closure.json]
"""
import glob
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASEM = os.path.join(os.path.dirname(os.path.dirname(HERE)), "20260923-01", "c14-merge")
CERTS = os.path.join(HERE, "certs")
sys.path.insert(0, os.path.join(HERE, "kernelA"))
import xa_lib as XA          # noqa: E402
sys.path.insert(0, os.path.join(HERE, "kernelB"))
import c14x_verify as KB     # noqa: E402

LEVELS = ["singles", "pairs", "triples", "cpairs", "ctriples",
          "msingles", "mpairs", "mtriples", "mcpairs", "mctriples"]


def norm(r):
    r = tuple(r)
    return (r[0], "*", r[1], "*") if len(r) == 2 else r


def jl(p):
    out = {}
    if os.path.exists(p):
        for line in open(p):
            r = json.loads(line)
            out[r["job"]] = r
    return out


def merged_jobs():
    """job -> (level, record, changed?) over the merged summaries."""
    jobs = {}
    for lv in LEVELS:
        p = os.path.join(CERTS, lv + "_summary.json")
        if not os.path.exists(p):
            continue
        bp = os.path.join(BASEM, "certs", lv + "_summary.json")
        base = {r["job"]: r for r in json.load(open(bp))} if os.path.exists(bp) else {}
        for r in json.load(open(p)):
            j = r["job"]
            f1, f2 = os.path.join(BASEM, "certs", j + ".jsonl.gz"), os.path.join(CERTS, j + ".jsonl.gz")
            same_file = (not os.path.exists(f1) and not os.path.exists(f2)) or \
                (os.path.exists(f1) and os.path.exists(f2) and os.path.samefile(f1, f2))
            unchanged = j in base and base[j] == r and same_file
            jobs[j] = (lv, r, not unchanged)
    return jobs


def verdicts_A(jobs):
    ka = {}
    for lv in ("singles", "msingles", "pairs", "mpairs"):
        ka.update({j: ("xa", r) for j, r in jl(os.path.join(HERE, "kA_out", lv + ".jsonl")).items()})
    kc = jl(os.path.join(HERE, "kc", "kc_out", "merged", "coupled.jsonl"))
    out, missing, fails = {}, [], []
    for j, (lv, rec, ch) in jobs.items():
        base = lv.lstrip("m") if lv.startswith("m") else lv
        if base in ("singles", "pairs"):
            src = ka.get(j)
            if src is None:
                if rec.get("open") and base == "pairs":
                    out[j] = False
                    continue
                missing.append(j)
                out[j] = False
                continue
            r = src[1]
            if "FAIL" in r:
                fails.append([j, r["FAIL"]])
            out[j] = bool(r.get("checked")) and bool(r.get("complete")) and "FAIL" not in r
        else:           # triples, cpairs, ctriples
            r = kc.get(j)
            if r is None:
                if rec.get("open"):
                    out[j] = False
                    continue
                missing.append(j)
                out[j] = False
                continue
            if r["verdict"] in ("FAIL", "UNSUPPORTED"):
                fails.append([j, r["verdict"], r.get("why")])
            out[j] = r["verdict"] == "PASS"
    return out, missing, fails


def verdicts_B(jobs):
    base = json.load(open(os.path.join(BASEM, "certs", "verify.json")))
    assert not base["fail"]
    new = {}
    newfail = []
    for p in sorted(glob.glob(os.path.join(HERE, "kB_out", "*.json"))):
        rep = json.load(open(p))
        for j, r in rep["jobs"].items():
            if j in new and new[j] != r:
                raise SystemExit(f"kernel B: two different records for {j}")
            new[j] = r
        newfail += rep["fail"]
    out, missing = {}, []
    for j, (lv, rec, ch) in jobs.items():
        r = new.get(j) if ch else base["jobs"].get(j, new.get(j))
        if r is None:
            if rec.get("open") and not lv.endswith("singles"):
                out[j] = False
                continue
            missing.append(j)
            out[j] = False
            continue
        out[j] = bool(r["checked"]) and bool(r["complete"])
    return out, missing, newfail


def cells_const_A(st):
    return [(ix, lx, iy, ly) for ix, cx in enumerate(st.cx) for lx in ([str(cx[2][0]), str(cx[2][1]), "B"] if len(cx[2]) == 2 else ["*"])
            for iy, cy in enumerate(st.cy) for ly in ([str(cy[2][0]), str(cy[2][1]), "B"] if len(cy[2]) == 2 else ["*"])]


def mlabs(b):
    return [f"e{j}{j}" for j in b] + [f"e{j}{j + 1}" for j in b if j + 1 in b]


def cells_mov_A(st):
    return [(ix, lx, iy, ly) for ix, cx in enumerate(st.cx) for lx in mlabs(cx[2])
            for iy, cy in enumerate(st.cy) for ly in mlabs(cy[2])]


def cells_const_B(st):
    return [(ix, lx, iy, ly) for ix, cx in enumerate(st["cx"]) for lx in ([str(cx[2][0]), str(cx[2][1]), "B"] if len(cx[2]) == 2 else ["*"])
            for iy, cy in enumerate(st["cy"]) for ly in ([str(cy[2][0]), str(cy[2][1]), "B"] if len(cy[2]) == 2 else ["*"])]


def cells_mov_B(st):
    return [(ix, lx, iy, ly) for ix, cx in enumerate(st["cx"]) for lx in mlabs(cx[2])
            for iy, cy in enumerate(st["cy"]) for ly in mlabs(cy[2])]


def closure(jobs, ok, moving, cells_by_si, mode):
    """returns {si: {'std': [open multisets], 'refined': [...]}}"""
    comp = set()
    for j, (lv, rec, ch) in jobs.items():
        if lv.startswith("m") != moving or not ok.get(j):
            continue
        base = lv[1:] if moving else lv
        if base in ("cpairs", "ctriples") and mode != "C":
            continue
        key = (rec["si"], tuple(sorted(zip((norm(r) for r in rec["regions"]), rec["signs"]))))
        comp.add(key)
    res = {}
    for si, cells in cells_by_si.items():
        def done(ms_signed):
            return (si, tuple(sorted(ms_signed))) in comp
        std_open, ref_open = [], []
        memo = {}

        def closed_std(S):
            if S in memo:
                return memo[S]
            v = True
            for sg in itertools.product((1, -1), repeat=len(S)):
                el = list(zip(S, sg))
                if done(el):
                    continue
                if len(S) >= 2 and any(done([e]) for e in el):
                    continue
                v = False
                break
            memo[S] = v
            return v
        for ms in itertools.combinations_with_replacement(cells, 3):
            subs = [tuple(ms[i] for i in I) for k in (1, 2, 3) for I in itertools.combinations(range(3), k)]
            hit_std = any(closed_std(tuple(sorted(S))) for S in subs)
            hit_ref = True
            for sg in itertools.product((1, -1), repeat=3):
                el = list(zip(ms, sg))
                if not any(done([el[i] for i in I]) for k in (1, 2, 3) for I in itertools.combinations(range(3), k)):
                    hit_ref = False
                    break
            assert hit_ref or not hit_std
            if not hit_std:
                std_open.append(ms)
            if not hit_ref:
                ref_open.append(ms)
        res[si] = {"std": std_open, "refined": ref_open}
    return res


def main():
    outp = os.path.join(HERE, "r2_closure.json")
    if "--out" in sys.argv:
        outp = os.path.join(HERE, sys.argv[sys.argv.index("--out") + 1])
    jobs = merged_jobs()
    A, missA, failA = verdicts_A(jobs)
    B, missB, failB = verdicts_B(jobs)
    # structures from each kernel
    orbs = XA.hole_orbits()
    stA = [XA.const_struct(list(r)) for r, _ in orbs]
    repsB = KB.orbit_reps()
    stB = [KB.structure([tuple(c) for c in r]) for r in repsB]
    assert [tuple(r) for r, _ in orbs] == [tuple(tuple(c) for c in r) for r in repsB], "orbit reps differ"
    mkA = XA.moving_patterns()
    mkB = KB.moving_patterns()
    assert len(mkA) == len(mkB) == 190
    mstA = [XA.pattern_struct(k) for k in mkA]
    mstB = [KB.pattern_structure(k) for k in mkB]
    cA = {si: cells_const_A(s) for si, s in enumerate(stA)}
    cB = {si: cells_const_B(s) for si, s in enumerate(stB)}
    mA = {si: cells_mov_A(s) for si, s in enumerate(mstA)}
    mB = {si: cells_mov_B(s) for si, s in enumerate(mstB)}
    cell_diff = [("c", si) for si in cA if cA[si] != cB[si]] + [("m", si) for si in mA if mA[si] != mB[si]]
    keydiff = [si for si in range(190) if tuple(map(tuple, mkA[si][0])) != tuple(map(tuple, mkB[si][0]))
               or tuple(map(tuple, mkA[si][1])) != tuple(map(tuple, mkB[si][1]))]
    out = {"n_jobs": len(jobs), "n_changed_or_new": sum(1 for v in jobs.values() if v[2]),
           "A_missing": missA, "A_fail": failA, "B_missing": missB, "B_fail": failB,
           "cell_list_differences": cell_diff, "pattern_key_differences": keydiff, "results": {}}
    orbit_size = [n for _, n in orbs]
    chains = [len(k[0]) for k in mkA]
    for kern, ok, cc, mm in (("A", A, cA, mA), ("B", B, cB, mB)):
        for mode in ("D", "C"):
            rc = closure(jobs, ok, False, cc, mode)
            rm = closure(jobs, ok, True, mm, mode)
            for rule in ("std", "refined"):
                cex = [si for si in rc if not rc[si][rule]]
                mex = [si for si in rm if not rm[si][rule]]
                out["results"][f"{kern}{mode}_{rule}"] = {
                    "const_excluded": len(cex), "const_hole_pairs": sum(orbit_size[si] for si in cex),
                    "const_open": {si: len(rc[si][rule]) for si in rc if rc[si][rule]},
                    "moving_excluded": len(mex),
                    "moving_one_chain": sum(1 for si in mex if chains[si] == 1),
                    "moving_two_chain": sum(1 for si in mex if chains[si] == 2),
                    "moving_open": {si: len(rm[si][rule]) for si in rm if rm[si][rule]},
                    "const_open_lists": {si: ["-".join("".join(map(str, c)) for c in ms) for ms in rc[si][rule]] for si in rc if rc[si][rule]},
                    "moving_open_lists": {si: ["-".join("".join(map(str, c)) for c in ms) for ms in rm[si][rule]] for si in rm if rm[si][rule]},
                }
    # kernel B's OWN closure program (c14x_verify.closure_of, order-sensitive) on the union report
    base = json.load(open(os.path.join(BASEM, "certs", "verify.json")))["jobs"]
    newr = {}
    for pth in sorted(glob.glob(os.path.join(HERE, "kB_out", "*.json"))):
        newr.update(json.load(open(pth))["jobs"])
    union = {"jobs": {}}
    for j, (lv, rec, ch) in jobs.items():
        r = newr.get(j) if ch else base.get(j, newr.get(j))
        if r is not None:
            union["jobs"][j] = r

    def labs_c(comp):
        return [str(comp[2][0]), str(comp[2][1]), "B"] if len(comp[2]) == 2 else ["*"]

    def labs_m(comp):
        return mlabs(comp[2])
    union_d = {"jobs": {j: r for j, r in union["jobs"].items()
                        if jobs[j][0].lstrip("m") not in ("cpairs", "ctriples")}}
    for tag, U in (("C", union), ("D", union_d)):
        kbc = KB.closure_of(U, "", stB, labs_c)
        kbm = KB.closure_of(U, "m", mstB, labs_m)
        out["B_own_closure_of_" + tag] = {
            "const_excluded": sum(1 for c in kbc if not c["open_multisets"]),
            "const_open": {c["si"]: len(c["open_multisets"]) for c in kbc if c["open_multisets"]},
            "moving_excluded": sum(1 for c in kbm if not c["open_multisets"]),
            "moving_open": {c["si"]: len(c["open_multisets"]) for c in kbm if c["open_multisets"]}}
        print(f"B own closure_of, mode {tag} (order-sensitive):", out["B_own_closure_of_" + tag])
    # job-level comparison between kernels
    dif = [[j, jobs[j][0], A.get(j), B.get(j)] for j in jobs if bool(A.get(j)) != bool(B.get(j))]
    out["job_level_disagreements"] = dif
    json.dump(out, open(outp, "w"), indent=0)
    print("jobs", out["n_jobs"], "new/changed", out["n_changed_or_new"])
    print("A missing", len(missA), "A fail", len(failA), "| B missing", len(missB), "B fail", len(failB))
    print("cell-list differences", cell_diff, "pattern key differences", keydiff)
    for k, v in out["results"].items():
        print(f"{k:12s} const {v['const_excluded']}/21 ({v['const_hole_pairs']}/120 pairs) open {v['const_open']} | "
              f"moving {v['moving_excluded']}/190 (1ch {v['moving_one_chain']}, 2ch {v['moving_two_chain']}) open {v['moving_open']}")
    print("job-level disagreements (complete in one kernel only):", len(dif))
    for d in dif[:30]:
        print("  ", d)


if __name__ == "__main__":
    main()
