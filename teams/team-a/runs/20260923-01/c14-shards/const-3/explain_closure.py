"""explain_closure.py (shard const-3, own helper, reads certs/verify.json only):
for each multiset that was open in the producer's closure (si 13, 18), name the
first closed sub-multiset (verifier rule: every sign combination has a complete
verified job of that sub-multiset -- pairs or cpairs -- or a complete verified
single of one member with its sign)."""
import itertools
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
v = json.load(open(os.path.join(HERE, "certs", "verify.json")))
p = json.load(open(os.path.join(HERE, "..", "..", "c14-struct-decide", "certs", "verify.json")))


def norm(r):
    return (r[0], "*", r[1], "*") if len(r) == 2 else tuple(r)


idx = {}
for n, j in v["jobs"].items():
    idx[(n.split("_")[0], j["si"], tuple(norm(r) for r in j["regions"]), tuple(j["signs"]))] = (j["complete"], n)


def why(si, regs):
    N = len(regs)
    out = []
    for sg in itertools.product((1, -1), repeat=N):
        hit = None
        for lv in ({1: ["singles"], 2: ["pairs", "cpairs"], 3: ["triples", "ctriples"]}[N]):
            c = idx.get((lv, si, regs, sg))
            if c and c[0]:
                hit = c[1]
                break
        if hit is None and N >= 2:
            for q in range(N):
                c = idx.get(("singles", si, (regs[q],), (sg[q],)))
                if c and c[0]:
                    hit = c[1]
                    break
        if hit is None:
            return None
        out.append(hit)
    return out


code = lambda r: "".join(map(str, r))
for c in p["closure"]:
    if c["si"] not in (13, 18):
        continue
    si = c["si"]
    print(f"si {si} holes {c['holes']}: {len(c['open_multisets'])} producer-open multisets")
    allok = True
    for ms in c["open_multisets"]:
        ms = tuple(tuple(r) for r in ms)
        subs = [(r,) for r in ms] + [(ms[a], ms[b]) for a, b in ((0, 1), (0, 2), (1, 2))] + [ms]
        found = None
        for s in subs:
            w = why(si, s)
            if w:
                found = (s, w)
                break
        if found is None:
            allok = False
            print("  OPEN", [code(r) for r in ms])
        else:
            print("  ", [code(r) for r in ms], "closed by", [code(r) for r in found[0]], "via", sorted(set(found[1])))
    print("  all closed" if allok else "  NOT all closed")
