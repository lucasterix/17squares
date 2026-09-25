"""q4repair-check: independent exact challenge of the B-012 q4repair diagnostic.
Own code. Fractions only for every decision. NO solver call of any kind.
Floats only for display and for the rationalization-size / convention probes (labelled).
Run: python -B qcheck_v1.py  (never -O). One child process at a time (git show).
"""
import hashlib, json, math, os, subprocess, sys, time
from fractions import Fraction as F
from itertools import combinations

T0c = time.process_time(); T0e = time.monotonic()
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
Q = os.path.join(HERE, '..', 'q4repair')
PIN = '76525b120834d6d7d3cbc2a3adeb1a0b07164866'
SP = 'teams/team-b/runs/20260925-01/snredock/stages/stageP/'
out = {'schema': 'q4repair_check_v1', 'checks': {}}
def need(c, msg):
    if not c:
        raise RuntimeError('CHECK FAILED: ' + msg)
def rec(name, val):
    out['checks'][name] = val
def gitshow(path):
    r = subprocess.run(['git', '-C', REPO, 'show', PIN + ':' + path], capture_output=True)
    if r.returncode != 0:
        raise RuntimeError('git show failed ' + path)
    return r.stdout
def sha(b): return hashlib.sha256(b).hexdigest()

# ---- 1h. pinned inputs
bp_b = gitshow(SP + 'BEST_P2.json'); rc_b = gitshow(SP + 'records/P2-019.json')
inst_b = open(os.path.join(Q, 'INSTANCE.json'), 'rb').read(); inst = json.loads(inst_b)
need(sha(bp_b) == inst['source']['best_p2']['sha256'], 'BEST_P2 sha')
need(sha(rc_b) == inst['source']['record']['sha256'], 'record sha')
bp = json.loads(bp_b); rc = json.loads(rc_b)
need(bp['best']['id'] == 'P2-019' and bp['best']['record_sha256'] == sha(rc_b), 'best->record')
need(rc['job']['id'] == 'P2-019' and rc['best']['E_is_zero'] is False and rc['rigid_zero_overlap'] is False, 'failure state')
cfa = rc['config_for_admission']['squares']; exp = rc['best']['expanded']
need(len(exp) == 17 and all([s['x'], s['y'], s['theta']] == e for s, e in zip(cfa, exp)), 'cfa==expanded')
V = F(inst['V']); need(V == F(11689, 2500) and V > F(rc['job']['L']), 'V')
rec('1h_pinned_inputs', {'best_p2_sha256': sha(bp_b), 'record_sha256': sha(rc_b), 'same_state': True,
    'instance_sha256': sha(inst_b), 'V': str(V), 'job_L': rc['job']['L'], 'V_minus_jobL': str(V - F(rc['job']['L']))})

# ---- 1a/1b. frames: own rationalization check
fr = inst['float_to_rational_changes']; need(len(fr) == 17, '17 rows')
sq = []; maxd = 0.0; tie_margin = 1.0
for i, (e, r) in enumerate(zip(exp, fr)):
    need(r['index'] == i and r['x'] == e[0] and r['y'] == e[1] and r['theta_frozen'] == e[2], 'row %d strings' % i)
    x, y = F(e[0]), F(e[1])                      # exact decimal -> Fraction, no change
    t = F(r['t']); c = (1 - t * t) / (1 + t * t); s = 2 * t / (1 + t * t)
    need(F(r['cos']) == c and F(r['sin']) == s, 'frame formula %d' % i)
    need(c * c + s * s == 1, 'unit %d' % i)
    need(t.denominator in (1, 2, 4, 5, 8, 10) or (10**9) % t.denominator == 0, 't grid %d' % i)
    th = float(e[2]); k = math.floor(th / (math.pi / 2)); phi = th - k * (math.pi / 2)
    need(k == r['quarter_turns_removed'], 'quarter turns %d' % i)
    scaled = math.tan(phi / 2) * 1e9                 # float probe of the rounding rule
    need(abs(scaled - float(t * 10**9)) <= 0.5 + 1e-4, 'rounding %d' % i)
    tie_margin = min(tie_margin, abs(abs(scaled - float(t * 10**9)) - 0.5))
    d = abs(2 * math.atan(float(t)) - phi); maxd = max(maxd, d)
    sq.append((x, y, c, s))
