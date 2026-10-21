"""plan_closure.py (shard const-3, own helper, PLANNING ONLY, not evidence):
closure of the open multisets of structures 13 and 18 computed from the
producer-side summaries (singles/pairs/cpairs/triples/ctriples) in certs/,
with the same sign-wise rule as c14x_verify.closure_of. Only the verifier's
closure (certs/verify.json) is evidence.
Usage: python3 plan_closure.py [si,...]"""
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(HERE, "certs")
only = [int(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else [13, 18]


def norm(r):
    return (r[0], "*", r[1], "*") if len(r) == 2 else tuple(r)


idx = {}
for lev in ("singles", "pairs", "triples", "cpairs", "ctriples"):
    p = os.path.join(C, lev + "_summary.json")
    if not os.path.exists(p):
        continue
    for r in json.load(open(p)):
        idx[(lev, r["si"], tuple(norm(x) for x in r["regions"]), tuple(r["signs"]))] = (len(r["open"]) == 0)

vj = json.load(open(os.path.join(HERE, "..", "..", "c14-struct-decide", "certs", "verify.json")))


def closed(si, regs):
    N = len(regs)
    lv = {1: "singles", 2: "pairs", 3: "triples"}[N]
    cl = {1: "singles", 2: "cpairs", 3: "ctriples"}[N]
    for sg in itertools.product((1, -1), repeat=N):
        if idx.get((lv, si, regs, sg)) or (N >= 2 and idx.get((cl, si, regs, sg))):
            continue
        if N >= 2 and any(idx.get(("singles", si, (regs[q],), (sg[q],))) for q in range(N)):
            continue
        return False
    return True


for c in vj["closure"]:
    if c["si"] not in only:
        continue
    si = c["si"]
    cells = [tuple(x) for x in c["cells"]]
    op = []
    for ms in itertools.combinations_with_replacement(cells, 3):
        if any(closed(si, (r,)) for r in ms):
            continue
        if any(closed(si, (ms[a], ms[b])) for a, b in ((0, 1), (0, 2), (1, 2))):
            continue
        if closed(si, ms):
            continue
        op.append(ms)
    print("si", si, "open multisets (planning):", len(op))
    for ms in op:
        print("  ", ["".join(map(str, r)) for r in ms])
