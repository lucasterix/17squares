"""make_statement.py -- c14-merge: writes OPEN_SET.json (exact remaining open multisets,
from the non-author kernel's closure, cross-checked with kernel B) and the data part of
MERGED_STATEMENT.txt (MERGED_STATEMENT_data.txt), from kA_closure.json (the kernel-B
cross-check is compare_kernels.py).  Pure bookkeeping, no geometry.
Usage (from this directory): /opt/homebrew/bin/python3 make_statement.py
"""
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "kernelA"))
import xa_lib as X   # noqa: E402


def cell_str(c):
    return "(" + ",".join(str(x) for x in c) + ")"


def describe(open_ms, cells):
    """compact exact description of a set of 3-multisets of cells."""
    cells = [tuple(str(x) for x in c) for c in cells]
    S = set(tuple(sorted(tuple(str(x) for x in c) for c in ms)) for ms in open_ms)
    if not S:
        return "none"
    used = sorted(set(c for ms in S for c in ms))
    allm = set(tuple(sorted(ms)) for ms in itertools.combinations_with_replacement(used, 3))
    dist = set(tuple(sorted(ms)) for ms in itertools.combinations(used, 3))
    names = ", ".join(cell_str(c) for c in used)
    if S == allm:
        return f"ALL {len(S)} multisets of 3 cells over the {len(used)} cells {{{names}}}"
    if S == dist:
        return f"ALL {len(S)} triples of DISTINCT cells over the {len(used)} cells {{{names}}}"
    rep = sorted(set(c for ms in S for c in ms if list(ms).count(c) >= 2))
    cand = set(m for m in allm if all(c in rep for c in m if list(m).count(c) >= 2))
    if S == cand:
        return (f"ALL {len(S)} multisets of 3 cells over the {len(used)} cells {{{names}}} in which a cell "
                f"may repeat only if it is one of {{{', '.join(cell_str(c) for c in rep)}}}")
    return None


def main():
    A = json.load(open(os.path.join(HERE, "kA_closure.json")))
    orbs = X.hole_orbits()
    mkeys = X.moving_patterns()
    cst = [X.const_struct(list(r)) for r, _ in orbs]
    mst = [X.pattern_struct(k) for k in mkeys]

    def cells(st, moving):
        def labs(comp):
            b = comp[2]
            if moving:
                return [f"e{j}{j}" for j in b] + [f"e{j}{j + 1}" for j in b if j + 1 in b]
            return [str(b[0]), str(b[1]), "B"] if len(b) == 2 else ["*"]
        return [(ix, lx, iy, ly) for ix, cx in enumerate(st.cx) for lx in labs(cx)
                for iy, cy in enumerate(st.cy) for ly in labs(cy)]
    lines = []
    openset = {"constant": [], "moving": []}
    lines.append("Constant-hole orbits (C14^c), si = index of the 21 orbit representatives:")
    for r in A["constant"]:
        si = r["si"]
        st = "EXCLUDED" if not r["open_multisets"] else f"OPEN ({len(r['open_multisets'])} multisets)"
        lines.append(f"  si {si:2d} holes {orbs[si][0]} orbit size {orbs[si][1]}: {st}")
        if r["open_multisets"]:
            cl = cells(cst[si], False)
            d = describe(r["open_multisets"], cl)
            lines.append(f"      cells ({len(cl)}): " + ", ".join(cell_str(c) for c in cl))
            if d:
                lines.append("      open: " + d)
            else:
                for ms in r["open_multisets"]:
                    lines.append("      open: " + " ".join(cell_str(c) for c in ms))
            openset["constant"].append({"si": si, "holes": orbs[si][0], "orbit_size": orbs[si][1],
                                        "cells": cl, "open_multisets": r["open_multisets"]})
    lines.append("")
    lines.append("Moving-hole pattern orbits (C14^m), si = index of the 190 Lemma M orbits (key = chains; fixed holes):")
    exl = [r["si"] for r in A["moving"] if not r["open_multisets"]]
    lines.append(f"  EXCLUDED ({len(exl)}): " + ",".join(str(i) for i in exl))
    for r in A["moving"]:
        if not r["open_multisets"]:
            continue
        si = r["si"]
        cl = cells(mst[si], True)
        lines.append(f"  si {si:3d} chains {mkeys[si][0]} fixed holes {mkeys[si][1]}: OPEN ({len(r['open_multisets'])} multisets)")
        lines.append(f"      cells ({len(cl)}): " + ", ".join(cell_str(c) for c in cl))
        d = describe(r["open_multisets"], cl)
        if d:
            lines.append("      open: " + d)
        elif len(r["open_multisets"]) <= 60:
            for ms in r["open_multisets"]:
                lines.append("      open: " + " ".join(cell_str(c) for c in ms))
        else:
            lines.append("      open: explicit list in OPEN_SET.json")
        openset["moving"].append({"si": si, "chains": mkeys[si][0], "fixed_holes": mkeys[si][1],
                                  "cells": cl, "open_multisets": r["open_multisets"]})
    with open(os.path.join(HERE, "OPEN_SET.json"), "w") as fh:
        json.dump(openset, fh)
    with open(os.path.join(HERE, "MERGED_STATEMENT_data.txt"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines[:60]))
    print("... lines:", len(lines))


if __name__ == "__main__":
    main()
