"""kc_witness.py -- check the exact R14 ^ X14 relaxation witnesses of shard const-0
(teams/team-a/runs/20260923-01/c14-shards/const-0/witness/*.json) against MY rows.

A coupled witness gives exact tilts m (point boxes), signs, cells, and 2N + 28 coordinates:
T centres, then the 14 core centres in string-sorted key order.  I check, exactly:
  - the T centres lie in the T box (B1-B3) and the core centres in their W14 core boxes;
  - EVERY ch row whose hypotheses hold (all ordered core pairs, both axes) is satisfied;
  - EVERY disjunction (tc for each T square and core, pk at each valid end, tt) has an option all of
    whose rows (with lc/hc where offered) hold; I search the option myself;
  - informational: whether the producer's listed option (if any) satisfies my rows.
A decoupled witness (4 coordinates) is checked with kernel A's decoupled rows.
These witnesses are RELAXATION points, not packings.  Prints KC_WITNESS PASS/FAIL.
"""
import glob
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_lib as X          # noqa: E402
import kc_coupled as KC     # noqa: E402

WDIR = os.path.normpath(os.path.join(HERE, "..", "..", "20260923-01", "c14-shards", "const-0", "witness"))


def parse_cell(c):
    """'0101' -> (0,'1',0,'1');  '0e000e11' -> (0,'e00',0,'e11') (moving e-labels)."""
    i = 1
    lx = c[i:i + 3] if c[i] == "e" else c[i]
    i += len(lx)
    iy = int(c[i])
    ly = c[i + 1:]
    return (int(c[0]), lx, iy, ly)


def row_value(inst, name, z):
    """(lhs - rhs) of the row at the point z (exact coefficients required)."""
    coef, rhi = inst.row(name)
    tot = Fr(0)
    for j, c in coef.items():
        if c[0] != c[1]:
            raise AssertionError("non-degenerate coefficient at a point tilt")
        tot += c[0] * (z[j] - inst.zeta[j])
    return tot - rhi


def all_ch_rows(inst):
    out = []
    for ax in ("x", "y"):
        for a in inst.keys:
            for b in inst.keys:
                if a == b:
                    continue
                try:
                    inst.row(f"ch:{ax}:{a}:{b}")
                    out.append(f"ch:{ax}:{a}:{b}")
                except AssertionError:
                    pass
    return out


def disjunctions(inst):
    dn = []
    for q in range(inst.N):
        dn += [f"tc:{q}:{k}" for k in sorted(inst.st.cores)]
        dn += [f"pk:{q}:{sd}" for sd in "LRBT" if inst.end(q, sd) is not None]
    dn += [f"tt:{i}:{j}" for i in range(inst.N) for j in range(i + 1, inst.N)]
    return dn


def check_witness(path, fails, rep):
    w = json.load(open(path))
    name = os.path.relpath(path, os.path.join(HERE, ".."))
    if "cells" in w:                                   # const-0 format
        cells = [parse_cell(c) for c in w["cells"]]
        z = [Fr(c) for c in w["centres_abs"]]
    else:                                              # round-2 format (regions, centres, mode)
        cells = [tuple(r) if len(r) == 4 else (r[0], "*", r[1], "*") for r in w["regions"]]
        z = [Fr(c) for c in w["centres"]]
        w["coupled"] = (w.get("mode") == "coupled")
        w["options"] = {k: (v[0] if isinstance(v, list) else v) for k, v in w.get("options", {}).items()}
    signs = w["signs"]
    ms = [Fr(m) for m in w["m"]]
    moving = str(w.get("job", "")).startswith("m") or any(str(c[1]).startswith("e") or str(c[3]).startswith("e")
                                                          for c in cells)
    if moving:
        st = [X.pattern_struct(k) for k in X.moving_patterns()][w["si"]]
    else:
        st = [X.const_struct(list(r)) for r, _ in X.hole_orbits()][w["si"]]
    boxes = [[m, m] for m in ms]
    if w.get("coupled"):
        inst = KC.CInst(st, cells, boxes, signs)
    else:
        inst = X.Inst(st, cells, boxes, signs)
    r = {"coupled": bool(w.get("coupled")), "nvar": len(z)}
    nv = len(inst.lo)
    if len(z) != nv:
        fails.append((name, "coordinate count", len(z), nv))
        return
    if inst.empty or any(not (inst.lo[j] <= z[j] <= inst.hi[j]) for j in range(nv)):
        bad = [j for j in range(nv) if not (inst.lo[j] <= z[j] <= inst.hi[j])]
        fails.append((name, "point outside the box", bad[:6]))
        return
    minsl = None
    if w.get("coupled"):
        chs = all_ch_rows(inst)
        r["ch_rows"] = len(chs)
        for c in chs:
            v = row_value(inst, c, z)
            if v > 0:
                fails.append((name, "ch row violated", c, float(v)))
            minsl = -v if minsl is None else min(minsl, -v)
        cov = {f"{q}{sd}": inst.covering(q, sd) for q in range(inst.N) for sd in "LRBT"
               if inst.end(q, sd) is not None}
        r["linked_ends"] = {k: v for k, v in cov.items() if v is not None}
    dn = disjunctions(inst)
    r["disjunctions"] = len(dn)
    listed = w.get("options", {})
    agree, differ, listed_bad = 0, 0, []
    linked_used = 0
    for d in dn:
        opts = inst.options(d)
        best = None
        for on, rows in opts.items():
            vals = [row_value(inst, rr, z) for rr in rows]
            if all(v <= 0 for v in vals):
                sl = min(-v for v in vals) if vals else None
                if best is None or (sl is not None and (best[1] is None or sl > best[1])):
                    best = (on, sl)
        if best is None:
            fails.append((name, "no option holds", d))
            continue
        if best[1] is not None:
            minsl = best[1] if minsl is None else min(minsl, best[1])
        if d in listed:
            on = listed[d]
            if on in opts and all(row_value(inst, rr, z) <= 0 for rr in opts[on]):
                agree += 1
                if any(rr.endswith(":lc") or rr.endswith(":hc") for rr in opts[on]):
                    linked_used += 1
            else:
                differ += 1
                listed_bad.append(d)
    r.update({"listed_options_satisfy_my_rows": agree, "listed_options_failing_my_rows": listed_bad,
              "listed_options_with_linked_rows": linked_used,
              "min_slack_of_best_options": None if minsl is None else float(minsl)})
    if listed_bad:
        # not a failure of the witness (another option may hold), but a disagreement to report
        r["NOTE"] = "a listed option fails one of my rows"
    rep[name] = r


def main():
    fails, rep = [], {}
    files = sorted(glob.glob(os.path.join(WDIR, "*.json")))
    # round-2 shard witnesses (read as data; checked with MY rows)
    files += sorted(glob.glob(os.path.join(HERE, "..", "c14r2-shards", "*", "witness", "*.json")))
    for f in files:
        check_witness(f, fails, rep)
    json.dump({"witness_dir": os.path.relpath(WDIR, HERE), "report": rep, "fails": fails},
              open(os.path.join(HERE, "kc_witness.json"), "w"), indent=1, default=str)
    for k, v in rep.items():
        print(k, {kk: vv for kk, vv in v.items() if kk != "linked_ends"})
        if v.get("linked_ends"):
            print("   linked ends:", v["linked_ends"])
    print(f"{len(files)} witness files")
    print("KC_WITNESS PASS" if not fails and len(rep) == len(files) else f"KC_WITNESS FAIL {fails[:5]}")


if __name__ == "__main__":
    main()
