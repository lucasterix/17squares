"""kB_closure.py -- c14-merge: closure of the merged set by the producer's kernel
(kernelB/c14x_verify.py, byte-identical to 08b11ad, sha256 930223c9...), read from the
verify.json that kernel B wrote in certs/.

(a) closure_of over all verified jobs (identical to verify.json's own closure; checked);
(b) closure_of with every coupled job (cpairs, ctriples, mcpairs, mctriples) removed,
    i.e. the decoupled-only closure -- the part that kernel A can check at all.
Uses only kernel B's functions (structure, orbit_reps, moving_patterns, pattern_structure,
closure_of); this script adds no geometry.

Usage: /opt/homebrew/bin/python3 kB_closure.py [CERTDIR [RESULT.json]]
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "kernelB"))
import c14x_verify as V   # noqa: E402

COUPLED = ("cpairs", "ctriples", "mcpairs", "mctriples")


def labs_c(comp):
    return [str(comp[2][0]), str(comp[2][1]), "B"] if len(comp[2]) == 2 else ["*"]


def labs_m(comp):
    b = comp[2]
    return [f"e{j}{j}" for j in b] + [f"e{j}{j + 1}" for j in b if j + 1 in b]


def main():
    cdir = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, "certs")
    resf = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "kB_closure.json")
    rep = json.load(open(os.path.join(cdir, "verify.json")))
    reps = V.orbit_reps()
    cst = [V.structure([tuple(c) for c in r]) for r in reps]
    mkeys = V.moving_patterns()
    mst = [V.pattern_structure(k) for k in mkeys]
    full_c = V.closure_of(rep, "", cst, labs_c)
    full_m = V.closure_of(rep, "m", mst, labs_m)
    same = ([c["open_multisets"] for c in full_c] == [c["open_multisets"] for c in rep["closure"]] and
            [c["open_multisets"] for c in full_m] == [c["open_multisets"] for c in rep.get("closure_moving", [])])
    dec = {"jobs": {n: j for n, j in rep["jobs"].items() if n.split("_")[0] not in COUPLED}}
    dec_c = V.closure_of(dec, "", cst, labs_c)
    dec_m = V.closure_of(dec, "m", mst, labs_m)
    lv = {}
    for n, j in rep["jobs"].items():
        k = n.split("_")[0]
        d = lv.setdefault(k, {"jobs": 0, "checked": 0, "complete": 0, "leaves": 0, "min_norm_margin": None})
        d["jobs"] += 1
        d["checked"] += bool(j["checked"])
        d["complete"] += bool(j["complete"])
        d["leaves"] += j["leaves"]
        m = j.get("min_norm_margin")
        if m is not None:
            d["min_norm_margin"] = m if d["min_norm_margin"] is None else min(d["min_norm_margin"], m)

    def pack(cl):
        return [{"si": i, "open": len(c["open_multisets"]), "open_multisets": c["open_multisets"]} for i, c in enumerate(cl)]
    res = {"verify_fail": rep["fail"], "level_stats": lv, "closure_matches_verify_json": same,
           "constant_full": pack(full_c), "moving_full": pack(full_m),
           "constant_decoupled_only": pack(dec_c), "moving_decoupled_only": pack(dec_m)}
    with open(resf, "w") as fh:
        json.dump(res, fh, indent=1)
    for k, d in sorted(lv.items()):
        print(f"kernel B {k}: {d}")
    for tag, cc, mm in (("all verified jobs", full_c, full_m), ("decoupled only", dec_c, dec_m)):
        ce = [i for i, c in enumerate(cc) if not c["open_multisets"]]
        me = [i for i, c in enumerate(mm) if not c["open_multisets"]]
        print(f"kernel B closure ({tag}): constant excluded {len(ce)} of {len(cc)}; moving excluded {len(me)} of {len(mm)}")
        print("  constant open:", {i: len(c["open_multisets"]) for i, c in enumerate(cc) if c["open_multisets"]})
        print("  moving open:", {i: len(c["open_multisets"]) for i, c in enumerate(mm) if c["open_multisets"]})
    print("closure recomputation equals verify.json:", same, "| verify failures:", len(rep["fail"]))


if __name__ == "__main__":
    main()
