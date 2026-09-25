"""Exact finite controls only; the universal proof is ALIGNMENT_RIGIDITY.tex.

No imports of producer/auditor kernels, no network, no numerical solver.
Usage: python check_alignment.py OUTPUT.json
"""
import json
import sys
from fractions import Fraction as F
from itertools import combinations


def det(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def length2(a, b):
    return sum((x-y)**2 for x, y in zip(a, b))


def cot(a, b, v):
    return sum((x-z)*(y-z) for x, y, z in zip(a, b, v))/abs(det(a, b, v))


def qvalue(p, t):
    correction = sum(max(F(0), length2(p[a], p[b])-2)*cot(p[a], p[b], p[c])/4
                     for a, b, c in [t, (t[1], t[2], t[0]), (t[2], t[0], t[1])])
    return abs(det(*(p[v] for v in t)))/2-correction


def axis_packing(p):
    assert all(max(abs(x[0]-y[0]), abs(x[1]-y[1])) >= 1
               for x, y in combinations(p, 2))


def point(x, y):
    return F(x), F(y)


def run():
    examples = []
    for u in [F(0), F(1, 4), F(1, 2), F(3, 4), F(1)]:
        p = [point(0, 0), point(1, 0), (u, F(1))]
        axis_packing(p)
        assert qvalue(p, (0, 1, 2)) == F(1, 2)
        examples.append(str(u))
    # Alignment alone does not force zero excess.
    aligned = [point(0, 0), point(1, 0), point(0, 2)]
    axis_packing(aligned)
    assert qvalue(aligned, (0, 1, 2)) == F(3, 4)
    # Mixed orientation legal control: all pair distances >=2 >sqrt2,
    # so the closed circumscribed disks have disjoint interiors.
    mixed = [point(0, 0), point(2, 0), point(0, 2)]
    assert F(3, 5)**2 + F(4, 5)**2 == 1
    assert all(length2(a, b) >= 4 for a, b in combinations(mixed, 2))
    assert qvalue(mixed, (0, 1, 2)) == 1

    # Six actual axis squares: arbitrary-size residual connectivity is false.
    # Labels L,D,B,C,A,R; all six are boundary centres, including collinear ones.
    p = [point(-3, '-3/20'), point(-1, '-1/10'), point(0, 0),
         point(1, 0), point(2, '1/10'), point(4, '3/20')]
    axis_packing(p)
    shifted = [(x+F(7, 2), y+F(13, 20)) for x, y in p]
    assert all(F(1, 2) <= z <= F(15, 2) for a in shifted for z in a)
    cycle = [0, 1, 3, 5, 4, 2]
    assert all(det(p[cycle[i]], p[cycle[(i+1) % 6]], v) >= 0
               for i in range(6) for v in p)
    triangles = [(0, 1, 2), (2, 1, 3), (2, 3, 4), (3, 5, 4)]
    assert all(det(*(p[i] for i in t)) > 0 for t in triangles)
    for t in triangles:
        for k in set(range(6))-set(t):
            rows = [(p[i][0]-p[k][0], p[i][1]-p[k][1], length2(p[i], p[k])) for i in t]
            a, b, c = rows
            incircle = (a[0]*(b[1]*c[2]-b[2]*c[1])
                        -a[1]*(b[0]*c[2]-b[2]*c[0])
                        +a[2]*(b[0]*c[1]-b[1]*c[0]))
            assert incircle <= 0
    hullarea = abs(sum(p[a][0]*p[b][1]-p[a][1]*p[b][0]
                       for a, b in zip(cycle, cycle[1:]+cycle[:1])))/2
    assert sum(det(*(p[i] for i in t))/2 for t in triangles) == hullarea
    # Verify disjoint interiors using a separating edge of each triangle pair.
    for ta, tb in combinations(triangles, 2):
        assert any(all(det(p[a], p[b], p[k]) <= 0 for k in other)
                   for t, other in [(ta, tb), (tb, ta)]
                   for a, b in zip(t, t[1:]+t[:1]))
    boundary = {frozenset((a, b)) for a, b in zip(cycle, cycle[1:]+cycle[:1])}
    incident = {}
    for t in triangles:
        for a, b, c in [t, (t[1], t[2], t[0]), (t[2], t[0], t[1])]:
            incident.setdefault(frozenset((a, b)), []).append((t, c))
    assert len(triangles) == 2*len(p)-len(cycle)-2
    selected = set()
    delcot = {}
    for edge, incidences in incident.items():
        a, b = sorted(edge)
        assert len(incidences) == (1 if edge in boundary else 2)
        if edge not in boundary:
            total = sum(cot(p[a], p[b], p[c]) for t, c in incidences)
            assert total >= 0
            delcot[str((a, b))] = str(total)
        else:
            t, c = incidences[0]
            if length2(p[a], p[b]) > 2 and max(length2(p[a], p[c]), length2(p[b], p[c])) <= 2:
                if abs(det(*(p[i] for i in t)))/2 < F(1, 2):
                    selected.add(t)
    assert selected == {triangles[1], triangles[2]}
    remaining = [t for t in triangles if t not in selected]
    assert set(remaining[0]).isdisjoint(remaining[1])
    assert {frozenset(t) for t in remaining} == {frozenset((0, 1, 2)), frozenset((3, 4, 5))}
    assert all(qvalue(p, t) >= F(1, 2) for t in triangles)
    return {'equality_controls_u': examples, 'aligned_positive_excess': '1/4',
            'mixed_positive_excess': '1/2',
            'unrestricted_residual_connectivity_counterexample': {
                'n': 6, 'container_side': '8', 'hull_area': str(hullarea),
                'selected': sorted(selected), 'remaining': remaining,
                'local_delaunay_cot_sums': delcot,
                'scope': 'Does not refute connectivity under the 17-square near-U hypotheses.'},
            'status': 'ALL_PASS', 'universal_proof': False}


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: check_alignment.py OUTPUT.json')
    output = run()
    with open(sys.argv[1], 'w') as f:
        json.dump(output, f, indent=2)
        f.write('\n')
    print(json.dumps(output, indent=2))
