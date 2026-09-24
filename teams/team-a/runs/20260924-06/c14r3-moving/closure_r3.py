"""closure_r3.py -- c14r3-moving (Team A run 20260924-06): C14 closure for the moving residual si 4 and si 138
after round 3, with the c14r2-merge closure rule.

Own code; it re-implements no kernel arithmetic.  It imports the merge's r2_closure.py UNCHANGED (read-only; no
bytecode is written) and uses:
  * r2_closure.merged_jobs / verdicts_A / verdicts_B : the round-2 merged job set and both kernels' verdicts;
  * r2_closure.closure : the closure rule (std and refined, modes D = decoupled, C = with coupled).
Round-3 jobs (this worker) are added from r3_sources.json: for every view directory, its *_summary.json records,
kernel B's verify.json (byte-identical c14x_verify.py run on that view), and kernel A's verdicts (non-author kc_replay
for triples and coupled levels; xa_replay via kA_run.py for decoupled pairs).  A round-3 record REPLACES the round-2
record of the same job; we assert that every replaced round-2 record was incomplete (so no round-2 verdict is lost).
A job counts for kernel K iff K's own verdict is 'verified complete'; the AND column requires both.
Every round-3 certificate file must have the sha256 recorded in R3_CERT_MANIFEST.json, and kc's cert_sha256 (hash of
the bytes kc actually read) must equal it.

Usage: /opt/homebrew/bin/python3 closure_r3.py [--sources r3_sources.json] [--out closure_r3.json]
"""
import hashlib
import itertools
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
MERGE = os.path.normpath(os.path.join(HERE, "..", "..", "20260923-03", "c14r2-merge"))
sys.path.insert(0, MERGE)
import r2_closure as RC      # noqa: E402  (unchanged; sha256 pinned below)

PIN = {"r2_closure.py": "see CODE_SHA256_r3.txt"}
SIS = (4, 138)


def jl(p):
    out = {}
    if p and os.path.exists(p):
        for line in open(p):
            r = json.loads(line)
            out[r["job"]] = r
    return out


def load_r3(src_path):
    srcs = json.load(open(src_path))
    man = json.load(open(os.path.join(HERE, "R3_CERT_MANIFEST.json")))
    jobs, A, B, info = {}, {}, {}, []
    for s in srcs:
        view = os.path.join(HERE, s["view"])
        kB = json.load(open(os.path.join(HERE, s["kB"])))
        assert not kB["fail"], ("kernel B failures in", s["view"], kB["fail"][:3])
        kc = jl(os.path.join(HERE, s["kc"])) if s.get("kc") else {}
        xa = jl(os.path.join(HERE, s["xa"])) if s.get("xa") else {}
        for lv in RC.LEVELS:
            if lv.endswith("singles"):
                continue
            p = os.path.join(view, lv + "_summary.json")
            if not os.path.exists(p):
                continue
            for rec in json.load(open(p)):
                j = rec["job"]
                assert rec["si"] in SIS, j
                fp = os.path.join(view, j + ".jsonl.gz")
                h = hashlib.sha256(open(fp, "rb").read()).hexdigest()
                assert man.get(j + ".jsonl.gz") == h, ("certificate bytes differ from R3_CERT_MANIFEST", j)
                base = lv[1:]
                rb = kB["jobs"].get(j)
                b_ok = bool(rb) and bool(rb["checked"]) and bool(rb["complete"])
                if base in ("pairs",):
                    ra = xa.get(j)
                    a_ok = bool(ra) and bool(ra.get("checked")) and bool(ra.get("complete")) and "FAIL" not in ra
                else:
                    ra = kc.get(j)
                    a_ok = bool(ra) and ra.get("verdict") == "PASS" and ra.get("cert_sha256") == h
                assert j not in jobs, ("job in two views", j)
                jobs[j] = (lv, rec, True)
                A[j], B[j] = a_ok, b_ok
                info.append({"job": j, "view": s["view"], "A": a_ok, "B": b_ok,
                             "leaves_B": rb["leaves"] if rb else None,
                             "leaves_A": (ra or {}).get("leaves"), "sha256": h,
                             "derived_from": (rec.get("derived") or {}).get("from")})
    return jobs, A, B, info