rec('1ab_frames', {'all_exactly_unit': True, 'formula_matches': True, 'centres_unchanged': True,
    'max_angle_change_rad_float': maxd, 'reported_bound': inst['max_angle_change_bound_rad'],
    'min_distance_of_scaled_tan_from_rounding_tie': tie_margin,
    'distinct_t': sorted({r['t'] for r in fr})})
need(maxd <= 9.5e-10, 'angle change bound')

# ---- exact geometry
def hw(c, s): return (abs(c) + abs(s)) / 2        # axis half-extent of a unit square
def wall_clear(q):
    x, y, c, s = q; h = hw(c, s)
    return min(x - h, V - x - h, y - h, V - y - h)
def proj(q, ax):
    x, y, c, s = q; m = ax[0] * x + ax[1] * y
    r = (abs(ax[0] * c + ax[1] * s) + abs(-ax[0] * s + ax[1] * c)) / 2
    return m - r, m + r
def sat(a, b):
    """max over the 4 unit edge normals of the separation (positive=gap, 0=contact, negative=all overlap)."""
    best = None
    for q in (a, b):
        for ax in ((q[2], q[3]), (-q[3], q[2])):
            lo1, hi1 = proj(a, ax); lo2, hi2 = proj(b, ax)
            g = max(lo2 - hi1, lo1 - hi2)
            best = g if best is None or g > best else best
    return best

# ---- 1c/1e. containment
wc = [wall_clear(q) for q in sq]
kept = [i for i in range(17) if wc[i] >= 0]; disc = [i for i in range(17) if wc[i] < 0]
need(kept == inst['containment']['kept'] and disc == [d['index'] for d in inst['containment']['discarded']], 'containment sets')
rec('1ce_containment', {'kept': kept, 'discarded': disc,
    'discarded_violation_float': {i: float(-wc[i]) for i in disc},
    'min_kept_clearance': str(min(wc[i] for i in kept)), 'min_kept_clearance_float': float(min(wc[i] for i in kept))})

# ---- 1d/1f. overlap graph (own SAT)
gap = {}; edges = []
for i, j in combinations(kept, 2):
    g = sat(sq[i], sq[j]); gap[(i, j)] = g
    if g < 0: edges.append([i, j])
need(edges == inst['overlap_graph']['edges'], 'edges')
need(sorted(inst['overlap_graph']['vertices']) == kept, 'vertices')
# convention probe (float): record worst pair (5,14) penetration vs residual_pair
def fl(q, sgn): return (float(q[0]), float(q[1]), float(q[2]), sgn * float(q[3]))
def satf(a, b):
    best = -1e9
    for q in (a, b):
        for ax in ((q[2], q[3]), (-q[3], q[2])):
            def pr(z):
                m = ax[0] * z[0] + ax[1] * z[1]; r = (abs(ax[0] * z[2] + ax[1] * z[3]) + abs(-ax[0] * z[3] + ax[1] * z[2])) / 2
                return m - r, m + r
            l1, h1 = pr(a); l2, h2 = pr(b); best = max(best, l2 - h1, l1 - h2)
    return best
wp = rc['best']['worst_pair']
probe = {'worst_pair': wp, 'residual_pair': rc['best']['residual_pair'],
         'sat_sep_plus_theta': satf(fl(sq[wp[0]], 1), fl(sq[wp[1]], 1)),
         'sat_sep_minus_theta': satf(fl(sq[wp[0]], -1), fl(sq[wp[1]], -1))}
bb = [min(float(q[0] - hw(q[2], q[3])) for q in sq), min(float(q[1] - hw(q[2], q[3])) for q in sq),
      max(float(q[0] + hw(q[2], q[3])) for q in sq), max(float(q[1] + hw(q[2], q[3])) for q in sq)]
probe['bbox_own'] = bb; probe['bbox_record'] = rc['best']['bbox']
rec('1f_overlap_graph', {'edges': edges, 'edge_depth_float': {str(tuple(e)): float(-gap[tuple(e)]) for e in edges},
    'min_nonedge_sep': str(min(g for g in gap.values() if g >= 0)),
    'min_nonedge_sep_float': float(min(g for g in gap.values() if g >= 0)),
    'convention_probe_float': probe})

# ---- 1g. maximum independent set, exhaustive
E = set(map(tuple, edges)); n = len(kept); best = []; alpha = -1
for mask in range(1 << n):
    S = [kept[k] for k in range(n) if mask >> k & 1]
    if any((a, b) in E for a, b in combinations(S, 2)): continue
    if len(S) > alpha: alpha, best = len(S), [S]
    elif len(S) == alpha: best.append(S)
