"""First-order classes of chart B (32 classes covering the 128 raw branches), representative row order taken
from a1's moduli_B.json, members aligned position-wise by EXACT gradient, and entrywise-max Hessian bounds
per position (over all raw branches of the class).  Producer-side helper."""
import json
from fractions import Fraction
from a2common import *

ch = CH.chart_def("B")
VAR = ch["var"]; VIDX = {v: k for k, v in enumerate(VAR)}; n = len(VAR)
VNAME = {vname(v): k for k, v in enumerate(VAR)}
SPEC = {}
raw = []
for sel, rows in CH.selections(ch):
    raw.append([CH.spec_str(s) for s in rows])
    for s in rows:
        SPEC[CH.spec_str(s)] = s
GR = {}
for sid, s in SPEC.items():
    g, dL = CH.row_grad(s)
    GR[sid] = ({VIDX[kk]: v for kk, v in g.items()}, dL)


def sig(sid):
    g, dL = GR[sid]
    return (dL,) + tuple(sorted((k, str(v.p)) for k, v in g.items()))


def align(rep, mem):
    pool = {}
    for sid in mem:
        pool.setdefault(sig(sid), []).append(sid)
    out = []
    for sid in rep:
        out.append(pool[sig(sid)].pop())
    assert all(len(v) == 0 for v in pool.values())
    return out


def build(hess_path="hess_bounds.json"):
    HB = json.load(open(hess_path))
    MOD = json.load(open(A1 + "/moduli_B.json"))
    classes = []
    covered = []
    for br in MOD["branches"]:
        rep = br["rows"]
        key = sorted(sig(s) for s in rep)
        mem = [bi for bi, rows in enumerate(raw) if sorted(sig(s) for s in rows) == key]
        al = [align(rep, raw[bi]) for bi in mem]
        Hpos = []
        for p in range(len(rep)):
            ent = {}
            for a in al:
                for va, vb, bd in HB["rows"][a[p]]["entries"]:
                    ia, ib = VNAME[va], VNAME[vb]
                    key2 = (min(ia, ib), max(ia, ib))
                    b = Fraction(bd)
                    if key2 not in ent or b > ent[key2]:
                        ent[key2] = b
            Hpos.append(ent)
        classes.append(dict(rep=rep, members=mem, aligned=al, Hpos=Hpos, modK=br["K"], modC=br["C"]))
        covered += mem
    assert sorted(covered) == list(range(128)), "class cover"
    return HB, classes
