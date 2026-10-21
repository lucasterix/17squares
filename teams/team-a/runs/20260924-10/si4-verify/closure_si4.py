"""closure_si4.py -- si4-verify task 3 (Team A run 20260924-10). Own code; re-implements no kernel arithmetic.

Recomputes the C14 closure of the moving pattern si 4 on the cff8876f collection (c14r2-merge) plus the 10
round-3 si-4 triple jobs of the frozen continuation (teams/team-a/runs/20260924-06/c14r3-moving/work4/certs),
with the merge's closure rule, in both modes (D = L1 decoupled, C = L2 with coupled jobs), under kernel A,
kernel B and AND (both).

Round-2 state: imports c14r2-merge/r2_closure.py UNCHANGED (sha256 pinned below; no bytecode written) and uses
its merged_jobs / verdicts_A / verdicts_B / closure / cells_mov_A / cells_mov_B.  Before use it checks:
  * the round-2 verdict files against c14r2-merge/HASHES.txt, and the committed ones against cff8876f blobs;
  * every load-bearing si-4 certificate file of c14r2-merge/certs against MERGED_R2_CERT_MANIFEST.json;
  * that the round-2 closure it recomputes for si 4 equals the committed r2_closure.json (all 8 variants).
Round-3 verdicts:
  * kernel A = non-author kc_replay.py (kernel A's own check_tree for decoupled triples) on views/kc_all:
    kernels/kc/kc_out/si4/coupled.jsonl; counts iff verdict PASS and cert_sha256 == frozen sha256;
  * kernel B = byte-identical c14x_verify.py on views/kB_<job>: kB_out/kB_<job>.json; counts iff the job is
    'checked' and 'complete' and the report has no failures.
A round-3 record REPLACES the round-2 record of the same job only if that round-2 record was incomplete and
unverified by both kernels (asserted), so no round-2 verdict is lost.
Rule (merge REPORT.txt, Proof steps 1-4): jobs keyed ORDER-FREE by the multiset {(cell, sign)}; 'std' and
'refined' as in r2_closure.closure.  Also reported: the closure WITHOUT the 3 symmetry-derived jobs, and kernel
B's own order-sensitive closure_of (informational).
Usage: /opt/homebrew/bin/python3 closure_si4.py  -> closure_si4.json; prints CLOSURE SI4 DONE (and the lists).
"""
import hashlib
import itertools
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.normpath(os.path.join(HERE, "..", ".."))
ROOT = os.path.normpath(os.path.join(RUNS, "..", "..", ".."))
MERGE = os.path.join(RUNS, "20260923-03", "c14r2-merge")
W4 = os.path.join(RUNS, "20260924-06", "c14r3-moving", "work4")
FROZ = os.path.join(W4, "certs")
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
R2_CLOSURE_SHA = None      # filled from the cff8876f blob below
SI = 4


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def git_blob_sha(commit, rel):
    raw = subprocess.run([GIT, "-C", ROOT, "show", f"{commit}:{rel}"], capture_output=True, check=True).stdout
    return hashlib.sha256(raw).hexdigest()


def need(c, msg):
    if not c:
        raise SystemExit("CLOSURE SI4 ABORT: " + msg)


def ms_str(ms):
    return "-".join("".join(map(str, c)) for c in ms)


