"""A-20260925-024 scope-audit: fresh exact spot checks (non-author, Team A).

Written from scratch by the scope-audit worker. It does NOT import or execute the
producer's check_new_geometry.py. Inputs are read with `git show a0672b0:<path>`
(no file copies). Exact arithmetic only (fractions.Fraction / int). No search.

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260925-08/scope-audit/scope_audit_check.py
Writes scope_audit_checks.json next to this file and prints a one-line summary.
"""
from fractions import Fraction as F
import hashlib, itertools, json, subprocess, time
from pathlib import Path

T0 = time.process_time()
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
PIN = 'a0672b0'
ROOT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).resolve().parent
MD = 'research/master/global-geometry-20260925/'


def show(path):
    return subprocess.run([GIT, '-C', str(ROOT), 'show', f'{PIN}:{path}'],
                          check=True, capture_output=True).stdout


def need(cond, msg):
    if not cond:
        raise SystemExit('FAIL: ' + msg)


out = {'pin': PIN, 'author_status': 'non-author fresh checker'}

# ---------------------------------------------------------------- item 1: C5
c = [(F(19, 20), F(1, 2)), (F(41, 20), F(1, 2)), (F(5, 2), F(3, 2)),
     (F(3, 2), F(3, 2)), (F(1, 2), F(3, 2))]
R = F(5, 4)  # (sqrt5/2)^2; strict threshold: edge iff d^2 < 5/4
# containment of closed axis-parallel unit squares in [0,3]x[0,2]
need(all(F(0) <= x - F(1, 2) and x + F(1, 2) <= 3 and F(0) <= y - F(1, 2)
         and y + F(1, 2) <= 2 for x, y in c), 'C5 containment')
pairs, edges, contacts, ties = [], set(), [], []
for i, j in itertools.combinations(range(5), 2):
    dx, dy = c[j][0] - c[i][0], c[j][1] - c[i][1]
    # two axis-parallel unit squares have disjoint interiors iff
    # max(|dx|,|dy|) >= 1 (separating axis theorem, closed squares)
    sep = max(abs(dx), abs(dy))
    need(sep >= 1, f'C5 overlap {i},{j}')
    d2 = dx * dx + dy * dy
    if d2 == R:
        ties.append((i, j))
    if d2 < R:
        edges.add((i, j))
    if sep == 1 and min(abs(dx), abs(dy)) < 1:
        contacts.append([i, j])
    pairs.append({'pair': [i, j], 'd2': str(d2), 'edge': d2 < R,
                  'margin_to_5/4': str(abs(d2 - R))})
need(not ties, 'a distance equals the threshold')
deg = [sum(1 for e in edges if v in e) for v in range(5)]
need(len(edges) == 5 and deg == [2] * 5, 'not 2-regular with 5 edges')
# connected 2-regular graph on 5 vertices == C5
seen, stack = {0}, [0]
while stack:
    v = stack.pop()
    for a, b in edges:
        for s, t in ((a, b), (b, a)):
            if s == v and t not in seen:
                seen.add(t); stack.append(t)
need(seen == set(range(5)), 'C5 not connected')
triangles = [t for t in itertools.combinations(range(5), 3)
             if all(p in edges for p in itertools.combinations(t, 2))]
need(not triangles, 'triangle')
# SHORT-NEIGHBOUR consistency: side-direction ports injective (axis-parallel
# squares: port = dominant axis direction of the centre difference)
ports_ok = True
for v in range(5):
    ports = []
    for a, b in edges:
        if v in (a, b):
            w = b if a == v else a
            dx, dy = c[w][0] - c[v][0], c[w][1] - c[v][1]
            need(abs(dx) != abs(dy), 'port tie')
            ports.append(('E' if dx > 0 else 'W') if abs(dx) > abs(dy)
                         else ('N' if dy > 0 else 'S'))
    ports_ok &= len(set(ports)) == len(ports)
out['C5'] = {'edges': sorted(map(list, edges)), 'degrees': deg,
             'triangle_free': True, 'edges_le_2N_minus_4': len(edges) <= 2 * 5 - 4,
             'ports_injective': ports_ok, 'no_threshold_ties': True,
             'min_margin': str(min(abs(F(p['d2']) - R) for p in pairs)),
             'contact_pairs': contacts, 'pairs': pairs}
