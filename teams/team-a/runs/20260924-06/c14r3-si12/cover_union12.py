"""cover_union12.py -- copy of cover_union.py (c14-orbit20-2); ONE disclosed change by c14r3-si12: the hole-set assertion
is for si 12, [[0,1],[1,2]], instead of si 20.  Original docstring:
cover_union.py -- NEW (c14-orbit20-2): exact coverage of the tilt domain [MMIN,MMAX]^2 for each PAIR
TYPE {(cell0,sign0),(cell1,sign1)} (or SINGLE type (cell,sign), N = 1) by the union of the certified boxes of all VERIFIED jobs of that type
(any strengthening; every job's records were checked by o20_verify.py under that job's own header).
Only jobs listed with ok=true in the verify_jobs.py summaries are used, and each certificate file must
still have the sha256 recorded there.  Boxes are oriented so that coordinate 0 is the tilt of the
smaller type (sorted (cell, sign)); for two squares of the SAME type the swapped box is added as well
(label exchange maps a configuration with tilts (t0,t1) to one with (t1,t0) of the same job).
The coverage test is o20_verify.covered (exact, dyadic bisection).
Usage: python3 cover_union.py OUT.json SUMMARY.json [...]"""
import gzip
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import o20_verify as OV   # noqa: E402

out = sys.argv[1]
groups = {}
for sp in sys.argv[2:]:
    summ = json.load(open(sp))
    base_dir = os.path.join(os.path.dirname(os.path.abspath(sp)), "certs_tile")
    for name, r in summ.items():
        if name.startswith("_") or not r.get("ok"):
            continue
        assert r["holes"] == [[0, 1], [1, 2]] and len(r["cells"]) in (1, 2)   # [c14r3-si12 change: si-12 hole set]
        path = os.path.join(HERE, r["path"]) if "path" in r else os.path.join(base_dir, name + ".jsonl.gz")
        assert hashlib.sha256(open(path, "rb").read()).hexdigest() == r["cert_sha256"], ("certificate changed since verification", name)
        t = list(zip(r["cells"], r["signs"]))
        key = tuple(sorted(t))
        flip = len(t) == 2 and t[0] != key[0]
        boxes = []
        with gzip.open(path, "rt") as fh:
            for line in fh:
                b = json.loads(line)["box"]
                boxes.append([b[1], b[0]] if flip else b)
        if len(key) == 2 and key[0] == key[1]:
            boxes += [[b[1], b[0]] for b in boxes]
        g = groups.setdefault(key, {"jobs": [], "boxes": []})
        g["jobs"].append(name)
        g["boxes"] += boxes
res = {}
for key, g in sorted(groups.items()):
    cov = OV.covered(g["boxes"], len(key), False)
    k = "|".join(f"{c}{'+' if s > 0 else '-'}" for c, s in key)
    res[k] = {"types": [list(x) for x in key], "jobs": g["jobs"], "boxes": len(g["boxes"]), "complete": cov}
    print(k, "jobs", g["jobs"], "boxes", len(g["boxes"]), "COMPLETE" if cov else "incomplete")
json.dump(res, open(out, "w"), indent=1)
