"""Objection resolver, scope-audit item 2 (EXT-462-FIXED-CHARGE-CEILING). Team A run 20260925-08.

Fresh, independently written exact checks (integers / fractions.Fraction only).
Inputs are read-only via `git show a0672b0:<path>`; nothing under research/ is executed or written.
Does NOT import check_new_geometry.py, the auditor's scope_audit_check.py, or either sweep.
The site-index convention is re-derived from reading scan_bounded_L.js (atoms loop), disclosed.
One process, no search, no tree.  Never run with python -O (assertions are the checks).

Replay (from worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260925-08/resolve/scope-audit-item2/resolve_item2_check.py
Writes resolve_item2_checks.json next to this file.
"""
from fractions import Fraction as F
import hashlib, json, subprocess, time, random
from pathlib import Path

assert __debug__, 'never run with -O'
t0 = time.process_time()
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
PIN = 'a0672b0'
MD = 'research/master/global-geometry-20260925/'
ROOT = Path(__file__).resolve().parents[6]
OUT = Path(__file__).resolve().parent / 'resolve_item2_checks.json'


def show(p):
    return subprocess.run([GIT, '-C', str(ROOT), 'show', f'{PIN}:{MD}{p}'],
                          check=True, capture_output=True).stdout


res = {}
raw = show('candidate_462_base.json')
res['sha256_462_base'] = hashlib.sha256(raw).hexdigest()
assert res['sha256_462_base'] == '056a8ba8b694484cee098f5b194aaa6bbb8099a4d30668d7da1c0bdb3a2abed8'
prov = json.loads(show('PROVENANCE.json'))
assert any(f['sha256'] == res['sha256_462_base'] for f in prov['new_files'])
base = json.loads(raw)
A = F(base['A']); L2 = F(base['L']); D = base['coordinate_denominator']
assert A == F(99853, 100000) and L2 == A * F(231, 50) == F(23066043, 5000000)
N = L2 * D; assert N.denominator == 1; N = int(N)
res['certificate_shaped_fields_462_base'] = dict(bound=base['bound'], minimum_units=base['minimum_units'],
                                                 entries=len(base['entries']), budget_units=base['budget_units'])


def build(data, n):
    """Scanner convention (scan_bounded_L.js): per point orbit, images over swap x reflections,
    sorted lexicographically, concatenated in file order."""
    sites, wts = [], []
    for x, y, w in data['point_orbits']:
        assert type(w) is int and w >= 0
        orb = sorted({(a, b) for u, v in ((x, y), (y, x)) for a in (u, n - u) for b in (v, n - v)})
        sites += orb; wts += [w] * len(orb)
    assert len(sites) == len(set(sites))
    tri = []
    for o in data['threshold_orbits']:
        w = o['weight']; assert type(w) is int and w >= 0
        for t in o['triples']:
            assert len(set(t)) == 3 and all(type(i) is int and 0 <= i < len(sites) for i in t)
            tri.append((tuple(t), w))
    return sites, wts, tri


sites, wts, tri = build(base, N)
M = sum(wts) + sum(w for _, w in tri)
res['sites'] = len(sites); res['triples'] = len(tri); res['M'] = M
assert (len(sites), len(tri), M) == (8988, 2008, 16998427356 ) and M == base['budget_units']


def charge(inside):
    cap = [inside(p) for p in sites]
    pc = sum(w for c, w in zip(cap, wts) if c)
    tc = sum(w for t, w in tri if cap[t[0]] + cap[t[1]] + cap[t[2]] >= 2)
    return pc, tc, sum(cap)


# --- D4 closure of the weighted system (needed so that D4 images of P have equal charge) ---
idx = {s: i for i, s in enumerate(sites)}
maps = [lambda x, y: (x, y), lambda x, y: (N - x, y), lambda x, y: (x, N - y), lambda x, y: (N - x, N - y),
        lambda x, y: (y, x), lambda x, y: (N - y, x), lambda x, y: (y, N - x), lambda x, y: (N - y, N - x)]
d4_ok = True
for g in maps:
    perm = [idx[g(*s)] for s in sites]
    assert all(wts[perm[i]] == wts[i] for i in range(len(sites)))
    for o in base['threshold_orbits']:
        S = {frozenset(t) for t in o['triples']}
        d4_ok &= all(frozenset(perm[i] for i in t) in S for t in o['triples'])
res['D4_closed'] = d4_ok; assert d4_ok

# --- the parent P (axis-parallel, side A), integer units 1/D ---
cx, cy, h = F(4113894, 10**6) * D, F(499266, 10**6) * D, A / 2 * D
assert all(v.denominator == 1 for v in (cx, cy, h)); cx, cy, h = int(cx), int(cy), int(h)
slack = dict(left=cx - h, right=N - (cx + h), bottom=cy - h, top=N - (cy + h))
assert min(slack.values()) > 0
res['P_slack_over_D'] = {k: str(F(v, D)) for k, v in slack.items()}
closed = charge(lambda p: abs(p[0] - cx) <= h and abs(p[1] - cy) <= h)
openP = charge(lambda p: abs(p[0] - cx) < h and abs(p[1] - cy) < h)
CP = closed[0] + closed[1]
res['P_closed'] = dict(point=closed[0], triple=closed[1], sites=closed[2], C=CP)
res['P_open_C'] = openP[0] + openP[1]
res['M_minus_17C'] = M - 17 * CP
assert closed == (582819120, 7082103, 156) and openP == closed and M - 17 * CP == 6970106565 > 0
Gamma = base['minimum_units']
assert 17 * Gamma > M and CP < Gamma and 17 * CP < M

