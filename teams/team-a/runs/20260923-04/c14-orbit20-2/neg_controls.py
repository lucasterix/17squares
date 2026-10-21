"""neg_controls.py -- NEW (c14-orbit20-2): negative controls for o20_verify.py on this run's certificates.
Each tampered certificate must be REJECTED (AssertionError / KeyError / ValueError).  Tampering:
 T1 point certificate pt_0101-0102_mm_m2-5_ta: remove 'ta' from strong (the S2 rows are then not available);
 T2 same: delete one option of the ta branch;
 T3 same: multiply one Farkas multiplier by 1/1000 in a multi-row leaf of a tile record (H1H1_pp_ta);
 T4 same: move a tile record of S_0102_p to the image cell 0201 without renaming (wrong job);
 T5 same: evaluate the D-renamed single S_0102_p__D under the ORIGINAL cells/signs;
 T6 same: widen the tilt box of a tile record of H1H1_pm_ta by one grid step.
Usage: python3 neg_controls.py"""
import copy
import gzip
import json
import os
import sys
from fractions import Fraction as Q

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import o20_verify as OV   # noqa: E402

H = [[1, 1], [2, 2]]


def rejected(f):
    try:
        f()
    except (AssertionError, KeyError, ValueError) as e:
        return True, type(e).__name__
    return False, None


def first(path, pred=lambda r: True):
    with gzip.open(path, "rt") as fh:
        for line in fh:
            r = json.loads(line)
            if pred(r):
                return r
    raise SystemExit("no record " + path)


def has_multi_leaf(t):
    if "f" in t:
        return len(t["f"]) >= 2
    if "e" in t:
        return False
    if "z" in t:
        return has_multi_leaf(t["lo"]) or has_multi_leaf(t["hi"])
    return any(has_multi_leaf(s) for s in t["c"].values())


def scale_one(t):
    if "f" in t and len(t["f"]) >= 2:
        t["f"][0][1] = str(Q(t["f"][0][1]) / 1000)
        return True
    if "e" in t or "f" in t:
        return False
    if "z" in t:
        return scale_one(t["lo"]) or scale_one(t["hi"])
    return any(scale_one(s) for s in t["c"].values())


ok = True
pc = json.load(open(os.path.join(HERE, "certs_point/pt_0101-0102_mm_m2-5_ta.json")))
res = []
# positive control first
OV.verify_record(H, pc["cells"], pc["signs"], pc["box"], pc["strong"], pc["tree"])
c1 = copy.deepcopy(pc)
res.append(("T1 strong without ta", rejected(lambda: OV.verify_record(H, c1["cells"], c1["signs"], c1["box"], ["aa", "wl"], c1["tree"]))))
c2 = copy.deepcopy(pc)
del c2["tree"]["c"][sorted(c2["tree"]["c"])[0]]
res.append(("T2 ta option deleted", rejected(lambda: OV.verify_record(H, c2["cells"], c2["signs"], c2["box"], c2["strong"], c2["tree"]))))
hp = json.load(open(os.path.join(HERE, "certs_tile/H1H1_pp_ta.header.json")))
r3 = first(os.path.join(HERE, "certs_tile/H1H1_pp_ta.jsonl.gz"), lambda r: has_multi_leaf(r["tree"]))
OV.verify_record(hp["holes"], hp["cells"], hp["signs"], r3["box"], hp["strong"], r3["tree"])
t3 = copy.deepcopy(r3["tree"])
scale_one(t3)
res.append(("T3 multiplier / 1000", rejected(lambda: OV.verify_record(hp["holes"], hp["cells"], hp["signs"], r3["box"], hp["strong"], t3))))
hs = json.load(open(os.path.join(HERE, "certs_tile/S_0102_p.header.json")))
r4 = first(os.path.join(HERE, "certs_tile/S_0102_p.jsonl.gz"), lambda r: "b" in r["tree"] or "z" in r["tree"])
res.append(("T4 record moved to cell 0201", rejected(lambda: OV.verify_record(H, ["0201"], hs["signs"], r4["box"], hs["strong"], r4["tree"]))))
r5 = first(os.path.join(HERE, "certs_derived/S_0102_p__D.jsonl.gz"), lambda r: "b" in r["tree"] or "z" in r["tree"])
res.append(("T5 D-renamed record under original cell/sign", rejected(lambda: OV.verify_record(H, ["0102"], [1], r5["box"], hs["strong"], r5["tree"]))))
hm = json.load(open(os.path.join(HERE, "certs_tile/H1H1_pm_ta.header.json")))
r6 = first(os.path.join(HERE, "certs_tile/H1H1_pm_ta.jsonl.gz"), lambda r: has_multi_leaf(r["tree"]))
OV.verify_record(hm["holes"], hm["cells"], hm["signs"], r6["box"], hm["strong"], r6["tree"])
st = (OV.MMAX - OV.MMIN) / 128
b6 = [[r6["box"][0][0], str(min(OV.MMAX, Q(r6["box"][0][1]) + st))], r6["box"][1]]
res.append(("T6 tilt box widened by one grid step", rejected(lambda: OV.verify_record(hm["holes"], hm["cells"], hm["signs"], b6, hm["strong"], r6["tree"]))))
for name, (rej, why) in res:
    print(name, "REJECTED (%s)" % why if rej else "ACCEPTED  <-- control failed")
    ok = ok and rej
print("NEG CONTROLS PASS" if ok else "NEG CONTROLS: SOME TAMPERED CERTIFICATE WAS ACCEPTED (see above)")