need(ports_ok, 'ports')

# ----------------------------------------------------- item 2: frozen ceiling
raw462 = show(MD + 'candidate_462_base.json')
raw198 = show(MD + 'candidate_46198.json')
h462 = hashlib.sha256(raw462).hexdigest()
h198 = hashlib.sha256(raw198).hexdigest()
need(h462 == '056a8ba8b694484cee098f5b194aaa6bbb8099a4d30668d7da1c0bdb3a2abed8',
     '462 base hash')
chk = json.loads(show(MD + 'GLOBAL_CANDIDATE_CHECKS.json'))
out['hashes'] = {'candidate_462_base.json': h462, 'candidate_46198.json': h198,
                 '46198_hash_listed_in_GLOBAL_CANDIDATE_CHECKS':
                     h198 in json.dumps(chk)}


def d4images(x, y, N):
    """The 8 images of an integer site under the symmetries of [0,N]^2."""
    return [(x, y), (N - x, y), (x, N - y), (N - x, N - y),
            (y, x), (N - y, x), (y, N - x), (N - y, N - x)]


def load(raw):
    d = json.loads(raw)
    D = d['coordinate_denominator']; L = F(d['L']); A = F(d['A'])
    N = L * D; need(N.denominator == 1, 'N integral'); N = int(N)
    sites, w = [], []
    for x, y, wt in d['point_orbits']:
        need(type(wt) is int and wt >= 0 and 0 <= x <= N and 0 <= y <= N, 'orbit')
        orb = sorted(set(d4images(x, y, N)))  # format convention (see REPORT)
        sites += orb; w += [wt] * len(orb)
    need(len(set(sites)) == len(sites), 'duplicate site')
    idx = {p: i for i, p in enumerate(sites)}
    tri, tw = [], []
    d4_ok = True
    for ent in d['threshold_orbits']:
        wt = ent['weight']; need(type(wt) is int and wt >= 0, 'tw')
        listed = {tuple(sorted(g)) for g in ent['triples']}
        need(len(listed) == len(ent['triples']), 'repeated triple in orbit')
        for g in ent['triples']:
            need(len(set(g)) == 3 and all(0 <= i < len(sites) for i in g), 'triple')
            for k in range(8):
                img = tuple(sorted(idx[d4images(*sites[i], N)[k]] for i in g))
                d4_ok &= img in listed
            tri.append(tuple(g)); tw.append(wt)
    alltri = [tuple(sorted(t)) for t in tri]
    need(len(set(alltri)) == len(alltri), 'triple listed in two orbits')
    return dict(d=d, D=D, L=L, A=A, N=N, sites=sites, w=w, tri=tri, tw=tw,
                d4_ok=d4_ok, M=sum(w) + sum(tw))


def charge(S, cx, cy, half, strict=False):
    """Charge of the closed (or open) axis-parallel square |x-cx|,|y-cy|<=half."""
    D = S['D']
    inn = [(abs(F(px, D) - cx) < half and abs(F(py, D) - cy) < half) if strict
           else (abs(F(px, D) - cx) <= half and abs(F(py, D) - cy) <= half)
           for px, py in S['sites']]
    pc = sum(wt for h, wt in zip(inn, S['w']) if h)
    tc = sum(wt for t, wt in zip(S['tri'], S['tw']) if sum(inn[i] for i in t) >= 2)
    return pc, tc, pc + tc, sum(inn)


S2 = load(raw462)
S1 = load(raw198)
need(S2['M'] == S2['d']['budget_units'] == 16998427356, 'M 462')
need(S1['M'] == 16998427356, 'M 46198')
need(S2['A'] == F(99853, 100000) and S2['L'] == S2['A'] * F(231, 50), 'L2=A*231/50')
need(len(S2['sites']) == 8988 and len(S2['tri']) == 2008, 'counts')
# same relative weighted pattern: 462 base (denominator 1e8, shift 10430) vs
# 46198 (denominator 1e9, shift 4447) both translate old 4613/1000 data.
same = len(S1['d']['point_orbits']) == len(S2['d']['point_orbits'])
for (a, b, w2), (a1, b1, w1) in zip(S2['d']['point_orbits'], S1['d']['point_orbits']):
    same &= (a - 10430) * 10 == a1 - 4447 and (b - 10430) * 10 == b1 - 4447 and w1 == w2