# --- frozen author output agrees ---
ng = json.loads(show('NEW_GEOMETRY_CHECKS.json'))['parent']
assert (ng['point_charge'], ng['triple_charge'], ng['charge'], ng['budget'], ng['deficit'], ng['captured_sites'],
        ng['triple_count']) == (closed[0], closed[1], CP, M, M - 17 * CP, closed[2], len(tri))
assert F(ng['L']) == L2 and F(ng['A']) == A and [F(v) for v in ng['centre']] == [F(4113894, 10**6), F(499266, 10**6)]
res['frozen_NEW_GEOMETRY_CHECKS_agree'] = True

# --- monotonicity spot demonstration (the proof is analytic; this only exercises it) ---
rng = random.Random(20260925)
worst = 0
for _ in range(200):
    x0, x1 = sorted(rng.randint(cx - h, cx + h) for _ in range(2))
    y0, y1 = sorted(rng.randint(cy - h, cy + h) for _ in range(2))
    pc, tc, _ = charge(lambda p: x0 <= p[0] <= x1 and y0 <= p[1] <= y1)
    assert pc + tc <= CP; worst = max(worst, pc + tc)
res['monotone_spot_200_subboxes_max'] = worst


# --- row 0 of the file's own catalogue: its actual core at P's centre (scanner geometry) ---
def rot(t):
    return (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)


def core_test(entry, c, B_scale):
    a, b, t, B = map(F, entry)
    co, si = rot(t); hb = B * B_scale / 2
    return co, si, hb, (lambda p: abs(co * (p[0] - c[0]) + si * (p[1] - c[1])) <= hb and
                        abs(-si * (p[0] - c[0]) + co * (p[1] - c[1])) <= hb)


e0 = base['entries'][0]
assert F(e0[0]) == 0  # row 0 covers orientation 0
co, si, hb, ins = core_test(e0, (cx, cy), D)
corners = [(cx + s1 * hb * co - s2 * hb * si, cy + s1 * hb * si + s2 * hb * co) for s1 in (1, -1) for s2 in (1, -1)]
assert all(abs(X - cx) < h and abs(Y - cy) < h for X, Y in corners)  # core strictly inside open P
r0 = charge(ins)
res['row0_core_at_P'] = dict(point=r0[0], triple=r0[1], C=r0[0] + r0[1], strictly_inside_P=True,
                             file_minimum_units=Gamma, field_false_at_L2=r0[0] + r0[1] < Gamma)
assert r0[0] + r0[1] <= CP < Gamma

# --- extra (informational, R2a): charge of P extended to the right and bottom walls ---
ext = charge(lambda p: cx - h <= p[0] <= N and 0 <= p[1] <= cy + h)
res['P_plus_right_bottom_wall_strips_C'] = ext[0] + ext[1]
res['P_plus_strips_17C_below_M'] = 17 * (ext[0] + ext[1]) < M

# --- 46198 relation and frozen global-gate consistency (necessary condition only) ---
raw2 = show('candidate_46198.json'); c2 = json.loads(raw2)
assert hashlib.sha256(raw2).hexdigest() == '55bd4599a2b343456f375b977f82bac71fa1800d5803b4139f33e7036b610056'
N2 = F(c2['L']) * c2['coordinate_denominator']; assert N2.denominator == 1; N2 = int(N2)
assert N2 == 10 * N - 2 * 99853
same = [[10 * x - 99853, 10 * y - 99853, w] for x, y, w in base['point_orbits']] == c2['point_orbits']
same &= c2['threshold_orbits'] == base['threshold_orbits'] and c2['entries'] == base['entries']
same &= c2['budget_units'] == M and c2['minimum_units'] == Gamma
res['pattern_equal_to_46198_under_x_to_10x_minus_99853'] = same; assert same
sites2, wts2, tri2 = build(c2, N2)
sites_bak, wts_bak, tri_bak = sites, wts, tri
sites, wts, tri = sites2, wts2, tri2
D2 = c2['coordinate_denominator']; h2 = int(A / 2 * D2); ccx, ccy = N2 - h2, h2
corner = charge(lambda p: abs(p[0] - ccx) <= h2 and abs(p[1] - ccy) <= h2)
_, _, _, ins2 = core_test(e0, (ccx, ccy), D2)
corner_core = charge(ins2)
gate = json.loads(show('global_gate/range-0-3926.json'))
row0_min = [r for r in gate['rows'] if r['row'] == 0][0]['minimum_units']
res['Lprime_corner_parent_C'] = corner[0] + corner[1]
res['Lprime_row0_core_at_corner_C'] = corner_core[0] + corner_core[1]
res['frozen_gate_row0_min'] = row0_min
assert gate['parent_side'] == '99853/100000' and gate['certificate_sha256'] == hashlib.sha256(raw2).hexdigest()
assert Gamma <= row0_min <= corner_core[0] + corner_core[1] <= corner[0] + corner[1]
sites, wts, tri = sites_bak, wts_bak, tri_bak

res['cpu_seconds'] = round(time.process_time() - t0, 2)
res['status'] = 'PASS'
OUT.write_text(json.dumps(res, indent=1) + '\n')
print(res['status'], CP, M - 17 * CP, res['row0_core_at_P']['C'], res['P_plus_right_bottom_wall_strips_C'],
      res['Lprime_corner_parent_C'], res['Lprime_row0_core_at_corner_C'], row0_min, res['cpu_seconds'])
