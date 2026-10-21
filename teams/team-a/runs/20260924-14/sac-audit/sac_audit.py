"""sac-audit exact checks (non-author). Replay from this directory:

    /opt/homebrew/bin/python3 sac_audit.py

Never run with python -O (assertions are certificates). Standard library only.
Inputs are local copies of pinned files (sha256 asserted below):
  inputs/SHARED_ANGLE.tex, inputs/SAC17_POSES.json, inputs/e1v.json
      = git show 7e38957:research/master/shared-angle-20260924/<same name>
        (e1v.json from .../inputs/e1v.json)
  inputs/e1_rational_at_V_teamb.json
      = git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json
  inputs/candidate_data_E1.json
      = git show 7e38957:archive/legacy_workspace/candidate_data.json
Writes audit_results.json (small).
"""
import hashlib
import json
import re
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

from sac_geom import (EPS, CSTAR, J, dot, sub, sq, centre, frame, verts, support,
                      margin, sat_best, sat_disjoint, overlap_witness, wall_margin,
                      half_angle_frame, corner_wb, common_sine_set, contract,
                      branch_intervals)

HERE = Path(__file__).resolve().parent
INP = HERE / 'inputs'
SHA = {
    'SHARED_ANGLE.tex': '86a54debe92e27dc25395ba9b9f898e981a1ae3de16909976b3c039a2e2bff70',
    'SAC17_POSES.json': 'd8223b645c64e4d0a77203fb4222e47485cdb0da20d73bf14286acf7e333834f',
    'e1v.json': '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70',
    'e1_rational_at_V_teamb.json': '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70',
    'candidate_data_E1.json': '3928c7e56f612e1aa44228ba4c20013e3cc2d9d84ba4b8ef60407cbff7496f53',
}
N_CHECKS = [0]
OUT = {}


def req(cond, name):
    if not cond:
        raise SystemExit('FAIL: ' + name)
    N_CHECKS[0] += 1


def fl(x, k=12):
    return float(x).__format__('.%dg' % k)   # display only


