"""witness_map.py -- map an exact si 20 witness file by the symmetry D:(x,y)->(y,x) or
H:(x,y)->(V-x,V-y) (exact Fractions; labels, signs, core keys and centres are mapped; the
recorded options are dropped, witness_check.py then re-finds a satisfied option exactly).
Usage: python3 witness_map.py IN MAP(D|H) OUT"""
import json, sys
from fractions import Fraction as Q
V = Q(11689, 2500)
w = json.load(open(sys.argv[1])); mp = sys.argv[2]
keys = sorted(["00", "01", "02", "03", "10", "12", "13", "20", "21", "23", "30", "31", "32", "33"])
assert w["si"] == 20
N = len(w["cells"])
Z = [Q(x) for x in w["centres_abs"]]
def lab(l):
    return {"1": "2", "2": "1", "B": "B"}[l] if mp == "H" else l
def pt(x, y):
    return (y, x) if mp == "D" else (V - x, V - y)
def key(k):
    a, b = int(k[0]), int(k[1])
    return f"{b}{a}" if mp == "D" else f"{3 - a}{3 - b}"
cells = []
for c in w["cells"]:
    ix, lx, iy, ly = c[0], lab(c[1]), c[2], lab(c[3])
    cells.append(f"{iy}{ly}{ix}{lx}" if mp == "D" else f"{ix}{lx}{iy}{ly}")
signs = [-g for g in w["signs"]] if mp == "D" else list(w["signs"])
newZ = []
for i in range(N):
    newZ += list(pt(Z[2 * i], Z[2 * i + 1]))
if w["coupled"]:
    cz = {}
    for q, k in enumerate(keys):
        cz[key(k)] = pt(Z[2 * N + 2 * q], Z[2 * N + 2 * q + 1])
    for k in keys:
        newZ += list(cz[k])
out = {"si": 20, "cells": cells, "signs": signs, "m": w["m"], "coupled": w["coupled"],
       "centres_abs": [str(x) for x in newZ], "mapped_from": sys.argv[1], "map": mp}
json.dump(out, open(sys.argv[3], "w"), indent=0)
print("mapped", sys.argv[1], mp, "->", sys.argv[3], cells, signs)
