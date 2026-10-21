"""kc_closure.py -- sign-wise pigeonhole closure (C14X.md s4) for chosen structures, computed ONLY from my
own replay results in kc_out/TAG/ (singles/msingles.jsonl and coupled.jsonl, which also holds the
decoupled pairs/triples replayed with --dc/--dm).  Cells are built from kernel A's structures.

A sub-multiset S (1, 2 or 3 cells) is closed when, for EVERY sign vector, some member's single job is
complete (|S| >= 2), or S's own job at that sign vector (any order of the members) is a PASS complete
tiling.  Mode (i) uses decoupled jobs only; mode (ii) adds coupled jobs (cpairs/ctriples, verified by
MY coupled kernel).  A 3-multiset is excluded when some sub-multiset is closed.

Usage: python3 kc_closure.py TAG c:SI[,SI..] [m:SI,..]    prints the open counts; writes kc_out/TAG/closure.json
"""
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_lib as X          # noqa: E402


def norm(r):
    r = tuple(r)
    return (r[0], "*", r[1], "*") if len(r) == 2 else r


def cells_of(st, moving):
    def labs(comp):
        b = comp[2]
        if moving:
            return [f"e{j}{j}" for j in b] + [f"e{j}{j + 1}" for j in b if j + 1 in b]
        return [str(b[0]), str(b[1]), "B"] if len(b) == 2 else ["*"]
    return [(ix, lx, iy, ly) for ix, cx in enumerate(st.cx) for lx in labs(cx)
            for iy, cy in enumerate(st.cy) for ly in labs(cy)]


def load(p):
    out = []
    if os.path.exists(p):
        for line in open(p):
            out.append(json.loads(line))
    return out


def closure_one(si, st, moving, singles, multi, use_coupled):
    comp1 = {}
    for r in singles:
        if r.get("ok") and r["si"] == si:
            comp1[(tuple(r["region"]), r["sign"])] = (len(r["open"]) == 0)
    compN = set()
    for r in multi:
        if r["si"] != si or r["verdict"] != "PASS":
            continue
        if r["level"].startswith("m") != moving:
            continue
        coupled = r["level"].lstrip("m").startswith("c")
        if coupled and not use_coupled:
            continue
        regs = [norm(x) for x in r["regions"]]
        for perm in itertools.permutations(range(len(regs))):
            compN.add((tuple(regs[q] for q in perm), tuple(r["signs"][q] for q in perm)))
    cells = cells_of(st, moving)
    missing = [(c, g) for c in cells for g in (1, -1) if (c, g) not in comp1]
    memo = {}

    def closed(S):
        if S in memo:
            return memo[S]
        ok = True
        for sg in itertools.product((1, -1), repeat=len(S)):
            if len(S) == 1:
                if comp1.get((S[0], sg[0]), False):
                    continue
                ok = False
                break
            if any(comp1.get((S[q], sg[q]), False) for q in range(len(S))):
                continue
            if (S, sg) in compN:
                continue
            ok = False
            break
        memo[S] = ok
        return ok

    openms = []
    for ms in itertools.combinations_with_replacement(cells, 3):
        hit = any(closed((c,)) for c in ms) or \
            any(closed((ms[a], ms[b])) for a, b in ((0, 1), (0, 2), (1, 2))) or closed(ms)
        if not hit:
            openms.append(ms)
    # REFINED (sign-wise) closure: M is excluded if for EVERY sign vector of the three squares some
    # sub-tuple S (|S| = 1, 2, 3) has a complete job (single: empty F-domain) with those cells and signs.
    # Proof: fix the actual packing and its signs; if a tilt of S lies in a certified leaf of its single
    # job it is excluded there; otherwise all tilts of S lie in F-domains, hence in an initial box of the
    # complete job, hence in a certified leaf, whose rows involve only S, cores and walls.
    ropen = []
    for ms in itertools.combinations_with_replacement(cells, 3):
        ok = True
        for sg in itertools.product((1, -1), repeat=3):
            good = any(comp1.get((ms[q], sg[q]), False) for q in range(3)) or \
                any(((ms[a], ms[b]), (sg[a], sg[b])) in compN for a, b in ((0, 1), (0, 2), (1, 2))) or \
                ((tuple(ms), tuple(sg)) in compN)
            if not good:
                ok = False
                break
        if not ok:
            ropen.append(ms)
    return {"si": si, "moving": moving, "ncells": len(cells), "missing_singles": len(missing),
            "open": len(openms), "open_list": ["|".join("".join(str(q) for q in c) for c in ms) for ms in openms],
            "refined_open": len(ropen)}


def main():
    tag = sys.argv[1]
    d = os.path.join(HERE, "kc_out", tag)
    multi = load(os.path.join(d, "coupled.jsonl"))
    out = []
    for arg in sys.argv[2:]:
        kind, sis = arg.split(":")
        moving = kind == "m"
        singles = load(os.path.join(d, ("msingles" if moving else "singles") + ".jsonl"))
        if moving:
            structs = [X.pattern_struct(k) for k in X.moving_patterns()]
        else:
            structs = [X.const_struct(list(r)) for r, _ in X.hole_orbits()]
        for si in (int(q) for q in sis.split(",")):
            a = closure_one(si, structs[si], moving, singles, multi, False)
            b = closure_one(si, structs[si], moving, singles, multi, True)
            gained = sorted(set(a["open_list"]) - set(b["open_list"]))
            print(f"{kind} si {si}: cells {a['ncells']}, missing singles {a['missing_singles']}; open multisets "
                  f"decoupled-only {a['open']}, with coupled {b['open']} (closed by coupled: {len(gained)}); "
                  f"refined closure: decoupled-only {a['refined_open']}, with coupled {b['refined_open']}")
            out.append({"decoupled_only": a, "with_coupled": b, "closed_by_coupled": gained})
    json.dump(out, open(os.path.join(d, "closure.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
