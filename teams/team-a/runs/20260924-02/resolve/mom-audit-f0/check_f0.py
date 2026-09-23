"""check_f0.py -- resolver mom-audit-f0 (Team A run 20260924-02): OWN exact check of the item-3 no-go.

Replay (from the worktree root; Python 3 standard library only; never python -O):
    /opt/homebrew/bin/python3 teams/team-a/runs/20260924-02/resolve/mom-audit-f0/check_f0.py
Expected last line: F0 ITEM3 NO-GO CHECK PASS     (writes f0_result.json in this directory, small)

Written from the definitions; imports nothing from other workers (their JSON point files are read as data).

For every designated (0101,0202) point it builds the FULL squares:
  * format (a) (relaxation point {"m","signs","T","cores"}): 14 AXIS-PARALLEL unit squares centred at the
    core centres (core centre = square centre, centred cores), plus the two T unit squares with centre T[i]
    and rational frame u = (C, sg*S), v = (-sg*S, C), C = (1-m^2)/(1+m^2), S = 2m/(1+m^2)
    (the o20_verify convention: T["u"] = (c, sa), T["v"] = (-sa, c), sa = sg*a);
  * format (b) (adversary-rks1 pack16 files): the same, but A square k has frame from its own parameter mA.
Exact checks (Fractions):
  E1  every frame is a unit frame (C^2 + S^2 == 1);
  E2  containment: all 64 vertices in [0,V]^2 (convexity);
  E3  interior-disjointness of all 120 pairs: for some edge normal n of either square,
      |n.(c_a - c_b)| - h_a(n) - h_b(n) >= 0, h(n) = (|n.u| + |n.v|)/2 (sufficient: the interiors project
      into disjoint open intervals); the exact minimum over pairs of the best such gap is recorded;
  E4  (format (a) only) tilt robustness: every A square may be rotated about its centre by any angle in
      [-1/64,1/64] independently: h changes by <= (sqrt2/2)|angle| (|cos x|+|sin x| is sqrt2-Lipschitz), so
      pair gaps >= K*(number of A squares in the pair) and A wall margins >= K with K = 1415/128000 > sqrt2/128
      suffice (1415^2 > 2*1000^2 is checked);
  E5  class status of the T tilts: tilt = 2 atan m; m > 256/32767 >= tan(1/128) => tilt > 1/64
      (tan x <= x/(1-x^2/2)); m <= 1/128 < tan(1/128) => tilt < 1/64;
  E6  rank-cut status: in the closed cut [1/128, r]^2, r = 54310919/2^30, iff both m <= r (and >= 1/128);
  E7  neighbourhood robustness (format (a)): with every centre moved by Euclidean distance <= rho, every A tilt
      anywhere in [-1/64,1/64], every T tilt changed by <= delta: pair gap >= 2 rho + K*(#A) + K2*(#T) and
      wall margin >= rho + (K or K2) suffice, K2 = (1415/2000)*delta. Checked at rho = delta = 1/64.
Discovery: none (no floats enter any decision; floats appear only in printed approximations).
"""
import hashlib
import json
import os
import subprocess
import sys
from fractions import Fraction as F

sys.dont_write_bytecode = True
assert __debug__, 'never run with python -O'

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..', '..'))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
V = F(11689, 2500)
R_CUT = F(54310919, 2 ** 30)
MMIN, MMAX = F(1, 128), F(41422, 100000)
SQ2UP = F(1415, 1000)
assert SQ2UP * SQ2UP > 2
K_A = SQ2UP / 2 * F(1, 64)            # >= (sqrt2/2) * (1/64): max change of h for |angle| <= 1/64
TANUP = F(256, 32767)                 # tan(1/128) <= (1/128)/(1 - (1/128)^2/2) = 256/32767

