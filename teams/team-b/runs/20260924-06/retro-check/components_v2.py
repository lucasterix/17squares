"""retro-check addendum v2: exact check of PROPOSAL_NEXT_v1 facts M2 (read-only; writes components_result_v2.json).

Inputs (git read-only): W = 1a66aa9b:research/master/joint-model-20260924/WITNESS_SIMPLE.json,
E1V = HEAD:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json. Exact rationals throughout.
Short-neighbour graph: |c_i - c_j|^2 < 5/4. Closed unit squares, interiors disjoint iff some edge normal of either
square separates the projections weakly (separating axis theorem; boundary contact allowed). Containment: all four
vertices in [0, L]^2.
usage: python components_v2.py
"""
import json
import os
import subprocess
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))


def load(spec):
    d = json.loads(subprocess.run(['git', '-C', ROOT, 'show', spec], capture_output=True, check=True).stdout)
    sq = [(F(s['x']), F(s['y']), F(s['cos']), F(s['sin'])) for s in d['squares']]
    for (_, _, c, s) in sq:
        assert c * c + s * s == 1
    return F(d['L']), sq


def verts(q):
    x, y, c, s = q
    h = F(1, 2)
    return [(x + a * c - b * s, y + a * s + b * c) for a, b in ((h, h), (-h, h), (-h, -h), (h, -h))]


def disjoint(p, q):
    vp, vq = verts(p), verts(q)
    for (_, _, c, s) in (p, q):
        for ax in ((c, s), (-s, c)):
            a = [ax[0] * u + ax[1] * v for u, v in vp]
            b = [ax[0] * u + ax[1] * v for u, v in vq]
            if max(a) <= min(b) or max(b) <= min(a):
                return True
    return False


def comps(sq):
    n = len(sq)
    adj = {i: set() for i in range(n)}
    edges = []
    for i in range(n):
        for j in range(i + 1, n):
            if (sq[i][0] - sq[j][0]) ** 2 + (sq[i][1] - sq[j][1]) ** 2 < F(5, 4):
                adj[i].add(j); adj[j].add(i); edges.append((i, j))
    seen, out = set(), []
    for i in range(n):
        if i in seen:
            continue
        st, c = [i], []
        seen.add(i)
        while st:
            k = st.pop(); c.append(k)
            for m in adj[k]:
                if m not in seen:
                    seen.add(m); st.append(m)
        out.append(sorted(c))
    return edges, out


res = {}
for name, spec in (('W', '1a66aa9b:research/master/joint-model-20260924/WITNESS_SIMPLE.json'),
                   ('E1V', 'HEAD:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json')):
    L, sq = load(spec)
    edges, cs = comps(sq)
    cid = {i: k for k, c in enumerate(cs) for i in c}
    overl = [(i, j) for i in range(len(sq)) for j in range(i + 1, len(sq)) if not disjoint(sq[i], sq[j])]
    contained = all(0 <= u <= L and 0 <= v <= L for q in sq for u, v in verts(q))
    res[name] = {'L': str(L), 'n': len(sq), 'short_edges': edges, 'n_short_edges': len(edges), 'components': cs,
                 'overlapping_pairs': overl, 'overlaps_all_inter_component': all(cid[i] != cid[j] for i, j in overl),
                 'all_contained': contained}
res['same_edges'] = res['W']['short_edges'] == res['E1V']['short_edges']
res['same_components'] = res['W']['components'] == res['E1V']['components']
with open(os.path.join(HERE, 'components_result_v2.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(res, f, indent=1)
    f.write('\n')
print(json.dumps({k: (v if not isinstance(v, dict) else {a: b for a, b in v.items() if a != 'short_edges'}) for k, v in res.items()}))