def open_sign_classes(jobs, ok, si, cells_ms, mode):
    comp = set()
    for j, (lv, rec, ch) in jobs.items():
        if not lv.startswith("m") or rec["si"] != si or not ok.get(j):
            continue
        if lv[1:] in ("cpairs", "ctriples") and mode != "C":
            continue
        comp.add(tuple(sorted(zip((RC.norm(r) for r in rec["regions"]), rec["signs"]))))
    out = {}
    for ms in cells_ms:
        unc = set()
        for sg in itertools.product((1, -1), repeat=3):
            el = list(zip(ms, sg))
            if not any(tuple(sorted(el[i] for i in I)) in comp for k in (1, 2, 3) for I in itertools.combinations(range(3), k)):
                unc.add(tuple(sorted(("p" if g > 0 else "m") + "".join(map(str, c)) for c, g in el)))
        out["-".join("".join(map(str, c)) for c in ms)] = sorted(" ".join(u) for u in unc)
    return out


def main():
    a = sys.argv[1:]
    src = os.path.join(HERE, a[a.index("--sources") + 1]) if "--sources" in a else os.path.join(HERE, "r3_sources.json")
    outp = os.path.join(HERE, a[a.index("--out") + 1]) if "--out" in a else os.path.join(HERE, "closure_r3.json")
    jobs2 = RC.merged_jobs()
    A2, missA, failA = RC.verdicts_A(jobs2)
    B2, missB, failB = RC.verdicts_B(jobs2)
    jobs3, A3, B3, info = load_r3(src)
    replaced = []
    for j in jobs3:
        if j in jobs2:
            lv2, rec2, _ = jobs2[j]
            assert rec2.get("open"), ("round-3 job replaces a COMPLETE round-2 record", j)
            assert not A2.get(j) and not B2.get(j), ("round-2 verdict would be lost", j)
            replaced.append(j)
    jobs = dict(jobs2)
    jobs.update(jobs3)
    A = dict(A2)
    A.update(A3)
    B = dict(B2)
    B.update(B3)
    AND = {j: bool(A.get(j)) and bool(B.get(j)) for j in jobs}
    mkA = RC.XA.moving_patterns()
    mkB = RC.KB.moving_patterns()
    cellsA = {si: RC.cells_mov_A(RC.XA.pattern_struct(mkA[si])) for si in SIS}
    cellsB = {si: RC.cells_mov_B(RC.KB.pattern_structure(mkB[si])) for si in SIS}
    assert cellsA == cellsB, "cell lists differ between kernels"
    res = {"round2_jobs": len(jobs2), "round3_jobs": len(jobs3), "replaced_round2_incomplete": replaced,
           "round2_A_missing": len(missA), "round2_A_fail": len(failA), "round2_B_missing": len(missB),
           "round2_B_fail": len(failB), "r3_jobs": info, "closure": {}, "open_sign_classes": {}}
    disagree = [j for j in jobs3 if A3[j] != B3[j]]
    res["r3_kernel_disagreements"] = disagree
    for kern, ok in (("A", A), ("B", B), ("AND", AND)):
        for mode in ("D", "C"):
            rm = RC.closure(jobs, ok, True, cellsA, mode)
            for rule in ("std", "refined"):
                res["closure"][f"{kern}{mode}_{rule}"] = {
                    str(si): ["-".join("".join(map(str, c)) for c in ms) for ms in rm[si][rule]] for si in SIS}
            if kern == "AND":
                for si in SIS:
                    res["open_sign_classes"][f"{mode}_{si}"] = open_sign_classes(jobs, ok, si, rm[si]["refined"], mode)
    json.dump(res, open(outp, "w"), indent=1)
    print("round-2 jobs", len(jobs2), "| round-3 jobs", len(jobs3), "| replaced round-2 incomplete records", len(replaced))
    print("round-3 per-job kernel disagreements:", len(disagree), disagree[:5])
    for k, v in res["closure"].items():
        print(f"{k:14s}", {si: len(v[si]) for si in v})
    for k, v in res["open_sign_classes"].items():
        print("AND", k, "open multisets", len(v), "open sign classes", sum(len(x) for x in v.values()))
    for k in ("C_4", "C_138"):
        for ms, u in res["open_sign_classes"][k].items():
            print("  L2 open", k, ms, len(u), u if len(u) <= 3 else "")


if __name__ == "__main__":
    main()
