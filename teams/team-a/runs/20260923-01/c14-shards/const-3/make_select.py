"""make_select.py (shard const-3, own helper, information only):
work list of the sub-pairs of the open multisets of the given structures in a
verify.json closure, written in the driver's --select format [si, [r1, r2]].
Usage: python3 make_select.py VERIFY_JSON si,si OUT_JSON"""
import itertools
import json
import sys

vj = json.load(open(sys.argv[1]))
only = [int(x) for x in sys.argv[2].split(",")]
out = set()
for c in vj["closure"]:
    if c["si"] not in only:
        continue
    for ms in c["open_multisets"]:
        rs = [tuple(r) if not (r[1] == "*" and r[3] == "*") else (r[0], r[2]) for r in ms]
        for a, b in itertools.combinations(range(3), 2):
            out.add((c["si"], (rs[a], rs[b])))
res = sorted([si, [list(x) for x in p]] for si, p in out)
json.dump(res, open(sys.argv[3], "w"))
print(len(res), "pairs;", {si: sum(1 for x in res if x[0] == si) for si in only})
