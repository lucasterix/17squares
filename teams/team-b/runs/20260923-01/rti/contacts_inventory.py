"""contacts_inventory.py -- exact contact inventory of E1 (and E1p, E1pp) in K (worker rti).

Replay (repository root; Python 3.12 stdlib; never -O):
    python teams/team-b/runs/20260923-01/rti/contacts_inventory.py
Last line: CONTACT INVENTORY: DONE

Purpose (rev-4 notes): document this worker's contact count (kfield.py printed "24 pairs in
contact") with its indexing, data and contact definition, so that the neutral reconciliation
(e1-contacts, run 20260923-02) can compare it with the 22 pairs of the local numerical report.
This file does NOT assert an active set of E1 for use in other proofs.

Indexing: squares 0..16 in the order of archive/legacy_workspace/candidate_data.json 'squares'
(kfield.compare_with_60digit zips the two lists in this order; deviation < 5e-60).
Data: the exact E1 in K = Q[t]/(P_t) at L = U (kfield.e1_exact), plus the exact flexes E1p, E1pp.
Definitions (all decided exactly in K):
  * ZM ("zero-margin pair", kfield.py's count): the FIRST separating edge line found in kfield's
    fixed enumeration order has an exact zero vertex margin.  This is the definition behind "24".
  * ZA ("zero-margin on some separating edge line"): SOME separating edge line of one of the two
    squares has an exact zero vertex margin.
  * CI ("closed-intersection contact"): the closed squares intersect (share at least one point).
    For a separating edge line l of square a, a and b meet only on l, and a meets l in its edge
    segment, b in its zero-margin vertices (one vertex or one edge); CI holds iff the tangential
    intervals intersect.  Type: 'point' (a single common point) or 'segment' (positive length).
  CI implies ZM and ZA (any common point p has margin 0 on every separating line; p is a convex
  combination of vertices of b with margins >= 0, so one of them has margin 0).  The converse can
  fail (a vertex on the extension of an edge line); such pairs are flagged 'ZM-but-not-CI'.
  * walls: exact zero vertex coordinates x = 0, y = 0, x = L, y = L per square.
No statement here concerns stressed constraints; multipliers of the first-order certificates are
listed from fo_hier.py's output in RTI.tex (Section (C)).
"""
import os
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kfield  # noqa: E402
from e1_local import bases  # noqa: E402

HALF = Fr(1, 2)


def verts(q):
    return kfield.verts(q)


def normals(q):
    cx, cy, c, s = q
    # (name, outward normal, tangent) in kfield's enumeration order
    return [('u', (c, s), (-s, c)), ('v', (-s, c), (c, s)), ('-u', (-c, -s), (s, -c)),
            ('-v', (s, -c), (-c, -s))]


def pair_info(SQ, i, j):
    V = {i: verts(SQ[i]), j: verts(SQ[j])}
    first = None
    za = False
    ci = None
    for a, b in ((i, j), (j, i)):
        cx, cy, c, s = SQ[a]
        for nm, N, Tg in normals(SQ[a]):
            m = [N[0] * (px - cx) + N[1] * (py - cy) - HALF for (px, py) in V[b]]
            sg = [x.sign() for x in m]
            if min(sg) < 0:
                continue
            if first is None:
                first = (a, nm, min(sg) == 0)
            if min(sg) == 0:
                za = True
                ts = [Tg[0] * (px - cx) + Tg[1] * (py - cy) for (px, py), g in zip(V[b], sg) if g == 0]
                tmin = min(ts, key=lambda x: float(x))
                tmax = max(ts, key=lambda x: float(x))
                for x in ts:          # exact min/max
                    if (x - tmin).sign() < 0:
                        tmin = x
                    if (x - tmax).sign() > 0:
                        tmax = x
                lo = tmin if (tmin + HALF).sign() > 0 else kfield.K.const(-HALF)
                hi = tmax if (HALF - tmax).sign() > 0 else kfield.K.const(HALF)
                d = (hi - lo).sign()
                if d >= 0:
                    kind = 'segment' if d > 0 else 'point'
                    ci = (a, nm, kind, [b])
    assert first is not None, f'pair {i},{j} not separated'
    return {'ZM': first[2], 'ZA': za, 'CI': ci is not None,
            'type': ci[2] if ci else None, 'line': f'{ci[1]}-edge({ci[0]})' if ci else None}


def walls(L, SQ, i):
    out = []
    for k, (x, y) in enumerate(verts(SQ[i])):
        for lab, g in (('x=0', x), ('y=0', y), ('x=L', L - x), ('y=L', L - y)):
            sg = g.sign()
            assert sg >= 0
            if sg == 0:
                out.append(f'v{k}:{lab}')
    return out


def main():
    t0 = time.time()
    for name in ('E1', 'E1p', 'E1pp'):
        L, SQ = bases()[name]
        zm, za, ci, flag = [], [], [], []
        types = {}
        for i in range(17):
            for j in range(i + 1, 17):
                r = pair_info(SQ, i, j)
                if r['ZM']:
                    zm.append((i, j))
                if r['ZA']:
                    za.append((i, j))
                if r['CI']:
                    ci.append((i, j))
                    types[(i, j)] = (r['type'], r['line'])
                if r['ZM'] and not r['CI']:
                    flag.append((i, j))
        print(f'== {name} (exact, L = U): ZM {len(zm)} pairs, ZA {len(za)} pairs, CI {len(ci)} pairs, '
              f'ZM-but-not-CI {len(flag)}')
        print('   CI pairs (0-based candidate_data.json indices; type; separating line):')
        for p in ci:
            print(f'     {p}: {types[p][0]:7s} {types[p][1]}')
        if flag:
            print('   ZM-but-not-CI (vertex on an edge-line extension, no common point):', flag)
        extra = [p for p in za if p not in ci]
        if extra:
            print('   ZA-but-not-CI:', extra)
        nw = 0
        ws = {}
        for i in range(17):
            w = walls(L, SQ, i)
            nw += len(w)
            if w:
                ws[i] = w
        print(f'   wall zeros: {nw} (vertex, wall) incidences; by square: '
              + '; '.join(f'{i}: {",".join(w)}' for i, w in ws.items()))
    print(f'time {time.time() - t0:.1f} s')
    print('CONTACT INVENTORY: DONE')


if __name__ == '__main__':
    main()