def main():
    rel_merge = os.path.relpath(MERGE, ROOT)
    # ---- pins of the round-2 state
    need(sha(os.path.join(MERGE, "r2_closure.py")) == git_blob_sha("cff8876f", rel_merge + "/r2_closure.py"),
         "r2_closure.py differs from cff8876f")
    for ln in open(os.path.join(MERGE, "HASHES.txt")):
        h, p = ln.split()
        need(sha(os.path.join(MERGE, p)) == h, "verdict/state file differs from HASHES.txt: " + p)
    for p in ("kc/kc_out/merged/coupled.jsonl", "kA_out/mpairs.jsonl", "kA_out/msingles.jsonl",
              "r2_closure.json", "MERGED_R2_CERT_MANIFEST.json", "kernelA/xa_lib.py", "kernelB/c14x_verify.py"):
        need(sha(os.path.join(MERGE, p)) == git_blob_sha("cff8876f", rel_merge + "/" + p), "differs from cff8876f: " + p)
    man2 = json.load(open(os.path.join(MERGE, "MERGED_R2_CERT_MANIFEST.json")))["certs"]["files"]
    n_si4_files = 0
    for f, e in man2.items():
        if f.split("_")[1] == "04" and f.startswith("m") and e["load_bearing"]:
            need(sha(os.path.join(MERGE, "certs", f)) == e["sha256"], "load-bearing si-4 file changed: " + f)
            n_si4_files += 1
    sys.path.insert(0, MERGE)
    import r2_closure as RC      # noqa: E402
    jobs2 = RC.merged_jobs()
    A2, missA, failA = RC.verdicts_A(jobs2)
    B2, missB, failB = RC.verdicts_B(jobs2)
    need(not missA and not missB and not failA and not failB, "round-2 verdicts missing or failing")
    mkA, mkB = RC.XA.moving_patterns(), RC.KB.moving_patterns()
    stA, stB = RC.XA.pattern_struct(mkA[SI]), RC.KB.pattern_structure(mkB[SI])
    cells = RC.cells_mov_A(stA)
    need(cells == RC.cells_mov_B(stB), "si-4 cell lists differ between kernels")
    r2 = json.load(open(os.path.join(MERGE, "r2_closure.json")))["results"]
    for kern, ok in (("A", A2), ("B", B2)):
        for mode in ("D", "C"):
            rm = RC.closure(jobs2, ok, True, {SI: cells}, mode)[SI]
            for rule in ("std", "refined"):
                need([ms_str(m) for m in rm[rule]] == r2[f"{kern}{mode}_{rule}"]["moving_open_lists"].get(str(SI), []),
                     "round-2 si-4 closure not reproduced " + kern + mode + rule)
    # ---- round-3 jobs and verdicts
    fz = {}
    for ln in open(os.path.join(W4, "FROZEN_SHA256_SPAWNER.txt")):
        h, p = ln.split()
        fz[os.path.basename(p)] = h
        need(sha(os.path.join(FROZ, os.path.basename(p))) == h, "frozen file changed " + p)
    trip = {r["job"]: r for r in json.load(open(os.path.join(FROZ, "mtriples_summary.json")))}
    new_jobs = sorted(f[:-9] for f in fz if f.endswith(".jsonl.gz"))
    kc = {}
    for line in open(os.path.join(HERE, "kernels", "kc", "kc_out", "si4", "coupled.jsonl")):
        r = json.loads(line)
        kc[r["job"]] = r
    per_job = []
    A3, B3 = {}, {}
    for j in new_jobs:
        rec = trip[j]
        h = fz[j + ".jsonl.gz"]
        ra = kc.get(j)
        a_ok = bool(ra) and ra.get("verdict") == "PASS" and ra.get("cert_sha256") == h
        pb = os.path.join(HERE, "kB_out", "kB_" + j.split("_", 2)[2] + ".json")
        rb = None
        if os.path.exists(pb):
            rep = json.load(open(pb))
            need(not rep["fail"], "kernel B failures in " + pb)
            rb = rep["jobs"].get(j)
        b_ok = bool(rb) and bool(rb["checked"]) and bool(rb["complete"])
        if j in jobs2:
            lv2, rec2, _ = jobs2[j]
            need(bool(rec2.get("open")) and not A2.get(j) and not B2.get(j), "would replace a verified round-2 job " + j)
        A3[j], B3[j] = a_ok, b_ok
        per_job.append({"job": j, "signs": rec["signs"], "derived_from": (rec.get("derived") or {}).get("from"),
                        "replaces_round2_incomplete": j in jobs2, "summary_boxes": rec["boxes"],
                        "summary_farkas_leaves": rec["farkas_leaves"],
                        "A_verdict": ra.get("verdict") if ra else None, "A_records": (ra or {}).get("records"),
                        "A_leaves": (ra or {}).get("leaves"), "A_minmarg": (ra or {}).get("minmarg"),
                        "B_checked": rb["checked"] if rb else None, "B_complete": rb["complete"] if rb else None,
                        "B_boxes": rb["boxes"] if rb else None, "B_leaves": rb["leaves"] if rb else None,
                        "B_min_norm_margin": rb["min_norm_margin"] if rb else None,
                        "A": a_ok, "B": b_ok, "sha256": h})
    res = {"round2_jobs": len(jobs2), "si4_load_bearing_files_checked": n_si4_files, "round3": per_job,
           "kernel_disagreements": [p["job"] for p in per_job if p["A"] != p["B"]],
           "leaf_count_disagreements": [p["job"] for p in per_job if p["A"] and p["B"] and
                                        not (p["A_leaves"] == p["B_leaves"] == p["summary_farkas_leaves"]
                                             and p["A_records"] == p["B_boxes"] == p["summary_boxes"])],
           "closure": {}, "closure_without_derived": {}, "open_sign_classes": {}}

    def build(skip_derived):
        jobs = dict(jobs2)
        A, B = dict(A2), dict(B2)
        for p in per_job:
            if skip_derived and p["derived_from"]:
                continue
            j = p["job"]
            jobs[j] = ("mtriples", trip[j], True)
            A[j], B[j] = A3[j], B3[j]
        AND = {j: bool(A.get(j)) and bool(B.get(j)) for j in jobs}
        return jobs, {"A": A, "B": B, "AND": AND}

    for tag, skip in (("closure", False), ("closure_without_derived", True)):
        jobs, oks = build(skip)
        for kern, ok in oks.items():
            for mode in ("D", "C"):
                rm = RC.closure(jobs, ok, True, {SI: cells}, mode)[SI]
                for rule in ("std", "refined"):
                    res[tag][f"{kern}{mode}_{rule}"] = [ms_str(m) for m in rm[rule]]
                if tag == "closure" and kern == "AND":
                    # uncovered sign classes of the round-2 open multisets (refined rule, order-free keys)
                    comp = set()
                    for j, (lv, rec, ch) in jobs.items():
                        if not lv.startswith("m") or rec["si"] != SI or not ok.get(j):
                            continue
                        if lv[1:] in ("cpairs", "ctriples") and mode != "C":
                            continue
                        comp.add(tuple(sorted(zip((RC.norm(r) for r in rec["regions"]), rec["signs"]))))
                    out = {}
                    cstr = {"".join(map(str, c)): c for c in cells}
                    for m in r2[f"A{mode}_refined"]["moving_open_lists"][str(SI)]:
                        ms = tuple(cstr[part] for part in m.split("-"))
                        unc = []
                        for sg in itertools.product((1, -1), repeat=3):
                            el = list(zip(ms, sg))
                            if not any(tuple(sorted(el[i] for i in I)) in comp
                                       for k in (1, 2, 3) for I in itertools.combinations(range(3), k)):
                                unc.append(" ".join(sorted(("+" if g > 0 else "-") + "".join(map(str, c)) for c, g in el)))
                        out[m] = sorted(set(unc))
                    res["open_sign_classes"][mode] = out
    # kernel B's own (order-sensitive) closure_of on its union report, restricted to si 4 (informational)
    import glob
    base = json.load(open(os.path.join(os.path.dirname(os.path.dirname(MERGE)), "20260923-01", "c14-merge",
                                       "certs", "verify.json")))["jobs"]
    newr = {}
    for pth in sorted(glob.glob(os.path.join(MERGE, "kB_out", "*.json"))):
        newr.update(json.load(open(pth))["jobs"])
    U = {"jobs": {}}
    for j, (lv, rec, ch) in jobs2.items():
        if lv.startswith("m") and rec["si"] == SI:
            r = newr.get(j) if ch else base.get(j, newr.get(j))
            if r is not None:
                U["jobs"][j] = r
    for pth in sorted(glob.glob(os.path.join(HERE, "kB_out", "*.json"))):
        U["jobs"].update(json.load(open(pth))["jobs"])
    mst = [RC.KB.pattern_structure(k) for k in mkB]
    for tag, UU in (("C", U), ("D", {"jobs": {j: r for j, r in U["jobs"].items()
                                               if not j.startswith(("mcpairs", "mctriples"))}})):
        kbm = RC.KB.closure_of(UU, "m", mst, lambda comp: RC.mlabs(comp[2]))
        res["B_own_closure_of_" + tag] = [ms_str([tuple(c) for c in m]) for m in kbm[SI]["open_multisets"]]
    json.dump(res, open(os.path.join(HERE, "closure_si4.json"), "w"), indent=1)
    print("round-2 jobs", len(jobs2), "| si-4 load-bearing files re-hashed", n_si4_files,
          "| round-2 si-4 closure reproduced (8 variants)")
    for p in per_job:
        print(f"  {p['job'][12:]} A={p['A_verdict']} leaves {p['A_leaves']} | B checked={p['B_checked']} "
              f"complete={p['B_complete']} leaves {p['B_leaves']} | summary {p['summary_farkas_leaves']}"
              + (f" | derived from {p['derived_from'][-3:]}" if p["derived_from"] else ""))
    print("kernel disagreements:", res["kernel_disagreements"], "| leaf-count disagreements:", res["leaf_count_disagreements"])
    for tag in ("closure", "closure_without_derived"):
        for k, v in res[tag].items():
            print(f"{tag:24s} {k:12s} open si-4 multisets: {len(v)} {v}")
    for mode, v in res["open_sign_classes"].items():
        print("AND mode", mode, "uncovered sign classes:", {m: len(u) for m, u in v.items()})
    print("kernel B own closure_of (order-sensitive):", {k: v for k, v in res.items() if k.startswith("B_own")})
    print("CLOSURE SI4 DONE")


if __name__ == "__main__":
    main()
