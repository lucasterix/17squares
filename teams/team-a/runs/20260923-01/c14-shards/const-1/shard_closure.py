"""shard_closure.py (shard const-1, NEW; reads ONLY the verifier's output certs/verify.json):
sign-wise refined closure.  The verifier's closure (c14x_verify.closure_of) excludes a
multiset M of three cells if ONE sub-multiset S is closed for ALL sign assignments of S.
The refined closure excludes M if for EVERY sign assignment sigma of M's three squares there
is a sub-multiset S (1, 2 or 3 of the squares) whose job with the signs sigma|S is a verified
COMPLETE job (levels singles / pairs|cpairs / triples|ctriples; for equal cells either order
of the signs).  Proof: as in C14X.md s4, applied to the actual signs of the packing's three
T squares (a complete job with initial boxes = product of the single F-domains covers every
tilt tuple not already covered by a certified single leaf).
Usage: python3 shard_closure.py [certs/verify.json] [si,si,...]"""
import itertools
import json
import sys

vj = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "certs/verify.json"))
only = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else [12, 13, 14, 15, 16, 17, 18, 19]


def norm(r):
    return (r[0], "*", r[1], "*") if len(r) == 2 else tuple(r)


done = set()
for name, j in vj["jobs"].items():
    lvl = name.split("_")[0]
    if lvl.startswith("m") or not j["complete"] or not j.get("checked", True):
        continue
    base = {"singles": 1, "pairs": 2, "cpairs": 2, "triples": 3, "ctriples": 3}[lvl]
    done.add((j["si"], tuple(norm(r) for r in j["regions"]), tuple(j["signs"])))


def comp(si, cells, signs):
    for perm in set(itertools.permutations(range(len(cells)))):
        c = tuple(cells[p] for p in perm)
        s = tuple(signs[p] for p in perm)
        if (si, c, s) in done:
            return True
    return False


tot_v = tot_r = 0
for c in vj["closure"]:
    si = c["si"]
    if si not in only:
        continue
    ref_open = []
    for ms in c["open_multisets"]:
        ms = [tuple(r) for r in ms]
        ok = True
        for sg in itertools.product((1, -1), repeat=3):
            hit = False
            for k in (1, 2, 3):
                for sub in itertools.combinations(range(3), k):
                    if comp(si, [ms[q] for q in sub], [sg[q] for q in sub]):
                        hit = True
                        break
                if hit:
                    break
            if not hit:
                ok = False
                break
        if not ok:
            ref_open.append(ms)
    tot_v += len(c["open_multisets"])
    tot_r += len(ref_open)
    print(f"structure {si} {c['holes']}: verifier-closure open {len(c['open_multisets'])}, refined open {len(ref_open)}")
print("total open: verifier", tot_v, "refined", tot_r)
