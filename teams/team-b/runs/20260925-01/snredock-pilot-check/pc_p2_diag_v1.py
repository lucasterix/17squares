"""snredock-pilot-check: is the P2 failure an implementation fault?  Read-only diagnostics (non-author; stdlib; never -O).

FLOAT / DISCOVERY diagnostics only (no mathematical statement):
  D1  initial states of all 200 Stage-P records against the preregistered distributions (bounds and D4 use):
      P1: d = 0, |phi| <= 0.05, |X - g_x|, |Y - g_y| <= 0.05;  P2: X, Y in [0, L], phi in [0, pi/2), d in 0..7
      (histogram of d and a coarse uniformity summary of X, Y, phi).
  D2  improving-move counts and found_at_step recounted from the records' traces.
  D3  how far each P2 best state is from E1V (label-free, 8 container symmetries): for each symmetry the largest
      nearest-neighbour centre distance from the state's squares to E1V's squares (a LOWER bound for the bottleneck
      matching distance), and the number of squares within 0.05 of an E1V square with frame angle within 0.05 (mod pi/2).
Writes pc_p2_diag_v1.json.  Replay: python pc_p2_diag_v1.py
"""
import json, math, os, statistics, sys
from fractions import Fraction as F

if not __debug__:
    raise SystemExit('never run with -O')
HERE = os.path.dirname(os.path.abspath(__file__))
SN = os.path.normpath(os.path.join(HERE, '..', 'snredock'))
H = math.pi / 2
pieces = json.load(open(os.path.join(SN, 'pieces_E1V_v1.json'), encoding='utf-8'))
G = [(float(g['gx_f']), float(g['gy_f'])) for g in pieces['groups']]
recs = {}
for fn in sorted(os.listdir(os.path.join(SN, 'stages', 'stageP', 'records'))):
    recs[fn[:-5]] = json.load(open(os.path.join(SN, 'stages', 'stageP', 'records', fn), encoding='utf-8'))
problems = []
# D1
p2x, p2p, dh = [], [], [0] * 8
for sid, r in recs.items():
    L = float(r['job']['L'])
    p = [float(v) for v in r['initial']['params']]
    d = r['initial']['d']
    for q in range(6):
        X, Y, ph = p[3 * q:3 * q + 3]
        if sid.startswith('P1'):
            if not (d[q] == 0 and abs(ph) <= 0.05 and abs(X - G[q][0]) <= 0.05 + 1e-15 and abs(Y - G[q][1]) <= 0.05 + 1e-15):
                problems.append(f'{sid}: P1 initial group {q} outside the preregistered perturbation')
        else:
            if not (0 <= X <= L and 0 <= Y <= L and 0 <= ph < H and 0 <= d[q] <= 7):
                problems.append(f'{sid}: P2 initial group {q} outside the preregistered range')
            p2x += [X / L, Y / L]
            p2p.append(ph / H)
            dh[d[q]] += 1
d1 = {'P2_d_histogram_600_draws': dh, 'P2_XY_over_L_mean': statistics.fmean(p2x), 'P2_XY_over_L_quartiles': statistics.quantiles(p2x, n=4),
      'P2_phi_over_halfpi_mean': statistics.fmean(p2p), 'P2_phi_quartiles': statistics.quantiles(p2p, n=4)}
# D2
moves, found = {}, []
for sid, r in recs.items():
    if sid.startswith('P2'):
        for t in r['trace'][1:]:
            moves[t['move']] = moves.get(t['move'], 0) + 1
        found.append(r['best']['found_at_step'])
d2 = {'improving_moves_P2': moves, 'found_at_step_median': statistics.median(found), 'found_at_step_ge_150': sum(1 for f in found if f >= 150),
      'P1_steps_max': max(r['steps'] for s, r in recs.items() if s.startswith('P1'))}
# D3
e1 = json.load(open(os.path.join(SN, 'inputs', 'e1_rational_at_V.json'), encoding='utf-8'))
E = [(float(F(s['x'])), float(F(s['y'])), math.atan2(float(F(s['sin'])), float(F(s['cos'])))) for s in e1['squares']]


def angd(a, b):
    x = abs(math.fmod(a - b, H))
    return min(x, H - x)


def img(P, L, g):
    sw, fx, fy = g
    o = []
    for x, y, t in P:
        if sw:
            x, y = y, x
        if fx:
            x = L - x
        if fy:
            y = L - y
        o.append((x, y, -t if (sw + fx + fy) % 2 else t))
    return o


d3 = []
for sid, r in recs.items():
    if not sid.startswith('P2'):
        continue
    L = float(r['job']['L'])
    P = [tuple(float(v) for v in row) for row in r['best']['expanded']]
    best = None
    for g in [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]:
        Q = img(P, L, g)
        nn = [min(math.hypot(x - u, y - v) for (u, v, w) in E) for (x, y, t) in Q]
        close = sum(1 for (x, y, t) in Q if any(math.hypot(x - u, y - v) <= 0.05 and angd(t, w) <= 0.05 for (u, v, w) in E))
        cand = (max(nn), -close, g)
        best = cand if best is None or cand < best else best
    d3.append({'id': sid, 'E': float(r['best']['E']), 'max_nn_dist_to_E1V': best[0], 'n_squares_docked_like_E1V': -best[1]})
d3.sort(key=lambda z: z['max_nn_dist_to_E1V'])
out = {'tool': 'pc_p2_diag_v1.py', 'label': 'float discovery diagnostics only', 'D1': d1, 'D2': d2,
       'D3_min_max_nn_dist': d3[0]['max_nn_dist_to_E1V'], 'D3_closest5': d3[:5],
       'D3_max_squares_docked_like_E1V': max(z['n_squares_docked_like_E1V'] for z in d3),
       'D3_median_max_nn_dist': statistics.median(z['max_nn_dist_to_E1V'] for z in d3),
       'problems': problems, 'PASS': not problems}
with open(os.path.join(HERE, 'pc_p2_diag_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, indent=1)
    f.write('\n')
print(json.dumps(out, indent=1))
sys.exit(0 if not problems else 1)
