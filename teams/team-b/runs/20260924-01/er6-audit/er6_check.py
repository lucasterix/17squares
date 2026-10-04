"""er6_check.py -- non-author exact audit checker for master ER6 (Team B er6-audit).

Usage (from this directory, Python 3.12 stdlib, never with -O):
    python er6_check.py main       # item 5: five bounds, both own methods, master interval comparison
    python er6_check.py controls   # item 6: seven-obstacle controls, corridor, toy boundary cases
    python er6_check.py mutations  # item 6: boundary/obstacle/rho/phase mutations
    python er6_check.py lines      # item 7: exact whole-container vertical/horizontal TI counts
Each subcommand writes out_<name>.json and prints a final PASS line; any failure raises.
Inputs: inputs/e1v.json (byte copy of origin/main research/master/new-routes-20260924/inputs/e1v.json,
sha256 80517f41..., identical to Team B lp-branch/e1_rational_at_V.json at 532630f) and, for the
comparison only, inputs/robust_erosion_result.json / inputs/line_comparison.json (master outputs,
read as data).  No master code is imported.
"""
import sys, json, hashlib
from fractions import Fraction as F
from pathlib import Path
import er6_lib as G
from er6_lib import need, AuditError

HERE = Path(__file__).resolve().parent
V = F(11689, 2500)
B = F(64, 65)
RHO = F(1, 128)
S = [0, 3, 4, 5, 7, 8, 13]
CASES = [(0, F(1, 4)), (4, F(1, 4)), (5, F(0)), (8, F(0)), (13, F(1, 4))]
E1V_SHA = '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70'
FR = (F(320868544865, 501219115393), F(385050618168, 501219115393))
FR7 = (F(376373021103, 468959811665), F(279761780704, 468959811665))
TEX_TABLE = {0: ('323953503/100000000', '338809409/100000000'),
             3: ('20605337/12500000', '105527819/50000000'),
             4: ('155200601/50000000', '209517403/100000000'),
             5: ('99284683/25000000', '270424259/100000000'),
             7: ('143047777/100000000', '337254429/100000000'),
             8: ('29837341/12500000', '279681897/100000000'),
             13: ('58752181/25000000', '13904737/10000000')}

def load_e1v():
    raw = (HERE/'inputs'/'e1v.json').read_bytes()
    need(hashlib.sha256(raw).hexdigest() == E1V_SHA, 'e1v.json bytes differ from pinned sha256')
    d = json.loads(raw.decode('utf-8'))
    need(F(d['L']) == V, 'E1V side is not V')
    sq = [{k: F(q[k]) for k in ('x', 'y', 'cos', 'sin')} for q in d['squares']]
    need(len(sq) == 17, '17 squares expected')
    for i, q in enumerate(sq):
        need(q['cos']**2 + q['sin']**2 == 1, 'frame not unit: %d' % i)
    tilted = [i for i, q in enumerate(sq) if q['sin'] != 0]
    need(tilted == S, 'tilted index set is not S')
    for i in S:
        need((sq[i]['x'], sq[i]['y']) == tuple(map(F, TEX_TABLE[i])), 'tex table centre mismatch %d' % i)
        need((sq[i]['cos'], sq[i]['sin']) == (FR7 if i == 7 else FR), 'tex frame mismatch %d' % i)
    for i in range(17):
        if i not in S:
            need((sq[i]['cos'], sq[i]['sin']) == (1, 0), 'axis square frame')
    return sq

def obstacle_polys(sq, idx, side):
    return [G.square_vertices(sq[i]['x'], sq[i]['y'], sq[i]['cos'], sq[i]['sin'], side) for i in idx]

def formula8_check(sq, idx, side, b):
    """Check the master's half-width formula (8) against the hull-built Minkowski sum."""
    for i in idx:
        x, y, c, t = sq[i]['x'], sq[i]['y'], sq[i]['cos'], sq[i]['sin']
        O = G.square_vertices(x, y, c, t, side)
        M = G.minkowski(O, G.axis_square(F(0), F(0), b))
        w = abs(c) + abs(t)
        dirs = [((F(1), F(0)), (side*w + b)/2), ((F(0), F(1)), (side*w + b)/2),
                ((c, t), (side + b*w)/2), ((-t, c), (side + b*w)/2)]
        for (nx, ny), hw in dirs:
            for sg in (1, -1):
                sup = max(sg*(nx*(v[0]-x) + ny*(v[1]-y)) for v in M)
                need(sup == hw, 'formula (8) support value mismatch at obstacle %d' % i)
        normals = [(F(1), F(0)), (F(0), F(1)), (c, t), (-t, c)]
        for (nx, ny, h) in G.halfplanes_of(M):
            need(any(nx*m[1] - ny*m[0] == 0 for m in normals), 'hull edge normal outside formula (8) set')
    return True