same &= S1['d']['threshold_orbits'] == S2['d']['threshold_orbits']
need(same, '462 base and 46198 site/triple pattern differ')
need(S2['d4_ok'] and S1['d4_ok'], 'triple system not D4-invariant')
A = S2['A']; h = A / 2; L2 = S2['L']
Px, Py = F(4113894, 10**6), F(499266, 10**6)
need(h < Px < L2 - h and h < Py < L2 - h, 'P not strictly contained')
pc, tc, C, nsites = charge(S2, Px, Py, h)
pco, tco, Co, _ = charge(S2, Px, Py, h, strict=True)
M = S2['M']
need((pc, tc, C) == (582819120, 7082103, 589901223), 'P charge mismatch')
need(M - 17 * C == 6970106565, 'deficit')
out['frozen_ceiling'] = {
    'L2': str(L2), 'A': str(A), 'P_centre': [str(Px), str(Py)],
    'containment_slack': {'left': str(Px - h), 'right': str(L2 - h - Px),
                          'bottom': str(Py - h), 'top': str(L2 - h - Py)},
    'closed_P': {'point': pc, 'triple': tc, 'charge': C, 'sites': nsites},
    'open_P_charge': Co, 'boundary_sites_affect_charge': Co != C,
    'M': M, 'M_minus_17C': M - 17 * C, 'M_over_17': str(F(M, 17)),
    'D4_invariant_triple_system': True,
    'same_pattern_as_46198': True,
    'misleading_metadata_in_462_base': {
        k: S2['d'][k] for k in ('bound', 'minimum_units') if k in S2['d']},
    'entries_equal_46198_entries': S2['d']['entries'] == S1['d']['entries'],
}

# Necessary-condition consistency spot check of EXT46198 (NOT an audit of it):
# at L' the most extreme legal axis-parallel parent (corner) and the pose of P
# clamped into the L' centre box must have closed charge >= Gamma.
Lp = S1['L']; G = 999907492
need(17 * G - M == 8, 'Gamma')
spots = {}
for name, (cx, cy) in {
        'corner_bottom_right': (Lp - h, h),
        'P_clamped': (min(max(Px - L2 / 2 + Lp / 2, h), Lp - h),
                      min(max(Py - L2 / 2 + Lp / 2, h), Lp - h)),
        'P_relative_unclamped_is_legal':
            (Px - L2 / 2 + Lp / 2, Py - L2 / 2 + Lp / 2)}.items():
    legal = h <= cx <= Lp - h and h <= cy <= Lp - h
    p_, t_, c_, n_ = charge(S1, cx, cy, h)
    spots[name] = {'centre': [str(cx), str(cy)], 'legal_at_Lprime': legal,
                   'closed_charge': c_, 'ge_Gamma': c_ >= G}
    if legal:
        need(c_ >= G, f'46198 necessary condition fails at {name}')
out['ext46198_necessary_spot_checks'] = spots

# ------------------------------------- item 3: refinement-lemma identity check
# f_t(u) = cos(a-b)+|sin(a-b)|, a=2atan u, b=2atan t (exact rational identity).
def cs(u):
    return (1 - u * u) / (1 + u * u), 2 * u / (1 + u * u)
ok = True
for u, t in itertools.product([F(0), F(1, 7), F(1, 5), F(2, 9), F(3, 8)], repeat=2):
    ca, sa = cs(u); cb, sb = cs(t)
    f = ((1 - u * u) * (1 - t * t) + 4 * u * t + 2 * abs(u - t) * (1 + u * t)) / \
        ((1 + u * u) * (1 + t * t))
    ok &= f == (ca * cb + sa * sb) + abs(sa * cb - ca * sb)
need(ok, 'f_t identity')
out['refinement_identity_exact_on_25_rational_pairs'] = True
out['cpu_seconds'] = round(time.process_time() - T0, 3)
(HERE / 'scope_audit_checks.json').write_text(json.dumps(out, indent=1) + '\n')
print('PASS', C, M - 17 * C, {k: v['closed_charge'] for k, v in spots.items()},
      'cpu', out['cpu_seconds'])
