"""build_own_points.py -- resolver adversary-rks1-f0 (own code, exact).

Builds the four sign variants of the object's exact point exact_pp_8_8.json (cross pair
(0101,0202), m = (1/8,1/8), holes {(1,1),(2,2)}) WITHOUT any search:
  own_pp_8_8.json : the object's configuration, A squares axis-parallel at the core centres;
  own_pm_8_8.json : the same centres, T1 (cell 0202) rotated the other way (sign -1);
  own_mm_8_8.json : exact transpose (x,y) -> (y,x) of own_pp (cells 0101 / 0202 are transpose-fixed,
                    core kl -> lk, every orientation reverses: signs flip);
  own_mp_8_8.json : exact transpose of own_pm.
The files are then checked DIRECTLY by res_wide_check.py (no symmetry argument is used as evidence).
Usage: python3 build_own_points.py OBJECT_exact_pp_8_8.json OUTDIR
"""
import json
import sys
from fractions import Fraction as Q


def dump(P, path, prov):
    D = {"cells": P["cells"], "signs": P["signs"], "m": [str(x) for x in P["m"]],
         "T": [[str(a), str(b)] for a, b in P["T"]],
         "A": {k: [str(v[0]), str(v[1]), str(v[2])] for k, v in sorted(P["A"].items())},
         "provenance": prov}
    with open(path, "w") as fh:
        json.dump(D, fh, indent=1)


def transpose(P):
    return {"cells": list(P["cells"]),                         # "0101" and "0202" are symmetric codes
            "signs": [-g for g in P["signs"]],
            "m": list(P["m"]),
            "T": [(b, a) for a, b in P["T"]],
            "A": {k[1] + k[0]: (v[1], v[0], -v[2]) for k, v in P["A"].items()}}


def main(src, out):
    D = json.load(open(src))
    assert D["cells"] == ["0101", "0202"] and [int(x) for x in D["signs"]] == [1, 1]
    assert [Q(x) for x in D["m"]] == [Q(1, 8), Q(1, 8)]
    pp = {"cells": D["cells"], "signs": [1, 1], "m": [Q(1, 8), Q(1, 8)],
          "T": [(Q(a), Q(b)) for a, b in D["T"]],
          "A": {k: (Q(v[0]), Q(v[1]), Q(0)) for k, v in D["cores"].items()}}
    pm = dict(pp, signs=[1, -1])
    dump(pp, out + "/own_pp_8_8.json", "object exact_pp_8_8.json, A squares axis-parallel at the core centres")
    dump(pm, out + "/own_pm_8_8.json", "own_pp_8_8 with T1 (0202) sign flipped; centres unchanged")
    dump(transpose(pp), out + "/own_mm_8_8.json", "exact transpose of own_pp_8_8")
    dump(transpose(pm), out + "/own_mp_8_8.json", "exact transpose of own_pm_8_8")
    print("BUILT 4 files in", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