def strips_for(alpha, b, lo, hi):
    k0 = (lo - alpha)//b
    k1 = (hi - alpha)//b
    out = []
    for k in range(int(k0), int(k1)+1):
        a, z = alpha + k*b, alpha + (k+1)*b
        out.append((a, z, max(a, lo), min(z, hi)))
    return out

def bound_for(regions, alpha, b, lo, hi, method='sweep'):
    res = []
    for (a, z, x0, x1) in strips_for(alpha, b, lo, hi):
        if method == 'sweep':
            Y = G.sweep_projection(x0, x1, lo, hi, regions)
        else:
            Y, _ = G.clip_projection(x0, x1, lo, hi, regions)
        pts = G.greedy_points(Y, b)
        G.nu_bruteforce_check(Y, b, pts)
        res.append({'strip': (a, z), 'x': (x0, x1), 'Y': Y, 'pts': pts, 'cap': len(pts)})
    return sum(r['cap'] for r in res), res

def witness_ok(x, y, b, obst, lo, hi):
    need(lo <= x <= hi and lo <= y <= hi, 'witness outside container centre box')
    core = G.axis_square(x, y, b)
    for O in obst:
        need(G.sat_interiors_disjoint(core, O), 'witness core overlaps an obstacle')
    return True

def fs(v):
    return str(v)

def cmd_main():
    sq = load_e1v()
    a = 1 - 8*RHO
    need(a == F(15, 16), 'inner side')
    master = json.loads((HERE/'inputs'/'robust_erosion_result.json').read_text(encoding='utf-8'))
    mcases = {c['omitted_index']: c for c in master['cases']}
    lo, hi = B/2, V - B/2
    out = []
    for r, alpha in CASES:
        keep = [i for i in S if i != r]
        formula8_check(sq, keep, a, B)
        obst = obstacle_polys(sq, keep, a)
        regions = [G.forbidden_centres(O, B) for O in obst]
        nS, resS = bound_for(regions, alpha, B, lo, hi, 'sweep')
        nC, resC = bound_for(regions, alpha, B, lo, hi, 'clip')
        need([x['Y'] for x in resS] == [x['Y'] for x in resC], 'own sweep and own clip projections differ, case %d' % r)
        mc = mcases[r]
        need(mc['obstacle_indices'] == keep and F(mc['phase']) == alpha and F(mc['rho']) == RHO
             and F(mc['inner_side']) == a and F(mc['near_axis_core_side']) == B, 'master case metadata mismatch')
        need(len(mc['strips']) == len(resS), 'strip count differs from master')
        for ms, mine in zip(mc['strips'], resS):
            need(tuple(map(F, ms['strip'])) == mine['strip'], 'strip bounds differ from master')
            need([tuple(map(F, iv)) for iv in ms['projection']] == mine['Y'], 'projection intervals differ from master')
            need([F(p) for p in ms['greedy_points']] == mine['pts'], 'greedy points differ from master')
        # witnesses: every greedy height is realised by an actual admissible core centre
        for s in resS:
            for y in s['pts']:
                x = G.free_x_at(y, s['x'][0], s['x'][1], regions)
                need(x is not None, 'greedy height not realised')
                witness_ok(x, y, B, obst, lo, hi)
        caps = [s['cap'] for s in resS]
        need(nS == nC == 10, 'bound is not 10 in case %d' % r)
        degenerate = [(fs(l), fs(h)) for s in resS for (l, h) in s['Y'] if l == h]
        out.append({'omitted': r, 'phase': fs(alpha), 'capacities': caps, 'bound': nS,
                    'projections': [[(fs(l), fs(h)) for (l, h) in s['Y']] for s in resS],
                    'degenerate_projection_components': degenerate,
                    'matches_master_intervals_and_greedy_points': True})
        print('case omit', r, 'alpha', alpha, 'caps', caps, 'bound', nS, 'point components', len(degenerate), flush=True)
    res = {'status': 'ER6_BOUNDS_RECOMPUTED', 'V': fs(V), 'b': fs(B), 'rho': fs(RHO), 'inner_side': '15/16', 'cases': out}
    (HERE/'out_main.json').open('w', encoding='utf-8', newline='\n').write(json.dumps(res, indent=1) + '\n')
    print('MAIN PASS: all five bounds = 10; own sweep == own clip == master intervals/greedy points')