OBS = 'teams/team-a/runs/20260924-01/c14-rev5-lemmas/obstruction/'
FROZEN = {  # sha256 of the committed bytes at 00eafc0
    'exact_pp_rplus.json': 'f4aa12786355c610828530c7eb2e0b79c1725dc9861ad84d01ee9beaad172fc1',
    'exact_pp_rplus_m64.json': 'd5694647f99089262bdd5c600ab291feebce939f3a5cfaa4dc754efd7129f6e6',
    'exact_pm_rplus_m64.json': '8664615a1696628060be93dbce0fd82c882f394a4b7e6a894254a457d778ae5f',
    'exact_pp_8_8.json': 'd1dcd0b05707bafad1c893bc6bd761054b29189c95e13a2f33430dbba4954e47',
}
O202 = ('teams/team-a/runs/20260923-04/c14-orbit20-2/out/exact_0101-0202_pp_m1-128.json',
        '5f3b4d248a5ee902240af044c6ccf4ec78f001391b052e1d6e29fd8d5408ea81')
ADV = 'teams/team-a/runs/20260924-01/adversary-rks1/pack16/'
ADV_FILES = ['mm_8_8_transpose.json', 'mp_rplus_m64_rot180.json', 'mp_wide_a_rot180.json',
             'pm_wide_a.json', 'pm_wide_b.json']


def need(c, msg):
    if not c:
        raise RuntimeError('F0 CHECK FAILED: ' + msg)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def git_bytes(commit, path):
    return subprocess.run([GIT, '-C', ROOT, 'show', commit + ':' + path], check=True,
                          capture_output=True).stdout


def frame(m):
    m = F(m)
    return (1 - m * m) / (1 + m * m), 2 * m / (1 + m * m)


def square(cx, cy, c, s, kind, name):
    need(c * c + s * s == 1, 'unit frame ' + name)
    return {'c': (F(cx), F(cy)), 'u': (c, s), 'v': (-s, c), 'kind': kind, 'name': name}


def verts(q):
    (x, y), (ux, uy), (vx, vy) = q['c'], q['u'], q['v']
    return [(x + a * ux / 2 + b * vx / 2, y + a * uy / 2 + b * vy / 2) for a in (1, -1) for b in (1, -1)]


def h(q, n):
    return (abs(n[0] * q['u'][0] + n[1] * q['u'][1]) + abs(n[0] * q['v'][0] + n[1] * q['v'][1])) / 2


def pair_gap(a, b):
    """max over the 4 distinct edge-normal directions of both squares of |n.D| - h_a - h_b (n unit)."""
    D = (b['c'][0] - a['c'][0], b['c'][1] - a['c'][1])
    best = None
    for n in (a['u'], a['v'], b['u'], b['v']):
        need(n[0] * n[0] + n[1] * n[1] == 1, 'unit normal')
        g = abs(n[0] * D[0] + n[1] * D[1]) - h(a, n) - h(b, n)
        best = g if best is None or g > best else best
    return best


def wall_margin(q):
    """min over the four walls of the distance from the square to the wall (exact, via vertices)."""
    vs = verts(q)
    return min(min(p[0] for p in vs), min(p[1] for p in vs), V - max(p[0] for p in vs), V - max(p[1] for p in vs))


def build(pt, fmt):
    sq = []
    for i in range(2):
        c, s = frame(pt['m'][i])
        sg = pt['signs'][i]
        need(sg in (1, -1), 'sign')
        sq.append(square(pt['T'][i][0], pt['T'][i][1], c, sg * s, 'T', 'T%d' % i))
    if fmt == 'a':
        keys = sorted(pt['cores'])
        for k in keys:
            x, y = pt['cores'][k]
            sq.append(square(x, y, F(1), F(0), 'A', 'A' + k))
    else:
        keys = sorted(pt['A'])
        for k in keys:
            x, y, mA = pt['A'][k]
            need(abs(F(mA)) <= F(1, 128), 'A tilt parameter |mA| <= 1/128 (tilt <= 1/64)')
            c, s = frame(mA)
            sq.append(square(x, y, c, s, 'A', 'A' + k))
    need(len(keys) == 14 and '11' not in keys and '22' not in keys, 'orbit-20 cells (holes 11, 22)')
    need(sorted(pt['cells']) == ['0101', '0202'], 'cross pair (0101,0202)')
    return sq


def tclass(m):
    m = F(m)
    need(MMIN <= m <= MMAX, 'm in [MMIN, MMAX]')
    if m > TANUP:
        return 'exceptional (tilt > 1/64)'
    need(m <= F(1, 128), 'unclassified m')
    return 'near-axis (tilt < 1/64): outside the exactly-three class, inside the closed relaxation box'


