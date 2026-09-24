"""aud_domain.py -- c14-cut3-audit (NON-AUTHOR), Team A run 20260924-07.

Supplement to aud_witness.py (e).  For every job that aud_witness.json lists (every job keyed by an open
class, singles included), compare exactly:
  - the summed volume of the job's init_boxes (the tiled domain; singles: [1/128, M]),
  - the summed volume of its certified boxes (certificate file, if present) plus its open boxes,
  - whether the init boxes equal the product of the single jobs' open leaves (per token), and
  - whether every open box lies inside some init box.
This explains the 'volume mismatch' flag of aud_witness.json (which compared with the full cube).
Exact Fractions; stdlib only.  Usage (worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-07/c14-cut3-audit/aud_domain.py
"""
import gzip
import itertools
import json
import os
from collections import Counter
from fractions import Fraction as Q

ROOT = os.getcwd()
HERE = os.path.dirname(os.path.abspath(__file__))
MERGE = os.path.join(ROOT, "teams/team-a/runs/20260923-03/c14r2-merge")
LEVELS = ["singles", "pairs", "triples", "cpairs", "ctriples",
          "msingles", "mpairs", "mtriples", "mcpairs", "mctriples"]
M = Q(41422, 100000)
MMIN = Q(1, 128)


def cellname(region):
    r = list(region)
    if len(r) == 2:
        r = [r[0], "*", r[1], "*"]
    return "".join(str(x) for x in r)


def tokens_of(rec):
    return [("p" if s > 0 else "m") + cellname(r) for r, s in zip(rec["regions"], rec["signs"])]


def boxes_of(lst, n):
    return [tuple((Q(x[0]), Q(x[1])) for x in b[:n]) for b in lst]


def vol(box):
    v = Q(1)
    for a, b in box:
        v *= b - a
    return v


def main():
    W = json.load(open(os.path.join(HERE, "aud_witness.json")))
    jobs = {}
    for lv in LEVELS:
        p = os.path.join(MERGE, "certs", lv + "_summary.json")
        if os.path.exists(p):
            for r in json.load(open(p)):
                jobs[r["job"]] = (lv, r)
    singles = {}
    for j, (lv, r) in jobs.items():
        if lv.endswith("singles"):
            singles[(lv.startswith("m"), r["si"], tokens_of(r)[0])] = r
    out = {}
    stats = Counter()
    for j in sorted(W["cert_check"]):
        lv, r = jobs[j]
        n = len(r["regions"])
        opens = boxes_of(r["open"], n)
        ovol = sum((vol(b) for b in opens), Q(0))
        if "init_boxes" in r:
            init = boxes_of(r["init_boxes"], n)
        else:
            init = [tuple((MMIN, M) for _ in range(n))]
        ivol = sum((vol(b) for b in init), Q(0))
        # init boxes pairwise interior-disjoint (exact)
        disj = True
        for b1, b2 in itertools.combinations(init, 2):
            if all(max(x[0], y[0]) < min(x[1], y[1]) for x, y in zip(b1, b2)):
                disj = False
                break
        in_init = all(any(all(ia <= a and b <= ib for (a, b), (ia, ib) in zip(bx, ib_)) for ib_ in init) for bx in opens)
        prod = None
        if not lv.endswith("singles"):
            mv = lv.startswith("m")
            leaves = []
            for t in tokens_of(r):
                s = singles.get((mv, r["si"], t))
                leaves.append(boxes_of(s["open"], 1) if s else None)
            if all(x is not None for x in leaves):
                P = sorted(tuple(c[0] for c in combo) for combo in itertools.product(*leaves))
                prod = sorted(init) == P
        cvol = Q(0)
        nb = 0
        path = os.path.join(MERGE, "certs", j + ".jsonl.gz")
        if os.path.exists(path):
            with gzip.open(path, "rt") as fh:
                for line in fh:
                    k = line.index(',"tree"') if line.startswith('{"box":') else None
                    braw = json.loads(line[7:k]) if k else json.loads(line)["box"]
                    cvol += vol(tuple((Q(a), Q(b)) for a, b in braw))
                    nb += 1
        row = {"level": lv, "certfile": os.path.exists(path), "init_boxes": len(init), "init_disjoint": disj,
               "open_inside_init": in_init, "init_equals_product_of_single_open_leaves": prod,
               "init_volume": str(ivol), "cert_plus_open_volume": str(cvol + ovol),
               "equal": cvol + ovol == ivol, "deficit": str(ivol - cvol - ovol)}
        out[j] = row
        stats["jobs"] += 1
        stats["certfile"] += row["certfile"]
        stats["init_disjoint"] += disj
        stats["open_inside_init"] += in_init
        stats["cert+open==init"] += row["equal"]
        stats["cert+open==init (with certfile)"] += row["equal"] and row["certfile"]
        stats[f"init==product_of_singles:{prod}"] += 1
        if not row["equal"]:
            print("  unequal:", j, "certfile", row["certfile"], "deficit", float(ivol - cvol - ovol),
                  "init", float(ivol))
    json.dump({"stats": dict(stats), "jobs": out}, open(os.path.join(HERE, "aud_domain.json"), "w"), indent=1)
    print("stats:", dict(stats))


if __name__ == "__main__":
    main()