def seven_obstacle_control(sq, b, alphas):
    obst = obstacle_polys(sq, S, F(1))
    regions = [G.forbidden_centres(O, b) for O in obst]
    lo, hi = b/2, V - b/2
    axis = [i for i in range(17) if i not in S]
    for i in axis:
        x, y = sq[i]['x'], sq[i]['y']
        need(all(not G.in_open(R, (x, y)) for R in regions), 'admitted centre forbidden (b=%s)' % b)
        witness_ok(x, y, b, obst, lo, hi)
    rows = []
    for alpha in alphas:
        n, res = bound_for(regions, alpha, b, lo, hi, 'clip')
        need(n >= 10, 'seven-obstacle control excluded the admitted construction')
        # check the ten admitted centres fall into strips whose Y contains their heights
        for i in axis:
            x, y = sq[i]['x'], sq[i]['y']
            s = [s for s in res if s['strip'][0] <= x < s['strip'][1]]
            need(len(s) == 1 and any(l <= y <= h for (l, h) in s[0]['Y']), 'admitted centre height outside Y_k')
        rows.append((fs(alpha), n, [s['cap'] for s in res]))
    n0, res0 = bound_for(regions, F(0), b, lo, hi, 'sweep')
    n0c, res0c = bound_for(regions, F(0), b, lo, hi, 'clip')
    need([s['Y'] for s in res0] == [s['Y'] for s in res0c], 'seven-obstacle sweep/clip mismatch')
    return rows

def cmd_controls():
    sq = load_e1v()
    out = {}
    alphas = [F(k, 20) for k in range(20)]
    for b in (F(1), B):
        rows = seven_obstacle_control(sq, b, alphas)
        out['seven_obstacles_b=' + fs(b)] = rows
        print('seven obstacles b', b, 'min bound over 20 phases', min(r[1] for r in rows), flush=True)
    # E1V with the six inner obstacles of each case: ten admitted centres remain admissible
    lo, hi = B/2, V - B/2
    for r, alpha in CASES:
        keep = [i for i in S if i != r]
        obst = obstacle_polys(sq, keep, F(15, 16))
        for i in range(17):
            if i in S:
                continue
            witness_ok(sq[i]['x'], sq[i]['y'], B, obst, lo, hi)
    out['e1v_ten_centres_admissible_in_all_five_cases'] = True
    # slanted corridor 0<=x<=1, x<=y<=x+1 inside container [0,1]x[0,2]
    Tlow = [(F(0), F(0)), (F(1), F(0)), (F(1), F(1))]
    Thigh = [(F(0), F(1)), (F(1), F(2)), (F(0), F(2))]
    regs = [G.forbidden_centres(T, F(1)) for T in (Tlow, Thigh)]
    Y = G.sweep_projection(F(1, 2), F(1, 2), F(1, 2), F(3, 2), regs)
    Yc, _ = G.clip_projection(F(1, 2), F(1, 2), F(1, 2), F(3, 2), regs)
    need(Y == [] and Yc == [], 'corridor erosion not empty')
    # its integrated vertical line capacity: obstacles are the two triangles in container [0,1]x[0,2]
    lc = corridor_line_capacity()
    need(lc == 1, 'corridor vertical line capacity is not 1')
    out['corridor'] = {'unit_centre_set_empty_sweep': True, 'unit_centre_set_empty_clip': True, 'vertical_line_capacity': fs(lc)}
    print('corridor: centre set empty (both methods), vertical line capacity', lc, flush=True)
    # toy cases for boundary components: point and segment centre sets
    toy = toy_boundary_cases()
    out['toy_boundary'] = toy
    (HERE/'out_controls.json').open('w', encoding='utf-8', newline='\n').write(json.dumps(out, indent=1) + '\n')
    print('CONTROLS PASS')

