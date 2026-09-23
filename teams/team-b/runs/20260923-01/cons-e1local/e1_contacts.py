"""E1 contact graph (discovery/analysis; exact rational arithmetic on the 60-digit decimal data).

Replay:  python teams/team-b/runs/20260923-01/cons-e1local/e1_contacts.py
Writes:  teams/team-b/runs/20260923-01/cons-e1local/analysis/e1_contacts.json

Conventions (same as the master verifier): square i has centre a_i=(x,y), columns
u=(c,s), v=(-s,c); vertices a+(e*u+d*v)/2 in the order
(e,d)=(-1,-1),(1,-1),(1,1),(-1,1) -> vertex index 0..3.
Faces of a square: F0 normal +u, F1 normal +v, F2 normal -u, F3 normal -v.
face gap g(owner,F,other,k) = n_F.(w_k - a_owner) - 1/2  (w_k vertex k of other square).
The pair is weakly separated by face F iff min_k g >= 0.  Pair residual (as in the
verifier) = max over the 4 axes of the two squares of the separating gap
max(min(B)-max(A), min(A)-max(B)); nonnegative = separated (touching allowed).
Wall residual of a vertex = min(x, y, L-x, L-y).

The 60-digit decimals do not satisfy c^2+s^2=1 exactly; the reported gaps are the
exact values for the decimal data, so a 'tight' gap is ~1e-58, not 0.  This is an
analysis of the numerical E1 data, not a certificate.
"""
from fractions import Fraction as F
import json, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..'))
HERE = os.path.dirname(os.path.abspath(__file__))
TIGHT = F(1, 10**40)


def load_e1():
    d = json.load(open(os.path.join(ROOT, 'archive', 'legacy_workspace', 'candidate_data.json')))
    L = F(d['L'])
    sq = [(F(s['x']), F(s['y']), F(s['cos']), F(s['sin'])) for s in d['squares']]
    return L, sq


def verts(q):
    x, y, c, s = q
    return [(x + (e * c - dd * s) / 2, y + (e * s + dd * c) / 2)
            for e, dd in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def normals(q):
    c, s = q[2], q[3]
    return [(c, s), (-s, c), (-c, -s), (s, -c)]


def analyse(L, sq):
    V = [verts(q) for q in sq]
    walls = []
    wall_min = None
    for i in range(17):
        for k, (x, y) in enumerate(V[i]):
            for name, m in (('x>=0', x), ('y>=0', y), ('x<=L', L - x), ('y<=L', L - y)):
                wall_min = m if wall_min is None else min(wall_min, m)
                if abs(m) < TIGHT:
                    walls.append({'square': i, 'vertex': k, 'wall': name, 'margin': float(m)})
    pairs = []
    pair_res = {}
    for i in range(17):
        for j in range(i + 1, 17):
            # verifier-style pair residual
            best = None
            for owner in (i, j):
                c, s = sq[owner][2:]
                for (nx, ny) in ((c, s), (-s, c)):
                    a = [nx * x + ny * y for x, y in V[i]]
                    b = [nx * x + ny * y for x, y in V[j]]
                    gap = max(min(b) - max(a), min(a) - max(b))
                    best = gap if best is None else max(best, gap)
            pair_res[(i, j)] = best
            if best > F(1, 10**6):
                continue
            faces = []
            for owner, other in ((i, j), (j, i)):
                a = sq[owner]
                for f, (nx, ny) in enumerate(normals(a)):
                    g = [nx * (w[0] - a[0]) + ny * (w[1] - a[1]) - F(1, 2) for w in V[other]]
                    mg = min(g)
                    if abs(mg) < TIGHT:
                        faces.append({'owner': owner, 'face': f, 'other': other,
                                      'tight_vertices': [k for k in range(4) if abs(g[k]) < TIGHT],
                                      'next_vertex_gap': float(sorted(g)[len([k for k in range(4) if abs(g[k]) < TIGHT])])})
            pairs.append({'pair': [i, j], 'residual': float(best), 'tight_faces': faces})
    return walls, pairs, wall_min, pair_res


def main():
    L, sq = load_e1()
    walls, pairs, wall_min, pair_res = analyse(L, sq)
    loose = sorted(((float(v), k) for k, v in pair_res.items() if v > F(1, 10**6)))[:12]
    angles = {}
    import math
    for i, q in enumerate(sq):
        angles[i] = math.degrees(math.atan2(float(q[3]), float(q[2])))
    out = {'source': 'archive/legacy_workspace/candidate_data.json', 'L': float(L),
           'angles_deg': angles,
           'tight_wall_vertices': walls, 'tight_pairs': pairs,
           'min_wall_margin': float(wall_min),
           'smallest_nontight_pair_residuals': [[k[0], k[1], v] for v, k in loose],
           'tight_threshold': '1e-40 on exact values of decimal data'}
    os.makedirs(os.path.join(HERE, 'analysis'), exist_ok=True)
    with open(os.path.join(HERE, 'analysis', 'e1_contacts.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(out, fh, indent=1)
    # human summary
    print('L =', float(L))
    for i in range(17):
        print('sq%2d  x=%.6f y=%.6f angle=%.4f deg' % (i, float(sq[i][0]), float(sq[i][1]), angles[i]))
    print('tight wall vertices:', len(walls))
    wsum = {}
    for w in walls:
        wsum.setdefault(w['square'], []).append('%s v%d' % (w['wall'], w['vertex']))
    for i in sorted(wsum):
        print('  sq%d: %s' % (i, ', '.join(wsum[i])))
    print('tight pairs:', len(pairs))
    for p in pairs:
        desc = '; '.join('F%d(sq%d) <- sq%d v%s' % (f['face'], f['owner'], f['other'], f['tight_vertices'])
                         for f in p['tight_faces'])
        print('  %s res=%.2e : %s' % (p['pair'], p['residual'], desc))
    print('smallest non-tight pair residuals:', [(k, '%.4g' % v) for v, k in loose[:8]])


if __name__ == '__main__':
    main()
