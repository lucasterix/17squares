"""compare_kernels.py -- c14-merge: job-by-job and closure-by-closure comparison of
kernel A (non-author, kernelA_out/*.jsonl + kA_closure.json) and kernel B (producer
verifier copy, certs/verify.json + kB_closure.json).  Any difference is a finding.

Usage: /opt/homebrew/bin/python3 compare_kernels.py [CERTDIR KA_OUT KA_CLOSURE KB_CLOSURE RESULT]
Prints COMPARE: AGREE / DISAGREE; writes compare.json.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load_jsonl(p):
    d = {}
    if os.path.exists(p):
        for line in open(p):
            r = json.loads(line)
            d[r["job"]] = r
    return d


def norm_ms(ms):
    return tuple(sorted(tuple(str(x) for x in c) for c in ms))


def main():
    a = sys.argv[1:]
    cdir = a[0] if len(a) > 0 else os.path.join(HERE, "certs")
    kao = a[1] if len(a) > 1 else os.path.join(HERE, "kernelA_out")
    kac = a[2] if len(a) > 2 else os.path.join(HERE, "kA_closure.json")
    kbc = a[3] if len(a) > 3 else os.path.join(HERE, "kB_closure.json")
    outp = a[4] if len(a) > 4 else os.path.join(HERE, "compare.json")
    vb = json.load(open(os.path.join(cdir, "verify.json")))
    KA = {}
    for lvl in ("singles", "pairs", "msingles", "mpairs"):
        KA.update(load_jsonl(os.path.join(kao, lvl + ".jsonl")))
    job_diff, leaf_eq, leaf_ne, b_only = [], 0, [], {}
    for n, jb in vb["jobs"].items():
        lvl = n.split("_")[0]
        if lvl not in ("singles", "pairs", "msingles", "mpairs"):
            b_only[lvl] = b_only.get(lvl, 0) + 1
            continue
        ja = KA.get(n)
        if ja is None:
            job_diff.append([n, "missing in kernel A"])
            continue
        if "FAIL" in ja:
            job_diff.append([n, "kernel A FAIL: " + ja["FAIL"]])
            continue
        if bool(ja.get("complete")) != bool(jb["complete"]):
            job_diff.append([n, f"complete: A={ja.get('complete')} B={jb['complete']}"])
        if bool(ja.get("checked")) != bool(jb["checked"]):
            job_diff.append([n, f"checked: A={ja.get('checked')} B={jb['checked']}"])
        if ja.get("checked") and jb["checked"]:
            if ja.get("leaves") == jb["leaves"]:
                leaf_eq += 1
            else:
                leaf_ne.append([n, ja.get("leaves"), jb["leaves"]])
    a_only = [n for n in KA if n not in vb["jobs"]]
    A = json.load(open(kac))
    B = json.load(open(kbc))
    clos = {}
    for fam, ka, kb_full, kb_dec in (("constant", A["constant"], B["constant_full"], B["constant_decoupled_only"]),
                                     ("moving", A["moving"], B["moving_full"], B["moving_decoupled_only"])):
        diffs = []
        for ra, rbf, rbd in zip(ka, kb_full, kb_dec):
            sa = set(norm_ms(m) for m in ra["open_multisets"])
            sbf = set(norm_ms(m) for m in rbf["open_multisets"])
            sbd = set(norm_ms(m) for m in rbd["open_multisets"])
            if sa != sbd or sa != sbf:
                diffs.append({"si": ra["si"], "A_open": len(sa), "B_open_all": len(sbf), "B_open_decoupled": len(sbd),
                              "A_minus_Bdec": len(sa - sbd), "Bdec_minus_A": len(sbd - sa),
                              "A_minus_Ball": len(sa - sbf), "Ball_minus_A": len(sbf - sa)})
        clos[fam] = {"structures": len(ka), "A_excluded": [r["si"] for r in ka if not r["open_multisets"]],
                     "B_all_excluded": [r["si"] for r in kb_full if not r["open_multisets"]],
                     "B_decoupled_excluded": [r["si"] for r in kb_dec if not r["open_multisets"]],
                     "A_open_total": sum(len(r["open_multisets"]) for r in ka),
                     "B_all_open_total": sum(len(r["open_multisets"]) for r in kb_full),
                     "differences": diffs}
    res = {"job_differences": job_diff, "leaf_count_equal_jobs": leaf_eq, "leaf_count_different": leaf_ne[:50],
           "n_leaf_count_different": len(leaf_ne), "kernel_B_only_levels": b_only, "kernel_A_jobs_not_in_B": a_only[:50],
           "closure": clos}
    with open(outp, "w") as fh:
        json.dump(res, fh, indent=1)
    print(f"job differences: {len(job_diff)} {job_diff[:5]}")
    print(f"leaf counts equal on {leaf_eq} checked jobs, different on {len(leaf_ne)} {leaf_ne[:3]}")
    print(f"kernel-B-only (coupled) levels: {b_only}; kernel-A jobs absent from B: {len(a_only)}")
    agree = not job_diff and not a_only
    for fam, c in clos.items():
        print(f"{fam}: A excluded {len(c['A_excluded'])}, B(all) {len(c['B_all_excluded'])}, B(decoupled) "
              f"{len(c['B_decoupled_excluded'])} of {c['structures']}; open multisets A {c['A_open_total']}, "
              f"B(all) {c['B_all_open_total']}; structures with any difference: {len(c['differences'])} {c['differences'][:4]}")
        agree = agree and not c["differences"]
    print("COMPARE: AGREE" if agree else "COMPARE: DISAGREE (see compare.json)")


if __name__ == "__main__":
    main()