def corridor_line_capacity():
    # rectangle container [0,1]x[0,2]; line capacity counts vertical chords of the free set
    # free chord at x in (0,1) is [x, x+1]: length 1 -> floor(1/1)=1; integral over [0,1] = 1
    Tlow = [(F(0), F(0)), (F(1), F(0)), (F(1), F(1))]
    Thigh = [(F(0), F(1)), (F(1), F(2)), (F(0), F(2))]
    # use line_capacity on container height 2 but width 1: emulate by integrating over x in [0,1]
    tot = F(0)
    xs = [F(0), F(1)]
    p, q = xs
    cp_low = (F(0), F(0)); cq_low = (F(0), F(1))      # chords of Tlow at x=0 and x=1
    cp_high = (F(1), F(2)); cq_high = (F(2), F(2))    # chords of Thigh at x=0 and x=1
    need(G.chord(Tlow, F(1, 2)) == (F(0), F(1, 2)) and G.chord(Thigh, F(1, 2)) == (F(3, 2), F(2)), 'corridor chords')
    tot += G.int_floor_affine(cp_high[0] - cp_low[1], cq_high[0] - cq_low[1], p, q, F(1))
    return tot

def toy_boundary_cases():
    res = {}
    one = F(1)
    # (a) point component: container [0,3]x[0,1], obstacles [0,1]^2 and [2,3]x[0,1]; centre set = {(3/2,1/2)}
    O1 = G.axis_square(F(1, 2), F(1, 2), 1); O2 = G.axis_square(F(5, 2), F(1, 2), 1)
    regs = [G.forbidden_centres(O, one) for O in (O1, O2)]
    Y = G.sweep_projection(F(1, 2), F(5, 2), F(1, 2), F(1, 2), regs)
    Yc, _ = G.clip_projection(F(1, 2), F(5, 2), F(1, 2), F(1, 2), regs)
    need(Y == [(F(1, 2), F(1, 2))] and Yc == Y, 'toy point component')
    Ynd, _ = G.clip_projection(F(1, 2), F(5, 2), F(1, 2), F(1, 2), regs, keep_degenerate=False)
    need(Ynd == [], 'toy: dropping degenerate pieces should lose the point')
    Ycl = closed_sweep(F(1, 2), F(5, 2), F(1, 2), F(1, 2), regs)
    need(Ycl == [], 'toy: closing forbidden sets should lose the contact point')
    res['point_component'] = {'open_convention_capacity': 1, 'drop_degenerate_capacity': 0, 'closed_forbidden_capacity': 0}
    # (b) segment component: container [0,3]x[0,2], obstacles [0,1]x[0,2], [2,3]x[0,2]; centres x=3/2, y in [1/2,3/2]
    O1 = [(F(0), F(0)), (F(1), F(0)), (F(1), F(2)), (F(0), F(2))]
    O2 = [(F(2), F(0)), (F(3), F(0)), (F(3), F(2)), (F(2), F(2))]
    regs = [G.forbidden_centres(O, one) for O in (O1, O2)]
    Y = G.sweep_projection(F(1, 2), F(5, 2), F(1, 2), F(3, 2), regs)
    Yc, _ = G.clip_projection(F(1, 2), F(5, 2), F(1, 2), F(3, 2), regs)
    need(Y == [(F(1, 2), F(3, 2))] and Yc == Y, 'toy segment component')
    need(len(G.greedy_points(Y, one)) == 2, 'toy segment capacity 2')
    Ynd, _ = G.clip_projection(F(1, 2), F(5, 2), F(1, 2), F(3, 2), regs, keep_degenerate=False)
    need(Ynd == [], 'toy segment: dropping degenerate loses it')
    res['segment_component'] = {'open_convention_capacity': 2, 'drop_degenerate_capacity': 0}
    # (c) strip-boundary: centre segment exactly on a strip boundary x=3/2 with strips [1/2,3/2),[3/2,5/2)
    for (x0, x1, expect) in ((F(1, 2), F(3, 2), 2), (F(3, 2), F(5, 2), 2)):
        Y = G.sweep_projection(x0, x1, F(1, 2), F(3, 2), regs)
        need(len(G.greedy_points(Y, one)) == expect, 'closed-strip projection must see boundary segment')
    Yopen = open_strip_sweep(F(1, 2), F(3, 2), F(1, 2), F(3, 2), regs)
    need(Yopen == [], 'open strip loses boundary segment')
    res['strip_boundary_segment'] = {'closed_strip_left': 2, 'closed_strip_right': 2, 'open_strip_left': 0,
                                     'note': 'half-open assignment [1/2,3/2),[3/2,5/2) puts both actual centres in the right strip; closed projections count them in both (safe overcount); an open-strip projection of the left strip loses them (unsafe only if the half-open convention put them there)'}
    return res

