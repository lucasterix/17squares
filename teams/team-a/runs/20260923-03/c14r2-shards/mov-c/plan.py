"""plan.py -- INFORMATION ONLY (work-list helper; the verifier recomputes the closure).

python3 plan.py            : per si, open multisets from certs/verify.json, the
                             sub-pairs that would close them, and pair status
python3 plan.py sel NAME si:cellA-cellB[,...]  : write a --select file NAME for c14x_run.py
Cells are written as job-name codes, e.g. 0e000e00.
"""
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def code(r):
    return f"{r[0]}{r[1]}{r[2]}{r[3]}"


def parse(c):
    return [int(c[0]), c[1:4], int(c[4]), c[5:8]]


if len(sys.argv) > 1 and sys.argv[1] == "sel":
    out = []
    for item in sys.argv[3].split(","):
        si, pr = item.split(":")
        cs = pr.split("-")
        out.append([int(si), [parse(c) for c in cs]])
    json.dump(out, open(sys.argv[2], "w"))
    print("wrote", sys.argv[2], len(out), "combos")
    sys.exit(0)

v = json.load(open(os.path.join(HERE, "certs", "verify.json")))
jobs = v["jobs"]
for c in v["closure_moving"]:
    if c["si"] not in (182, 185):
        continue
    if not c["open_multisets"]:
        if c["si"] in (182, 185):
            print("si", c["si"], "CLOSED")
        continue
    si = c["si"]
    oms = [tuple(code(r) for r in ms) for ms in c["open_multisets"]]
    cnt = {}
    for ms in oms:
        for a, b in set(itertools.combinations(ms, 2)):  # regs order, as the driver names jobs
            cnt[(a, b)] = cnt.get((a, b), 0) + 1
    print("si", si, "open", len(oms))
    st = {}
    for name, j in jobs.items():
        if name.startswith("mpairs_") and j["si"] == si:
            st[name] = j["complete"]
    for (a, b), n in sorted(cnt.items(), key=lambda x: -x[1]):
        stat = []
        for sg in ("pp", "pm", "mp", "mm"):
            nm = f"mpairs_{si}_{a}-{b}_{sg}"
            stat.append({True: "C", False: "i"}.get(st.get(nm), "."))
        print(f"  {a}-{b} closes {n:3d}  signs {''.join(stat)}")