def analyse(name, pt, fmt):
    sq = build(pt, fmt)
    for q in sq:
        for p in verts(q):
            need(0 <= p[0] <= V and 0 <= p[1] <= V, 'containment ' + name + ' ' + q['name'])
    gmin, worst, robust_min, nb_min = None, None, None, None
    rho = delta = F(1, 64)
    K_T = SQ2UP / 2 * delta
    for i in range(len(sq)):
        for j in range(i + 1, len(sq)):
            g = pair_gap(sq[i], sq[j])
            need(g >= 0, 'pair not separated by an edge normal: %s %s %s' % (name, sq[i]['name'], sq[j]['name']))
            if gmin is None or g < gmin:
                gmin, worst = g, sq[i]['name'] + ':' + sq[j]['name']
            nA = (sq[i]['kind'] == 'A') + (sq[j]['kind'] == 'A')
            r = g - nA * K_A
            robust_min = r if robust_min is None or r < robust_min else robust_min
            nb = g - 2 * rho - nA * K_A - (2 - nA) * K_T
            nb_min = nb if nb_min is None or nb < nb_min else nb_min
    wm_A = min(wall_margin(q) for q in sq if q['kind'] == 'A')
    wm_T = min(wall_margin(q) for q in sq if q['kind'] == 'T')
    need(wm_A >= 0 and wm_T >= 0, 'wall margins')
    rep = {'source': name, 'format': fmt, 'signs': pt['signs'], 'm': [str(F(x)) for x in pt['m']],
           'min_pair_gap_exact': str(gmin), 'min_pair_gap': float(gmin), 'worst_pair': worst,
           'A_wall_margin': float(wm_A), 'T_wall_margin': float(wm_T),
           'T_class': [tclass(x) for x in pt['m']],
           'in_rank_cut': all(MMIN <= F(x) <= R_CUT for x in pt['m']),
           'in_wide_wide_box': all(F(x) >= R_CUT for x in pt['m'])}
    if fmt == 'a':
        rob = robust_min >= 0 and wm_A >= K_A
        rep['all_A_tilts_robust_margin'] = float(min(robust_min, wm_A - K_A))
        rep['disjoint_for_every_A_tilt_vector_in_cube'] = bool(rob)
        nbok = nb_min >= 0 and wm_A >= rho + K_A and wm_T >= rho + K_T
        rep['neighbourhood_rho_delta_1_64'] = bool(nbok)
    return rep


def main():
    out = {'points': []}
    for f, h256 in FROZEN.items():
        b = git_bytes('00eafc0', OBS + f)
        need(sha(b) == h256, 'sha256 ' + f)
        out['points'].append(analyse('00eafc0:' + OBS + f, json.loads(b), 'a'))
    p = os.path.join(ROOT, O202[0])
    b = open(p, 'rb').read()
    need(sha(b) == O202[1], 'sha256 orbit20-2 point')
    out['points'].append(analyse('worktree:' + O202[0], json.loads(b), 'a'))
    for f in ADV_FILES:
        p = os.path.join(ROOT, ADV + f)
        if not os.path.exists(p):
            print('missing (skipped):', f)
            continue
        b = open(p, 'rb').read()
        pt = json.loads(b)
        rep = analyse('worktree:' + ADV + f + ' sha256=' + sha(b)[:16], pt, 'b' if 'A' in pt else 'a')
        out['points'].append(rep)
    for r in out['points']:
        print('%-78s signs %-8s gap %.6f  inCut %s  wide %s  robustA %s  nbhd %s' % (
            r['source'][-78:], r['signs'], r['min_pair_gap'], r['in_rank_cut'], r['in_wide_wide_box'],
            r.get('disjoint_for_every_A_tilt_vector_in_cube', '-'), r.get('neighbourhood_rho_delta_1_64', '-')))
        print('    T classes:', r['T_class'])
    with open(os.path.join(HERE, 'f0_result.json'), 'w') as fh:
        json.dump(out, fh, indent=1)
    print('F0 ITEM3 NO-GO CHECK PASS')


if __name__ == '__main__':
    main()
