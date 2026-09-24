"""sa_closure.py -- si20-closure-audit (own code): the 1140-multiset closure of si 20.

Types: 9 cells x 2 signs = 18 (cell list derived in sa_struct.py).  A packing in C14^c({(1,1),(2,2)})
has three T squares; choose for each one valid type (at least one exists: label exhaustiveness and a
sign always exist).  The multiset of the three chosen types is EXCLUDED if it contains a closed single
type or a closed pair type (a sub-multiset of size 2), where 'closed' is read from out/sa_union.json
(my own exact union).  Enumerates all C(20,3) = 1140 multisets.  Also: (i) the structural reason
(pigeonhole over two cells), (ii) sensitivity: removing any one of the 20 closed premises re-opens
some multiset, (iii) the cross type (0101,0202) is NOT needed (it is not closable: exact point).
Prints SA CLOSURE PASS."""
import itertools, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
CELLS = [f"0{a}0{b}" for a in "12B" for b in "12B"]
TYPES = [(c, g) for c in CELLS for g in (1, -1)]


def canon(ms):
    return tuple(sorted(ms, key=lambda t: (CELLS.index(t[0]), -t[1])))


def main():
    u = json.load(open(os.path.join(HERE, "out", "sa_union.json")))
    cs = {canon([tuple(t) for t in k]) for k in u["closed_single"]}
    cp = {canon([tuple(t) for t in k]) for k in u["closed_pair"]}
    assert len(cs) == 14 and len(cp) == 6

    def excluded(ms, cs, cp):
        return any(canon([t]) in cs for t in ms) or any(canon(p) in cp for p in itertools.combinations(ms, 2))

    allms = list(itertools.combinations_with_replacement(TYPES, 3))
    assert len(allms) == 1140
    open_ms = [ms for ms in allms if not excluded(ms, cs, cp)]
    print("multisets:", len(allms), " open:", len(open_ms))
    assert not open_ms
    # structural reason: the singles leave exactly the hole-cell types
    left = [t for t in TYPES if canon([t]) not in cs]
    assert sorted(left) == sorted([("0101", 1), ("0101", -1), ("0202", 1), ("0202", -1)]), left
    same_cell = {canon([(c, g1), (c, g2)]) for c in ("0101", "0202") for g1 in (1, -1) for g2 in (1, -1)}
    assert cp == same_cell, cp
    # sensitivity: every premise is load-bearing
    sens = {}
    for prem in sorted(cs | cp):
        cs2, cp2 = cs - {prem}, cp - {prem}
        n = sum(1 for ms in allms if not excluded(ms, cs2, cp2))
        sens["|".join(f"{c}{'+' if g > 0 else '-'}" for c, g in prem)] = n
        assert n > 0
    # the cross type is not a premise
    assert canon([("0101", 1), ("0202", 1)]) not in cp
    json.dump({"multisets": len(allms), "open": len(open_ms), "reopened_if_removed": sens},
              open(os.path.join(HERE, "out", "sa_closure.json"), "w"), indent=1)
    print("removing one premise re-opens:", sens)
    print("SA CLOSURE PASS")


if __name__ == "__main__":
    main()