def _crit_heights(x0, x1, y0, y1, regions):
    ys = set([y0, y1])
    rows = [row for r in regions for row in r[1]] + [(F(1), F(0), x0), (F(1), F(0), x1)]
    for i in range(len(rows)):
        for j in range(i+1, len(rows)):
            a1, b1, c1 = rows[i]; a2, b2, c2 = rows[j]
            det = a1*b2 - a2*b1
            if det:
                y = (a1*c2 - a2*c1)/det
                if y0 < y < y1:
                    ys.add(y)
    return sorted(ys)

def _closed_slice(r, y):
    lo = None; hi = None
    for (nx, ny, h) in r[1]:
        if nx == 0:
            if ny*y > h:
                return None
        elif nx > 0:
            v = (h - ny*y)/nx; hi = v if hi is None or v < hi else hi
        else:
            v = (h - ny*y)/nx; lo = v if lo is None or v > lo else lo
    return (lo, hi) if lo <= hi else None

def closed_sweep(x0, x1, y0, y1, regions):
    """UNSAFE mutation: forbidden regions taken CLOSED (contact forbidden).
    y is kept iff [x0,x1] is not covered by the closed slices."""
    def free(y):
        iv = [s for s in (_closed_slice(r, y) for r in regions) if s is not None]
        cur = x0
        while True:
            cont = [hi for lo, hi in iv if lo <= cur <= hi]
            if not cont:
                return True
            reach = max(cont)
            if reach >= x1:
                return False
            if reach == cur:
                return True
            cur = reach
    ys = _crit_heights(x0, x1, y0, y1, regions)
    parts = [(y, y) for y in ys if free(y)]
    for a, c in zip(ys, ys[1:]):
        if free((a+c)/2):
            parts.append((a, c))
    return G.merge_closed(parts)

def open_strip_sweep(x0, x1, y0, y1, regions):
    """UNSAFE mutation: only centres with x0 < x < x1 are projected (then closed)."""
    def free(y):
        sl = [s for s in (G.slice_open(r, y) for r in regions) if s is not None]
        if not x0 < x1:
            return False
        cont = [hi for lo, hi in sl if lo <= x0 < hi]
        if not cont:
            return True
        cur = max(cont)
        while True:
            if cur >= x1:
                return False
            cont = [hi for lo, hi in sl if lo < cur < hi]
            if not cont:
                return True
            cur = max(cont)
    ys = _crit_heights(x0, x1, y0, y1, regions)
    parts = [(y, y) for y in ys if free(y)]
    for a, c in zip(ys, ys[1:]):
        if free((a+c)/2):
            parts.append((a, c))
    return G.merge_closed(parts)

