"""cons-obst: cross-check of the float capacity screen (lib/capacity_v1.js) against Team B's EXACT kernel
teams/team-b/runs/20260924-01/er6-audit/er6_lib.py (read-only import; sha256 recorded in the output).

For a deterministic subsample of screened sets (every STEP-th record) at target U-1e-4 and core side b = 1,
for strip phases p in PHASES (a = p/8), recompute every strip capacity nu_1(Y) with er6_lib.sweep_projection
(exact Fractions; obstacle vertices are the exact binary values of the float vertices, NO erosion) and compare
the per-phase strip sums with the float screen's xsums / ysums.  Expected: float >= exact always (erosion is
conservative) and equality except in degenerate contacts.  DISCOVERY-tool validation only.
usage: python tools/crosscheck_capacity_v1.py [STEP]
"""
import json, math, os, sys, hashlib
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
LIB = os.path.normpath(os.path.join(BASE, '..', '..', '20260924-01', 'er6-audit'))
sys.path.insert(0, LIB)
import er6_lib as E  # noqa: E402

STEP = int(sys.argv[1]) if len(sys.argv) > 1 else 25
PHASES = [0, 3, 6]


def square_vertices_float(x, y, t):
    c, s = math.cos(t), math.sin(t)
    return [(F(x + c * p - s * q), F(y + s * p + c * q)) for (p, q) in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))]


def strips(lo, hi, a, b):
    out = []
    j0 = math.floor((lo - a) / b)
    j1 = math.floor((hi - a) / b)
    for j in range(j0, j1 + 1):
        s0 = max(lo, a + j * b)
        s1 = min(hi, a + (j + 1) * b)
        if s0 <= s1:
            out.append((s0, s1))
    return out


def swap_region(r):
    return ('open', [(ny, nx, h) for (nx, ny, h) in r[1]], [(v[1], v[0]) for v in r[2]])


def main():
    sets = {s['id']: s for s in json.load(open(os.path.join(BASE, 'obstacles', 'sets_v1.json')))['sets']}
    recs = [json.loads(l) for l in open(os.path.join(BASE, 'screen', 'screen_v1.jsonl'))]
    b = F(1)
    out = {'tool': 'tools/crosscheck_capacity_v1.py', 'er6_lib': os.path.relpath(os.path.join(LIB, 'er6_lib.py'), BASE).replace(os.sep, '/'),
           'er6_lib_sha256': hashlib.sha256(open(os.path.join(LIB, 'er6_lib.py'), 'rb').read()).hexdigest(),
           'step': STEP, 'phases': PHASES, 'b': '1', 'target': 'U-1e-4', 'rows': []}
    nmis = 0
    nviol = 0
    for idx, r in enumerate(recs):
        if idx % STEP:
            continue
        t = r['targets']['U-1e-4']
        if t.get('status') != 'screened':
            continue
        rep = sets[r['id']]['repaired']['U-1e-4']
        L = F(rep['L_t'])
        lo, hi = F(1, 2), L - F(1, 2)
        regs = [E.forbidden_centres(square_vertices_float(*o), b) for o in rep['obstacles']]
        regsY = [swap_region(g) for g in regs]
        row = {'id': r['id'], 'k': r['k'], 'phases': {}}
        for p in PHASES:
            a = F(p, 8)
            xs = sum(len(E.greedy_points(E.sweep_projection(s0, s1, lo, hi, regs), b)) for (s0, s1) in strips(lo, hi, a, b))
            ys = sum(len(E.greedy_points(E.sweep_projection(s0, s1, lo, hi, regsY), b)) for (s0, s1) in strips(lo, hi, a, b))
            fx, fy = t['b1']['xsums'][p], t['b1']['ysums'][p]
            row['phases'][p] = {'exact_x': xs, 'float_x': fx, 'exact_y': ys, 'float_y': fy}
            if xs != fx or ys != fy:
                nmis += 1
            if fx < xs or fy < ys:
                nviol += 1
        out['rows'].append(row)
        print(json.dumps(row), flush=True)
    out['phase_comparisons'] = len(out['rows']) * len(PHASES)
    out['mismatches'] = nmis
    out['float_below_exact'] = nviol
    with open(os.path.join(BASE, 'screen', 'crosscheck_capacity_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1)
    print(json.dumps({'sets': len(out['rows']), 'comparisons': out['phase_comparisons'], 'mismatches': nmis, 'float_below_exact': nviol}))


if __name__ == '__main__':
    main()
