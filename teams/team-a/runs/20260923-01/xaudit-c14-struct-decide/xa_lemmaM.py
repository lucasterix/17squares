"""xa_lemmaM.py -- auditor's checks of Lemma M (moving-hole token patterns).

1. Line-level token simulation (exact combinatorics, from TOK (e): a token is fixed in a
   cell, or a one-step slider whose index drops from k+1 to k at one breakpoint).  For a
   line of 4 cells carrying r tokens (r = 2, 3), enumerate every assignment of kinds and
   every order of breakpoints, keep those whose occupied cells are distinct at every phase,
   and record the supports (visited cells) of the holes.  Checks: the hole supports of one
   line are always pairwise DISJOINT and each is an interval; every slider group sharing a
   cell is a set of consecutive bands (a chain).
2. Cross-check with the independent classification TEAM-A-R03-C14P-PAT (HP-CLASS, file
   ../c14-hole-placement/holes_classify.json, read as DATA): every Lemma M orbit is an
   HP-CLASS orbit, and the HP-CLASS orbits missing from Lemma M are exactly those with two
   holes on one line with overlapping supports, which part 1 shows impossible.
Prints XA_LEMMAM PASS.
"""
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_lib as X   # noqa: E402


def line_supports(r):
    kinds = [("F", c) for c in range(4)] + [("S", k) for k in range(3)]
    found = set()
    ok_all = True
    for ks in itertools.product(kinds, repeat=r):
        sl = [i for i, k in enumerate(ks) if k[0] == "S"]
        for order in itertools.permutations(sl):
            # phase intervals: before any breakpoint, after the first, ..., after all
            states = []
            for t in range(len(order) + 1):
                moved = set(order[:t])
                cells = []
                for i, (kd, c) in enumerate(ks):
                    if kd == "F":
                        cells.append(c)
                    else:
                        cells.append(c if i in moved else c + 1)
                states.append(cells)
            if any(len(set(s)) != r for s in states):
                continue
            # holes tracked through transitions: each breakpoint moves one token c+1 -> c,
            # so exactly one hole moves c -> c+1
            holes = [sorted(set(range(4)) - set(states[0]))]
            sup = {h: {h} for h in holes[0]}
            cur = {h: h for h in holes[0]}          # hole id -> current cell
            for t, i in enumerate(order):
                c = ks[i][1]
                hid = [h for h, cell in cur.items() if cell == c]
                if len(hid) != 1:
                    ok_all = False
                    continue
                cur[hid[0]] = c + 1
                sup[hid[0]].add(c + 1)
            sups = [tuple(sorted(v)) for v in sup.values()]
            for a, b in itertools.combinations(sups, 2):
                if set(a) & set(b):
                    ok_all = False
            for a in sups:
                if list(a) != list(range(a[0], a[-1] + 1)):
                    ok_all = False
            found.add(tuple(sorted(sups)))
    return ok_all, sorted(found)


def canon(sups):
    best = None
    for g in X.SYMS:
        key = tuple(sorted(tuple(sorted(X.sym(g, c) for c in s)) for s in sups))
        if best is None or key < best:
            best = key
    return best


def main():
    fails = []
    out = {}
    for r in (2, 3):
        ok, sups = line_supports(r)
        out[f"line_{r}_tokens"] = {"ok": ok, "support_patterns": [list(map(list, s)) for s in sups]}
        if not ok:
            fails.append(f"line simulation r={r}")
    M = set()
    for groups, holes in X.moving_patterns():
        M.add(canon([tuple(g) for g in groups] + [(h,) for h in holes]))
    p = os.path.join(HERE, "..", "c14-hole-placement", "holes_classify.json")
    extra = []
    if os.path.exists(p):
        H = set()
        for rep in json.load(open(p))["representatives"]:
            if rep["type"] != "C":
                H.add(canon([tuple(tuple(c) for c in s) for s in rep["supports"]]))
        extra = [h for h in H if h not in M]
        missing = [m for m in M if m not in H]
        if missing:
            fails.append("Lemma M orbit absent from HP-CLASS")
        for e in extra:
            a, b = e
            same_line = len({c[0] for c in a + b}) == 1 or len({c[1] for c in a + b}) == 1
            if not (same_line and set(a) & set(b)):
                fails.append(("HP-CLASS extra orbit not of the overlapping same-line kind", e))
        out["hpclass"] = {"lemmaM_orbits": len(M), "hpclass_moving_orbits": len(H),
                          "extra_in_hpclass": [list(map(list, map(list, e))) for e in extra]}
    json.dump({"out": out, "fails": fails}, open(os.path.join(HERE, "xa_lemmaM.json"), "w"), indent=1)
    print("line supports r=2:", out["line_2_tokens"]["support_patterns"])
    print("Lemma M orbits", len(M), "| HP-CLASS extra (impossible) orbits", len(extra))
    print("XA_LEMMAM PASS" if not fails else f"XA_LEMMAM FAIL {fails}")


if __name__ == "__main__":
    main()