def cmd_mutations():
    sq = load_e1v()
    lo, hi = B/2, V - B/2
    a = F(15, 16)
    out = {}
    # M1 omit one obstacle (safe direction: bound may only increase)
    om = {}
    for r, alpha in CASES:
        keep = [i for i in S if i != r]
        rows = []
        for d in keep:
            k2 = [i for i in keep if i != d]
            regs = [G.forbidden_centres(O, B) for O in obstacle_polys(sq, k2, a)]
            n, res = bound_for(regs, alpha, B, lo, hi, 'clip')
            need(n >= 10, 'omitting an obstacle decreased the bound (impossible)')
            rows.append((d, n, [s['cap'] for s in res]))
        om[str(r)] = rows
        print('omit-one-obstacle case', r, rows, flush=True)
    out['omit_one_obstacle'] = om
    # M2 rho enlargement (inner side 1-8rho): bound must be non-increasing as rho decreases
    rr = {}
    for r, alpha in CASES:
        keep = [i for i in S if i != r]
        rows = []
        prev = None
        for rho in (F(1, 128), F(1, 112), F(1, 96), F(1, 80), F(1, 64), F(1, 48)):
            regs = [G.forbidden_centres(O, B) for O in obstacle_polys(sq, keep, 1 - 8*rho)]
            n, res = bound_for(regs, alpha, B, lo, hi, 'clip')
            if prev is not None:
                need(n >= prev, 'bound decreased when rho increased (impossible)')
            prev = n
            rows.append((fs(rho), n, [s['cap'] for s in res]))
        rr[str(r)] = rows
        print('rho scan case', r, rows, flush=True)
    out['rho_scan_fixed_phase'] = rr
    # M3 phase scan (all phases valid; report bound per phase)
    ph = {}
    for r, alpha in CASES:
        keep = [i for i in S if i != r]
        regs = [G.forbidden_centres(O, B) for O in obstacle_polys(sq, keep, a)]
        rows = []
        for k in range(20):
            al = F(k, 20) * B
            n, res = bound_for(regs, al, B, lo, hi, 'clip')
            rows.append((fs(al), n))
        ph[str(r)] = rows
        print('phase scan case', r, [x[1] for x in rows], flush=True)
    out['phase_scan'] = ph
    # M4 closed forbidden sets and open strips and dropped degenerate pieces (unsafe; must not increase)
    cl = {}
    for r, alpha in CASES:
        keep = [i for i in S if i != r]
        regs = [G.forbidden_centres(O, B) for O in obstacle_polys(sq, keep, a)]
        n0, res0 = bound_for(regs, alpha, B, lo, hi, 'sweep')
        caps_closed = []; caps_open = []; caps_nd = []; caps_other = []
        for s in res0:
            x0, x1 = s['x']
            Yc = closed_sweep(x0, x1, lo, hi, regs)
            Yo = open_strip_sweep(x0, x1, lo, hi, regs)
            Ynd, _ = G.clip_projection(x0, x1, lo, hi, regs, keep_degenerate=False)
            for Ym in (Yc, Yo, Ynd):
                for (l, h) in Ym:
                    need(any(L0 <= l and h <= H0 for (L0, H0) in s['Y']), 'unsafe mutation enlarged Y')
            caps_closed.append(len(G.greedy_points(Yc, B)))
            caps_open.append(len(G.greedy_points(Yo, B)))
            caps_nd.append(len(G.greedy_points(Ynd, B)))
        # other half-open convention (a,b]: identical closed strips -> identical Y (by construction)
        cl[str(r)] = {'baseline': [s['cap'] for s in res0], 'closed_forbidden': caps_closed,
                      'open_strip_projection': caps_open, 'drop_degenerate_pieces': caps_nd,
                      'other_half_open_convention': [s['cap'] for s in res0]}
        print('boundary mutations case', r, cl[str(r)], flush=True)
    out['boundary_mutations'] = cl
    # M5 unsafe b=1 (full unit squares instead of cores) and safe smaller core b=63/64
    bm = {}
    for r, alpha in CASES:
        keep = [i for i in S if i != r]
        rows = []
        for b in (F(1), F(63, 64)):
            regs = [G.forbidden_centres(O, b) for O in obstacle_polys(sq, keep, a)]
            n, res = bound_for(regs, alpha, b, b/2, V - b/2, 'clip')
            rows.append((fs(b), n, [s['cap'] for s in res]))
        bm[str(r)] = rows
        print('core-side mutation case', r, rows, flush=True)
    out['core_side_mutations'] = bm
    (HERE/'out_mutations.json').open('w', encoding='utf-8', newline='\n').write(json.dumps(out, indent=1) + '\n')
    print('MUTATIONS PASS')

def cmd_lines():
    sq = load_e1v()
    master = json.loads((HERE/'inputs'/'line_comparison.json').read_text(encoding='utf-8'))
    mc = {c['omitted_index']: c for c in master['cases']}
    out = []
    for r, alpha in CASES:
        keep = [i for i in S if i != r]
        obst = obstacle_polys(sq, keep, F(15, 16))
        for O in obst:
            need(all(0 <= v[0] <= V and 0 <= v[1] <= V for v in O), 'obstacle outside container')
        for i in range(len(obst)):
            for j in range(i+1, len(obst)):
                need(G.sat_interiors_disjoint(obst[i], obst[j]), 'inner obstacles overlap')
        tv = G.line_capacity(obst, V, B)
        tr = [[(v[1], v[0]) for v in O] for O in obst]
        tr = [G.hull(O) for O in tr]
        th = G.line_capacity(tr, V, B)
        need(tv >= 11 and th >= 11, 'a line capacity is below 11')
        same = (tv == F(mc[r]['vertical_capacity']) and th == F(mc[r]['horizontal_capacity']))
        out.append({'omitted': r, 'vertical': fs(tv), 'horizontal': fs(th), 'vertical_float': float(tv),
                    'horizontal_float': float(th), 'both_ge_11': True, 'equal_to_master_exact_values': same})
        print('lines case', r, float(tv), float(th), 'equal to master exact:', same, flush=True)
    (HERE/'out_lines.json').open('w', encoding='utf-8', newline='\n').write(json.dumps({'cases': out}, indent=1) + '\n')
    print('LINES PASS')

if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1] not in ('main', 'controls', 'mutations', 'lines'):
        raise SystemExit('usage: python er6_check.py main|controls|mutations|lines')
    {'main': cmd_main, 'controls': cmd_controls, 'mutations': cmd_mutations, 'lines': cmd_lines}[sys.argv[1]]()
