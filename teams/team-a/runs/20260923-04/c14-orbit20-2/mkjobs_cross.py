"""mkjobs_cross.py -- NEW (c14-orbit20-2): the cross-pair jobs of si 20 (cells distinct, among the 8
non-(B,B) cells), grouped into orbits of the symmetry group {id, D, H, DH} acting on (cell, sign)
pairs.  One representative per orbit is computed; the other members are derived by checked renaming
(o20_symm.py) and verified from scratch.  Output: jobs_cross.json (representatives, the two pairs
expected to stay feasible, (0101,0202) and (010B,020B), last)."""
import itertools
import json
cells = ["0101", "0102", "010B", "0201", "0202", "020B", "0B01", "0B02"]
SW = {"1": "2", "2": "1", "B": "B"}


def D(c, s):
    return ("0" + c[3] + "0" + c[1], -s)


def H(c, s):
    return ("0" + SW[c[1]] + "0" + SW[c[3]], s)


def canon(job):
    return tuple(sorted(job))


def image(g, job):
    out = []
    for c, s in job:
        if g in ("H", "DH"):
            c, s = H(c, s)
        if g in ("D", "DH"):
            c, s = D(c, s)
        out.append((c, s))
    return out


def name(job):
    return "X_" + "-".join(c for c, s in job) + "_" + "".join("p" if s > 0 else "m" for c, s in job)


jobs = set(canon([(a, sa), (b, sb)]) for a, b in itertools.combinations(cells, 2) for sa in (1, -1) for sb in (1, -1))
seen = set()
orbits = []
for j in sorted(jobs, key=lambda j: (j[0][0] != "0101", j)):
    if j in seen:
        continue
    members = {}
    for g in ("id", "D", "H", "DH"):
        im = image(g, j)
        key = canon(im)
        if key not in members:
            members[key] = (g, im)
    seen |= set(members)
    orbits.append({"rep": {"name": name(j), "cells": [c for c, s in j], "signs": [s for c, s in j]},
                   "members": [{"name": name(k), "cells": [c for c, s in k], "signs": [s for c, s in k], "from_rep_by": g,
                                "rep_order": [c for c, s in im]} for k, (g, im) in members.items() if g != "id"]})
late = lambda o: set(o["rep"]["cells"]) in ({"0101", "0202"}, {"010B", "020B"})
orbits.sort(key=late)
json.dump(orbits, open("jobs_cross.json", "w"), indent=1)
print(len(jobs), "cross jobs,", len(orbits), "orbits;", sum(1 for o in orbits if not late(o)), "orbits outside (0101,0202),(010B,020B)")
