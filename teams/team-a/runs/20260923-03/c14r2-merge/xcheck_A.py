"""xcheck_A.py -- c14r2-merge: agreement of the two non-author drivers on the decoupled pair jobs they both
checked: kernel A's xa_replay.py (kA_out/{pairs,mpairs}.jsonl, 2-D sweep coverage) and kc_replay.py's
decoupled mode (kc/kc_out/merged/coupled.jsonl, levels pairs/mpairs; kernel A's check_tree with kc's own
N-D coverage).  Reports jobs where 'complete' (PASS) or the exact leaf count differ.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def jl(p):
    return {json.loads(l)["job"]: json.loads(l) for l in open(p)}


def main():
    xa = {}
    for lv in ("pairs", "mpairs"):
        xa.update(jl(os.path.join(HERE, "kA_out", lv + ".jsonl")))
    kc = jl(os.path.join(HERE, "kc", "kc_out", "merged", "coupled.jsonl"))
    both = [j for j, r in kc.items() if r.get("level") in ("pairs", "mpairs") and j in xa]
    diff = []
    for j in both:
        a, c = xa[j], kc[j]
        ca = bool(a.get("complete")) and "FAIL" not in a
        cc = c["verdict"] == "PASS"
        if ca != cc or (ca and cc and a.get("leaves") != c.get("leaves")):
            diff.append((j, ca, cc, a.get("leaves"), c.get("leaves")))
    print("decoupled pair jobs checked by both drivers:", len(both),
          "| complete in both:", sum(1 for j in both if kc[j]["verdict"] == "PASS"), "| differences:", len(diff))
    for d in diff[:20]:
        print("  ", d)
    print("XCHECK A PASS" if not diff else "XCHECK A DIFF")


if __name__ == "__main__":
    main()