def main():
    for f, h in SHA.items():
        req(hashlib.sha256((INP / f).read_bytes()).hexdigest() == h, 'input hash ' + f)

    L = F(11689, 2500)
    rho = F(1, 10 ** 8)
    eta = F(1, 10 ** 6)
    ell = 1 - 6 * rho

    # ---------- constants and frames from the manuscript (typed in by hand) ----
    C = F(320868544865, 501219115393); S = F(385050618168, 501219115393)
    P = F(376373021103, 468959811665); Q = F(279761780704, 468959811665)
    req(C * C + S * S == 1 and P * P + Q * Q == 1, 'F and H are unit frames')
    fr = {'0': (F(1), F(0)), 'F': (C, S), 'H': (P, Q)}
    table = [  # manuscript lines 364-381, typed independently from the .tex
        ('323953503/100000000', '338809409/100000000', 'F'),
        ('12500187/25000000', '104389813/25000000', '0'),
        ('12500187/25000000', '12500187/25000000', '0'),
        ('20605337/12500000', '105527819/50000000', 'F'),
        ('155200601/50000000', '209517403/100000000', 'F'),
        ('99284683/25000000', '270424259/100000000', 'F'),
        ('12500187/25000000', '150002243/100000000', '0'),
        ('143047777/100000000', '337254429/100000000', 'H'),
        ('29837341/12500000', '279681897/100000000', 'F'),
        ('150002243/100000000', '12500187/25000000', '0'),
        ('29103001/12500000', '104389813/25000000', '0'),
        ('104389813/25000000', '12500187/25000000', '0'),
        ('317557757/100000000', '12500187/25000000', '0'),
        ('58752181/25000000', '13904737/10000000', 'F'),
        ('104389813/25000000', '104389813/25000000', '0'),
        None,
        ('104389813/25000000', '150002243/100000000', '0'),
    ]
    p = {i: (F(t[0]), F(t[1])) for i, t in enumerate(table) if t}
    fk = {i: t[2] for i, t in enumerate(table) if t}
    fk[15] = '0'

    # ---------- item 5a: reconstruct centre 15 from (eq:definea) -------------
    u = (S, -C); v = (P, Q)
    r3 = dot(u, p[3]) - (1 + C + S) / 2 + eta
    r7 = dot(v, p[7]) - (1 + P + Q) / 2 + eta
    # own elimination: S ax - C ay = r3 ; P ax + Q ay = r7
    ay = (r7 - P * r3 / S) / (Q + P * C / S)
    ax = (r3 + C * ay) / S
    a = (ax, ay)
    det = S * Q + C * P
    req(det > 0, 'defining system nonsingular, denominator positive')
    req(a == ((Q * r3 + C * r7) / det, (S * r7 - P * r3) / det), 'paper explicit formula for a')
    req(dot(u, sub(p[3], a)) == (1 + C + S) / 2 - eta, 'equation (3) holds exactly')
    req(dot(v, sub(p[7], a)) == (1 + P + Q) / 2 - eta, 'equation (7) holds exactly')
    poses = json.loads((INP / 'SAC17_POSES.json').read_text())
    req((F(poses['squares'][15]['x']), F(poses['squares'][15]['y'])) == a, 'JSON centre 15 equals reconstruction')
    req(F(poses['L']) == L and F(poses['epsilon']) == EPS and F(poses['uniform_coordinate_and_frame_radius']) == rho,
        'JSON L, eps, rho')
    for i in range(17):
        qj = poses['squares'][i]
        ci = a if i == 15 else p[i]
        req((F(qj['x']), F(qj['y'])) == ci and (F(qj['cos']), F(qj['sin'])) == fr[fk[i]],
            'JSON square %d equals manuscript table' % i)
    p[15] = a
    OUT['centre15'] = [str(a[0]), str(a[1])]
    OUT['centre15_approx'] = [fl(a[0]), fl(a[1])]
    near = [i for i in range(17) if fk[i] == '0']
    tilted = [i for i in range(17) if fk[i] != '0']
    req(near == [1, 2, 6, 9, 10, 11, 12, 14, 15, 16] and tilted == [0, 3, 4, 5, 7, 8, 13], 'near/tilted split')

    ref = {i: sq(p[i][0], p[i][1], *fr[fk[i]]) for i in range(17)}
    m = F(1, 50000)
    cph, sph = half_angle_frame(m)
    req(cph == (1 - m * m) / (1 + m * m) and 2 * m < EPS, 'phi rational and 2m < eps (so phi < eps)')
    minus15 = sq(a[0], a[1], cph, -sph)
    plus15 = sq(a[0], a[1], cph, sph)

    # ---------- item 5b: containment + wall margin -----------------------------
    wm = min(wall_margin(q, L) for q in list(ref.values()) + [minus15, plus15])
    req(wm == F(187, 25000000), 'minimum wall margin exactly 187/25000000')
    OUT['wall_margin'] = str(wm)

    # ---------- item 5c: 136 pair realizations (two independent methods) --------
    def pair_pose(i, j):
        qi, qj = ref[i], ref[j]
        if (i, j) == (3, 15):
            qj = minus15
        if (i, j) == (7, 15):
            qj = plus15
        return qi, qj

    npairs = 0
    min_best = None
    for i, j in combinations(range(17), 2):
        qi, qj = pair_pose(i, j)
        best = sat_best(qi, qj)[0]
        req(best > 0, 'SAT pair %d,%d' % (i, j))
        req(overlap_witness(qi, qj) is None, 'clipping confirms pair %d,%d interior-disjoint' % (i, j))
        min_best = best if min_best is None or best < min_best else min_best
        npairs += 1
    req(npairs == 136, '136 pairs')

    # the manuscript token table
    tex = (INP / 'SHARED_ANGLE.tex').read_text()
    body = tex.split(r'\begin{tabular}{r>{\ttfamily}l}')[1].split(r'\end{tabular}')[0]
    rows = [ln for ln in body.splitlines() if '&' in ln]
    req(len(rows) == 16, 'sixteen token rows')
    tok = {}
    for ln in rows:
        left, right = ln.split('&', 1)
        i = int(left.strip())
        toks = [t.strip() for t in right.replace('\\\\', '').split(',')]
        req(len(toks) == 16 - i, 'row %d length' % i)
        for k, t in enumerate(toks):
            req(re.fullmatch(r'[rc][uv][+-]', t) is not None, 'token syntax')
            tok[(i, i + 1 + k)] = t
    req(len(tok) == 136, '136 tokens')
    deltas = {}
    for (i, j), t in tok.items():
        qi, qj = pair_pose(i, j)
        owner = qi if t[0] == 'r' else qj
        e1, e2 = frame(owner)
        axis = e1 if t[1] == 'u' else e2
        n = axis if t[2] == '+' else (-axis[0], -axis[1])
        req(dot(n, n) == 1, 'token normal unit')
        D = margin(qi, qj, n)
        req(D > F(1, 10 ** 6), 'token margin > 1e-6 for %d,%d' % (i, j))
        deltas[(i, j)] = D
    dmin_pair = min(deltas, key=deltas.get)
    OUT['token_min_margin'] = {'pair': list(dmin_pair), 'value': str(deltas[dmin_pair]),
                               'approx': fl(deltas[dmin_pair])}
    OUT['sat_min_best_margin_approx'] = fl(min_best)

    # different angles only for (3,15),(7,15); conflicts of full pose choices
    def conflicts(q15):
        return [i for i in range(17) if i != 15 and not sat_disjoint(ref[i], q15)]
    zero15 = ref[15]
    req(conflicts(minus15) == [7], 'angle -phi: only conflict is 7')
    req(conflicts(plus15) == [3], 'angle +phi: only conflict is 3')
    req(conflicts(zero15) == [3, 7], 'angle 0: conflicts exactly 3 and 7')
    for q15, i in ((minus15, 7), (plus15, 3), (zero15, 3), (zero15, 7)):
        req(overlap_witness(ref[i], q15) is not None, 'clipping overlap witness for conflict')
    for i in (3, 7):
        req(overlap_witness(ref[i], zero15) is not None, 'angle 0 genuinely overlaps %d' % i)

    # ---------- items 2,3,4,6: robust forced-branch and sign margins ----------
    stated = {3: [F(1, 10), F(1, 25), F(2, 3), F(13, 20), F(6, 5), F(9, 10 ** 7)],
              7: [F(9, 50), F(1, 4), F(2, 5), F(9, 10), F(119, 100), F(9, 10 ** 7)]}
    nrm = {3: (S, -C), 7: (P, Q)}
    robust = {}
    for i in (3, 7):
        n = nrm[i]
        req(dot(n, n) == 1, 'n_%d unit' % i)
        e1, e2 = frame(ref[i])
        req(n in (e1, e2, (-e1[0], -e1[1]), (-e2[0], -e2[1])), 'n_%d is an axis of square %d' % (i, i))
        w, b = corner_wb(n)
        req(n[0] != 0 and n[1] != 0, 'no zero coordinate, b unambiguous')
        d = sub(p[i], a)
        K = (1 + ell * (w * CSTAR - abs(b) * EPS)) / 2
        vals = [abs(b) * CSTAR - w * EPS,
                K - abs(d[0]) - EPS * abs(d[1]) - (1 + EPS) * rho,
                K - abs(d[1]) - EPS * abs(d[0]) - (1 + EPS) * rho,
                (1 + ell) / 2 - abs(dot(J(n), d)) - w * rho,
                dot(n, d) - w * rho,
                eta - (3 + w) * rho]
        for val, lb in zip(vals, stated[i]):
            req(val > lb, 'stated lower bound strict for square %d' % i)
        req(dot(n, d) == (1 + w) / 2 - eta, 'deficit identity %d' % i)
        robust[i] = {'w': w, 'b': b, 'vals': vals}
        OUT['robust_%d' % i] = {'w_approx': fl(w), 'b_approx': fl(b),
                                'margins_approx': [fl(x, 8) for x in vals],
                                'slack_over_stated_approx': [fl(x - y, 4) for x, y in zip(vals, stated[i])]}
    req(robust[3]['b'] > 0 > robust[7]['b'], 'opposite b signs')
    req(ell > 0 and rho < F(1, 6), 'inner lemma applies')

    # ---------- item 6: Lipschitz survival ------------------------------------
    req(6 * rho < min(deltas.values()) and 6 * rho < F(1, 10 ** 6), 'pair margins survive 6 rho')
    req(2 * rho < wm, 'walls survive 2 rho')
    req(F(3, 2) ** 2 > 2, 'unit normal has |nx|+|ny| <= sqrt2 < 3/2')

    # ---------- item 7: independent eight-branch kernel -------------------------
    hist = contract(a, [ref[3], ref[7]])
    req(len(hist) == 2 and hist[0][1] and not hist[1][1], 'SAC17: pass 1 nonempty, pass 2 empty (obstacles 3,7)')
    S1 = hist[0][1]
    OUT['sac17_pass1'] = {'intervals': [[str(x), str(y)] for x, y in S1],
                          'approx': [[fl(x, 9), fl(y, 9)] for x, y in S1],
                          'clow2': str(hist[1][0])}
    others = [ref[j] for j in range(17) if j != 15]
    hall = contract(a, others)
    req(not hall[-1][1], 'SAC17 with all 16 obstacles: empty at the end')
    OUT['sac17_all16_passes'] = len(hall)
    # individual all-branch tests pass at a for every neighbour separately
    for j in range(17):
        if j != 15:
            req(common_sine_set(a, [ref[j]], CSTAR) != [], 'individual kernel nonempty for obstacle %d' % j)
    # E1V control (exact, from the pinned rational file)
    e1v = json.loads((INP / 'e1v.json').read_text())
    req(F(e1v['L']) == L and len(e1v['squares']) == 17, 'E1V header')
    E = [sq(q['x'], q['y'], q['cos'], q['sin']) for q in e1v['squares']]
    req(all(wall_margin(q, L) >= 0 for q in E), 'E1V containment')
    for i, j in combinations(range(17), 2):
        req(sat_disjoint(E[i], E[j]) and overlap_witness(E[i], E[j]) is None, 'E1V pair %d,%d' % (i, j))
    kept = []
    for i in range(17):
        if (E[i][2], E[i][3]) == (1, 0):
            h = contract(centre(E[i]), [E[j] for j in range(17) if j != i])
            req(all(any(lo <= 0 <= hi for lo, hi in S_) for _, S_ in h), 'E1V square %d keeps angle 0' % i)
            kept.append(i)
    req(kept == near, 'E1V near-axis squares are the same ten indices')
    OUT['e1v_near_retained'] = kept
    diff15 = sub(centre(E[15]), a)
    req(abs(diff15[0]) > 1000 * rho, 'E1V square 15 is far outside the rho box around a')
    OUT['e1v_centre15_minus_a_approx'] = [fl(diff15[0], 6), fl(diff15[1], 6)]
    for i in range(17):
        if i != 15:
            req(centre(E[i]) == p[i] and (E[i][2], E[i][3]) == fr[fk[i]], 'SAC17 = E1V except centre 15 (%d)' % i)

    # ---------- item 8: degree lemma controls ----------------------------------
    deg_sac = [sum(1 for j in range(17) if j != i and dot(sub(p[i], p[j]), sub(p[i], p[j])) < 2) for i in range(17)]
    deg_e1v = [sum(1 for j in range(17) if j != i and
                   dot(sub(centre(E[i]), centre(E[j])), sub(centre(E[i]), centre(E[j]))) < 2) for i in range(17)]
    req(max(deg_sac) <= 8 and max(deg_e1v) <= 8, 'degree <= 8 on SAC17 reference and E1V')
    req(all(dot(sub(p[i], p[j]), sub(p[i], p[j])) >= 1 for i, j in combinations(range(17), 2)), 'SAC17 centre distances >= 1')
    # union-of-graphs over a box is NOT bounded by 8 (why the prohibition matters):
    # moving centre (x,0), x in [0,9]; neighbours at (k, 6/5), k = 0..9.
    nb = [(F(k), F(6, 5)) for k in range(10)]
    req(all(dot(sub(u_, v_), sub(u_, v_)) >= 1 for u_, v_ in combinations(nb, 2)), 'union example: neighbours pairwise >= 1')
    union = set()
    for t in range(0, 901):
        x = F(t, 100)
        mv = sq(x, 0, 1, 0)
        req(all(sat_disjoint(mv, sq(c_[0], c_[1], 1, 0)) for c_ in nb), 'union example: every fixed x pair-realizable')
        close = [k for k, c_ in enumerate(nb) if dot(sub(c_, (x, F(0))), sub(c_, (x, F(0)))) < 2]
        req(len(close) <= 8, 'fixed-x degree <= 8')
        union |= set(close)
    req(len(union) == 10, 'union of neighbour graphs over the box has 10 > 8 members')
    # sharpness of the sqrt2 endpoint (near-45-degree rational frame) and of 1
    c45, s45 = half_angle_frame(F(41421356, 100000000))
    A45, B45 = sq(0, 0, c45, s45), sq(F(1414, 1000), 0, c45, s45)
    req(overlap_witness(A45, B45) is not None, 'distance 1.414 < sqrt2 can still overlap')
    Ax, Bx = sq(0, 0, 1, 0), sq(1, 0, 1, 0)
    req(overlap_witness(Ax, Bx) is None, 'distance 1: contact allowed')
    ct, st = half_angle_frame(F(1, 10 ** 4))
    req(overlap_witness(sq(0, 0, ct, st), Bx) is not None, 'distance 1 neighbour constrains orientation')
    OUT['degrees_sac17'] = deg_sac
    OUT['degrees_e1v'] = deg_e1v
    # cos(3 beta) with cos beta = 3/4
    cb = F(3, 4)
    req(4 * cb ** 3 - 3 * cb == F(-9, 16) and F(-9, 16) < F(-1, 2), 'cos(3 beta) = -9/16 < -1/2')

    # ---------- item 9: mandatory pieces --------------------------------------
    s0 = F(3937, 4000)
    req(s0 * (1 + EPS) < 1, 'core contained at every |alpha| <= eps')
    pieces = {i: (sq(p[i][0], p[i][1], 1, 0, s0) if i in near else ref[i]) for i in range(17)}
    for i, j in combinations(range(17), 2):
        req(sat_disjoint(pieces[i], pieces[j]) and overlap_witness(pieces[i], pieces[j]) is None, 'pieces disjoint')
    req(all(wall_margin(q, L) > 0 for q in pieces.values()), 'pieces contained')

    # ---------- Proposition 3 (elementary fixture) -----------------------------
    c, s, D = F(4, 5), F(3, 5), F(1199, 1000)
    r8 = F(1, 8192)
    l8 = 1 - 6 * r8
    w = c + s
    npl, nmi = (c, s), (-c, s)
    wp, bp = corner_wb(npl)
    wm_, bm = corner_wb(nmi)
    req(wp == wm_ == w and bp == -bm and bp != 0, 'fixture: same w, opposite b')
    fx = {
        'moving_axis_1': (1 + l8) / 2 - D * (c + EPS * s) - (1 + EPS) * r8,
        'moving_axis_2': (1 + l8) / 2 - D * (s + EPS * c) - (1 + EPS) * r8,
        'tangent': (1 + l8) / 2 - w * r8,
        'wrong_normal': D - w * r8,
        'weighted': w * CSTAR - (2 * D - l8 + 2 * s * r8),
    }
    req(fx['moving_axis_1'] == F(9525391, 327680000) and fx['moving_axis_2'] == F(86875279, 327680000),
        'fixture stated moving-axis differences')
    req(fx['weighted'] == F(973, 1024000), 'fixture weighted margin 973/1024000')
    req(all(x > 0 for x in fx.values()), 'fixture margins positive')
    cp, sp = half_angle_frame(F(1, 128))
    req((cp, sp) == (F(16383, 16385), F(256, 16385)), 'phi fixture frame')
    mov = sq(0, 0, 1, 0)
    right = sq(D * c, D * s, c, s)
    left = sq(-D * c, D * s, c, -s)
    Ap, Am = sq(0, 0, cp, sp), sq(0, 0, cp, -sp)
    req(margin(Ap, right, npl) == F(2123, 3277000) and margin(Am, left, nmi) == F(2123, 3277000),
        'fixture pair margins 2123/3277000')
    req(overlap_witness(Ap, right) is None and overlap_witness(Am, left) is None and overlap_witness(right, left) is None,
        'fixture pair realizations')
    req(overlap_witness(Ap, left) is not None and overlap_witness(Am, right) is not None, 'fixture swapped angles overlap')
    req(D - (1 + w * CSTAR - abs(c - s) * EPS) / 2 == F(1327, 2048000), 'fixture support lower bound margin')
    core = sq(0, 0, 1, 0, s0)
    req(overlap_witness(core, right) is None and overlap_witness(core, left) is None, 'fixture cores')
    req(common_sine_set((F(0), F(0)), [right, left], CSTAR) == [], 'fixture kernel empty at first pass')
    tr = lambda q: sq(q[0] + 2, q[1] + 1, q[2], q[3])
    req(all(wall_margin(tr(q), F(4)) >= 0 for q in (Ap, Am, right, left)), 'fixture fits [0,4]^2')
    OUT['fixture'] = {k: str(v) for k, v in fx.items()}

    # ---------- negative controls: E1 and Team B rational copy ----------------
    tb = json.loads((INP / 'e1_rational_at_V_teamb.json').read_text())
    req(tb == e1v, 'Team B e1_rational_at_V is the same packing as E1V')
    e1 = json.loads((INP / 'candidate_data_E1.json').read_text())
    U = F(e1['L'])
    ce = [(F(q['x']), F(q['y'])) for q in e1['squares']]
    req(len(ce) == 17 and U < L, 'E1 header, U < V')
    # Relative-vector test: any configuration in the excluded domain has
    # centres c3,c7,c15 with c3-c15 within 2 rho (per coordinate) of p3-a and
    # c7-c15 within 2 rho of p7-a. Check every ordered triple of E1 under the
    # 8 dihedral maps (translations cancel in differences).
    tgt3, tgt7 = sub(p[3], a), sub(p[7], a)
    dih = [lambda x, y: (x, y), lambda x, y: (-y, x), lambda x, y: (-x, -y), lambda x, y: (y, -x),
           lambda x, y: (x, -y), lambda x, y: (-x, y), lambda x, y: (y, x), lambda x, y: (-y, -x)]
    best = None
    for g in dih:
        for k in range(17):
            for i in range(17):
                for j in range(17):
                    if len({i, j, k}) < 3:
                        continue
                    d3 = g(*sub(ce[i], ce[k])); d7 = g(*sub(ce[j], ce[k]))
                    mis = max(abs(d3[0] - tgt3[0]), abs(d3[1] - tgt3[1]), abs(d7[0] - tgt7[0]), abs(d7[1] - tgt7[1]))
                    best = mis if best is None or mis < best else best
    req(best > 100 * rho, 'no dihedral copy of E1 has a triple near the excluded relative position')
    OUT['e1_min_relative_mismatch_approx'] = fl(best, 6)
    bestv = None
    Ec = [centre(q) for q in E]
    for g in dih:
        for k in range(17):
            for i in range(17):
                for j in range(17):
                    if len({i, j, k}) < 3:
                        continue
                    d3 = g(*sub(Ec[i], Ec[k])); d7 = g(*sub(Ec[j], Ec[k]))
                    mis = max(abs(d3[0] - tgt3[0]), abs(d3[1] - tgt3[1]), abs(d7[0] - tgt7[0]), abs(d7[1] - tgt7[1]))
                    bestv = mis if bestv is None or mis < bestv else bestv
    req(bestv > 100 * rho, 'same for E1V')
    OUT['e1v_min_relative_mismatch_approx'] = fl(bestv, 6)

    OUT['checks'] = N_CHECKS[0]
    (HERE / 'audit_results.json').write_text(json.dumps(OUT, indent=1) + '\n')
    print('SAC-AUDIT EXACT CHECKS PASS', N_CHECKS[0])


if __name__ == '__main__':
    main()
