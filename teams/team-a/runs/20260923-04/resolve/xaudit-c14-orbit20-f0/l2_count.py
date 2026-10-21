"""l2_count.py -- independent EXACT recount of item L2 of TEAM-A-R04-C14O20-LOST.

Resolver xaudit-c14-orbit20-f0 (Team A run 20260923-04).  Own code; imports nothing from the
producer (c14-orbit20) or the auditor (xaudit-c14-orbit20).  Fractions only; floats are used
ONLY to print margins for reading.

For each of the eight coupled const-0 witnesses of orbit si=20 (hole cells (1,1),(2,2)):
  (a) parse centres_abs and DETERMINE its layout from the data: the 4 T coordinates, then the
      14 occupied cells in sorted key order "kl" (k = column, l = row), each as (x, y).
      Check: every core centre lies in its (Fix) box
          x in [k s + s/2, k s + d + s/2],  y in [l s + s/2, l s + d + s/2]
      (Fix: p_kl in [ks, ks+d], q_kl in [ls, ls+d], core centre = (p + s/2, q + s/2)).
      The alternative reading (14 x's, then 14 y's) is tested and must FAIL.
  (b) for all 91 unordered pairs of A squares (centre = core centre), compute exactly
          g = max(|dx| + |dy|/64, |dy| + |dx|/64) - 1
      Lemma S1 (necessary for two A squares, tilts <= 1/64) is g >= 0; "S1 fails" means g < 0.
      Count g < 0 and g <= 0 separately and report min |g| (so strict/non-strict is settled).
  (c) the pair 12-21 (the aa:12:21 disjunction used in TEAM-A-R04-C14O20-KILL) is violated.
  (d) the two mapped witnesses are exact dihedral images of their stated sources (the S1 count
      is invariant under the dihedral group of [0,V]^2), as an internal consistency check.
Usage: python3 l2_count.py WITNESS_DIR
Expected final line: L2 RECOUNT DONE
"""
import itertools
import json
import os
import sys
from fractions import Fraction as Q

V = Q(11689, 2500)
S = Q(3937, 4000)
D = V - 4 * S
assert D == Q(3693, 5000)
E = Q(1, 64)
HOLES = {(1, 1), (2, 2)}
OCC = sorted(f"{k}{l}" for k in range(4) for l in range(4) if (k, l) not in HOLES)
assert len(OCC) == 14

FILES = ["w20_H1H1_mm_coupled_mapD.json", "w20_H1H1_mp_coupled.json",
         "w20_H1H1_pm_coupled.json", "w20_H1H1_pp_coupled.json",
         "w20_H2H2_mm_coupled.json", "w20_H2H2_mp_coupled_mapH.json",
         "w20_H2H2_pm_coupled.json", "w20_H2H2_pp_coupled.json"]


def in_fix(key, x, y):
    k, l = int(key[0]), int(key[1])
    return (k * S + S / 2 <= x <= k * S + D + S / 2) and (l * S + S / 2 <= y <= l * S + D + S / 2)


def read(path):
    w = json.load(open(path))
    assert w["si"] == 20 and w["coupled"] is True
    Z = [Q(t) for t in w["centres_abs"]]
    assert len(Z) == 4 + 28, len(Z)
    inter = {key: (Z[4 + 2 * i], Z[5 + 2 * i]) for i, key in enumerate(OCC)}
    alt = {key: (Z[4 + i], Z[18 + i]) for i, key in enumerate(OCC)}
    ok_inter = all(in_fix(k, *inter[k]) for k in OCC)
    ok_alt = all(in_fix(k, *alt[k]) for k in OCC)
    assert ok_inter and not ok_alt, ("layout", ok_inter, ok_alt)
    return w, Z[:4], inter


def g(c1, c2):
    dx, dy = abs(c1[0] - c2[0]), abs(c1[1] - c2[1])
    return max(dx + dy * E, dy + dx * E) - 1


DIH = {  # the 8 isometries of [0,V]^2, acting on points
    "id": lambda x, y: (x, y), "r90": lambda x, y: (V - y, x), "r180": lambda x, y: (V - x, V - y),
    "r270": lambda x, y: (y, V - x), "fx": lambda x, y: (V - x, y), "fy": lambda x, y: (x, V - y),
    "diag": lambda x, y: (y, x), "anti": lambda x, y: (V - y, V - x)}


def main(wd):
    data = {}
    for f in FILES:
        data[f] = read(os.path.join(wd, f))
    print("layout: T0x,T0y,T1x,T1y then 14 sorted cells (x,y) -- Fix boxes hold; x...x,y...y reading fails")
    counts = {}
    for f in FILES:
        w, T, C = data[f]
        gs = {(a, b): g(C[a], C[b]) for a, b in itertools.combinations(OCC, 2)}
        assert len(gs) == 91
        neg = sorted(p for p, v in gs.items() if v < 0)
        nonpos = [p for p, v in gs.items() if v <= 0]
        mn = min(abs(v) for v in gs.values())
        assert mn > 0 and len(neg) == len(nonpos)
        counts[f] = len(neg)
        lab = f[4:13]
        print(f"{lab:10s} S1-violating pairs = {len(neg):2d}   min|g| over 91 pairs = {float(mn):.3e}"
              f"   12-21 violated: {gs[('12', '21')] < 0} (g = {float(gs[('12', '21')]):+.5f})"
              f"   00-01: g = {float(gs[('00', '01')]):+.5f}")
        print("           " + " ".join(f"{a}-{b}:{float(gs[(a, b)]):+.5f}" for a, b in neg))
        near = sorted(p for p, v in gs.items() if 0 < v < Q(1, 1000))
        print("           satisfied pairs with 0 < g < 1/1000 (not counted): "
              + (" ".join(f"{a}-{b}:{float(gs[(a, b)]):+.2e}" for a, b in near) or "none"))
        smallest = min(neg, key=lambda p: -gs[p])
        print(f"           smallest violation {smallest[0]}-{smallest[1]}: g = {gs[smallest]} (exact)")
    # (d) mapped witnesses are exact dihedral images of their sources
    for f in FILES:
        w, T, C = data[f]
        if "mapped_from" not in w:
            continue
        src = os.path.basename(w["mapped_from"])
        ws, Ts, Cs = data[src]
        hits = []
        for name, phi in DIH.items():
            img = sorted(phi(*Cs[k]) for k in OCC)
            if img == sorted(C[k] for k in OCC):
                hits.append(name)
        assert hits, ("no dihedral map", f)
        print(f"{f[4:13]} = exact image of {src[4:13]} under {hits}; counts {counts[f]} = {counts[src]}")
        assert counts[f] == counts[src]
    tab = {f[4:13]: counts[f] for f in FILES}
    print("COUNTS", tab)
    h1 = [counts[f] for f in FILES if "H1H1" in f]
    print("statement '14 pairs per H1H1 witness':", all(c == 14 for c in h1))
    print("statement '14 pairs at each of the 8 witnesses':", all(c == 14 for c in counts.values()))
    print("range over the 8:", min(counts.values()), "-", max(counts.values()))
    print("L2 RECOUNT DONE")


if __name__ == "__main__":
    main(sys.argv[1])