best.sort(); chosen = best[0]
need(alpha == inst['mis']['alpha'] and len(best) == inst['mis']['number_of_maximum_independent_sets'], 'alpha')
need(chosen == inst['mis']['chosen_indices'], 'chosen MIS')
rec('1g_mis', {'alpha': alpha, 'all_maximum_sets': best, 'chosen_lexfirst': chosen,
    'removed': sorted(set(range(17)) - set(chosen))})

# ---- 2. instance/contract
qi_b = open(os.path.join(Q, 'q4_input.json'), 'rb').read(); qi = json.loads(qi_b)
need(qi == inst['q4_input'], 'q4_input == INSTANCE.q4_input')
ec = json.load(open(os.path.join(Q, 'extension_call.json')))
need(sha(qi_b) == ec['q4_input_sha256'], 'q4_input sha')
need(inst['q4_obstacle_to_record_index'] == chosen, 'obstacle map')
def isstr(v): return isinstance(v, str)
need(isstr(qi['L']) and F(qi['L']) == V and isstr(qi['moving_side']) and F(qi['moving_side']) == 1, 'L/side')
obs = []
for o, i in zip(qi['obstacles'], chosen):
    need(all(isstr(o[k]) for k in ('x', 'y', 'cos', 'sin', 'side')) and F(o['side']) == 1, 'strings/side')
    q = (F(o['x']), F(o['y']), F(o['cos']), F(o['sin'])); need(q == sq[i], 'obstacle %d = record %d' % (len(obs), i))
    need(q[2] ** 2 + q[3] ** 2 == 1, 'unit'); obs.append(q)
need('centre_box' not in qi and set(qi) == {'L', 'moving_side', 'obstacles'}, 'no box, no extra keys')
oc = min(wall_clear(q) for q in obs); og = min(sat(a, b) for a, b in combinations(obs, 2))
need(oc >= 0 and og >= 0, 'obstacles contained & disjoint')
rec('2_contract', {'rational_strings': True, 'L_eq_V': True, 'moving_side': '1', 'unit_frames': True,
    'obstacles_contained_min_clear_float': float(oc), 'obstacles_disjoint_min_sat_sep_float': float(og),
    'obstacle_contacts': sum(1 for a, b in combinations(obs, 2) if sat(a, b) == 0), 'centre_box': None})

# ---- 3. witness re-check (no solver)
so_b = open(os.path.join(Q, 'solver_output.json'), 'rb').read(); so = json.loads(so_b)
need(sha(so_b) == ec['solver_output_sha256'], 'solver_output sha')
w = so['witness']; need(so['status'] == 'feasible' and so['complete'] is True, 'status')
qq = F(w['q']); wc_, ws_ = F(w['cos']), F(w['sin'])
need(wc_ == (1 - qq * qq) / (1 + qq * qq) and ws_ == 2 * qq / (1 + qq * qq) and wc_ ** 2 + ws_ ** 2 == 1, 'witness frame')
W = (F(w['x']), F(w['y']), wc_, ws_)
wcl = wall_clear(W); wg = [sat(W, q) for q in obs]
need(wcl >= 0 and min(wg) >= 0, 'witness valid')
xs = W[0] - hw(W[2], W[3]); ye = W[1] + hw(W[2], W[3])
rec('3_witness', {'pose': [w['x'], w['y'], w['cos'], w['sin']], 'wall_clear': str(wcl),
    'left_edge': str(xs), 'top_edge_minus_V': str(ye - V), 'min_sat_sep': str(min(wg)),
    'min_sat_sep_float': float(min(wg)), 'argmin_obstacle': wg.index(min(wg)),
    'zero_sep_obstacles': [k for k, g in enumerate(wg) if g == 0],
    'vs_discarded_float': {i: float(sat(W, sq[i])) for i in sorted(set(range(17)) - set(chosen))},
    'total_exactly_packed': len(obs) + 1})
out['cpu_s'] = time.process_time() - T0c; out['elapsed_s'] = time.monotonic() - T0e
s = json.dumps(out, indent=1, sort_keys=True)
with open(os.path.join(HERE, 'check_result.json'), 'w', newline='\n') as f: f.write(s + '\n')
print(s)
