"""open_signs.py -- c14r2-merge: for every multiset left open by the refined rule (kernel A verdicts, mode C and
mode D), list the sign vectors (as multisets of (cell, sign)) not covered by any complete sub-multiset job.
Output open_signs.json and a short print for si 4 and si 138 (moving) and counts for si 12, 20."""
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from r2_closure import merged_jobs, verdicts_A, norm  # noqa: E402


def main():
    jobs = merged_jobs()
    A, _, _ = verdicts_A(jobs)
    d = json.load(open(os.path.join(HERE, "r2_closure.json")))
    out = {}
    for mode in ("D", "C"):
        comp = set()
        for j, (lv, rec, ch) in jobs.items():
            if not A.get(j):
                continue
            base = lv[1:] if lv.startswith("m") else lv
            if base in ("cpairs", "ctriples") and mode != "C":
                continue
            comp.add((lv.startswith("m"), rec["si"], tuple(sorted(zip((norm(r) for r in rec["regions"]), rec["signs"])))))
        res = d["results"][f"A{mode}_refined"]
        for fam, key in (("m", "moving_open_lists"), ("c", "const_open_lists")):
            for si, lst in res[key].items():
                for s in lst:
                    cells = []
                    for c in s.split("-"):
                        cells.append((int(c[0]), c[1:4], int(c[4]), c[5:8]) if fam == "m" else (int(c[0]), c[1], int(c[2]), c[3]))
                    unc = set()
                    for sg in itertools.product((1, -1), repeat=3):
                        el = list(zip(cells, sg))
                        if not any((fam == "m", int(si), tuple(sorted(el[i] for i in I))) in comp
                                   for k in (1, 2, 3) for I in itertools.combinations(range(3), k)):
                            unc.add(tuple(sorted(("p" if g > 0 else "m") + "".join(map(str, c)) for c, g in el)))
                    out.setdefault(mode, {}).setdefault(f"{fam}{si}", {})[s] = sorted(" ".join(u) for u in unc)
    json.dump(out, open(os.path.join(HERE, "open_signs.json"), "w"), indent=1)
    for mode in ("C", "D"):
        for k in ("m4", "m138"):
            for s, u in out[mode].get(k, {}).items():
                print(mode, k, s, "uncovered sign classes:", len(u), u if len(u) <= 2 else "")
        for k in ("c12", "c20"):
            print(mode, k, "open", len(out[mode].get(k, {})), "uncovered sign classes",
                  sum(len(u) for u in out[mode].get(k, {}).values()))


if __name__ == "__main__":
    main()
