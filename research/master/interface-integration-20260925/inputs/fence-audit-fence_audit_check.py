#!/usr/bin/env python3
"""Non-author exact controls for FULL-COLUMN-FENCE (master 7228c84).
Independent code: support-function separation test, own fence evaluator.
Does NOT import the producer's check.py. Finite exact controls only;
the continuum statements are proved analytically in REPORT.txt.
Replay: /opt/homebrew/bin/python3 fence_audit_check.py [path/to/e1_rational_at_V.json]
"""
import sys, json
from fractions import Fraction as F
from itertools import combinations
assert __debug__, "never run with -O"

V = F(11689, 2500); S = F(3937, 4000); EPS = F(1, 64)

def sq_lt(x, y):   # x < sqrt(y) for rational x, y >= 0
    return x < 0 or x * x < y
def sq_le(x, y):
    return x < 0 or x * x <= y

# ---------- constants ----------
out = {}
d17 = V - 4 * S
assert d17 == F(3693, 5000) and 0 <= d17 < S < 1 and 5 * S > V
assert 1 - S * (1 + EPS) == F(19, 51200)
assert sq_le(d17 + 2, 8) and (d17 + 2) ** 2 < 8          # d17 < 2sqrt2-2
d11 = F(39, 10) - 3 * S
assert d11 == F(3789, 4000) and 3 * S <= F(39, 10) < 4 * S and d11 < S
assert (d11 + 2) ** 2 > 8                                  # d11 > 2sqrt2-2: capacity two
assert F(4, 3) ** 2 < 2 and F(3, 2) ** 2 > 2               # 3(sqrt2-1)>1 ; 1/2 > sqrt2-1
out['constants'] = dict(d17=str(d17), d11=str(d11), core_margin=str(1 - S * (1 + EPS)))

# ---------- independent separation test ----------
def h(frame, n):   # support half-width of unit square with frame (c,s) in direction n
    c, s = frame
    return (abs(c * n[0] + s * n[1]) + abs(-s * n[0] + c * n[1])) / 2
def check_packing(L, sq):
    for (p, u) in sq:
        assert u[0] ** 2 + u[1] ** 2 == 1
        for ax, n in ((0, (1, 0)), (1, (0, 1))):
            hw = h(u, n)
            assert hw <= p[ax] <= L - hw, ('containment', p)
    mins = None
    for (p, u), (q, w) in combinations(sq, 2):
        best = None
        for n in (u, (-u[1], u[0]), w, (-w[1], w[0])):
            m = abs((p[0] - q[0]) * n[0] + (p[1] - q[1]) * n[1]) - h(u, n) - h(w, n)
            best = m if best is None else max(best, m)
        assert best >= 0, ('overlap', p, q, best)
        mins = best if mins is None else min(mins, best)
    return mins

def core_ok(u, s):   # closed concentric axis square of side s inside unit square of frame u
    return s * (abs(u[0]) + abs(u[1])) <= 1

# ---------- fence evaluator (columns; rows by coordinate swap) ----------
def swap(sq):
    return [((p[1], p[0]), (u[1], u[0])) for p, u in sq]   # reflection x<->y; (s,c) is a frame of the image

def fence_lines(L, sq, s, a):
    """Evaluate all lines X=a+ks at container side L. Returns list of dicts for full lines."""
    q = 0
    while (q + 1) * s <= L: q += 1
    d = L - q * s
    assert d < a < s
    cores = [i for i, (p, u) in enumerate(sq) if core_ok(u, s)]
    for i in cores:   # genericity of a
        lo = sq[i][0][0] - s / 2
        assert (a - lo) % s != 0, 'non-generic phase'
    cols = {k: [] for k in range(q)}
    for i in cores:
        lo = sq[i][0][0] - s / 2
        ks = [k for k in range(-2, q + 2) if lo < a + k * s < lo + s]
        assert len(ks) == 1 and 0 <= ks[0] < q
        cols[ks[0]].append(i)
    A = len(cores); full = [k for k in cols if len(cols[k]) == q]
    assert len(full) >= A - q * (q - 1)
    res = []
    for k in full:
        X = a + k * s; own = cols[k]
        ys = sorted((sq[i][0][1] - s / 2, sq[i][0][1] + s / 2) for i in own)
        for (y0, y1), (z0, z1) in zip(ys, ys[1:]): assert y1 <= z0
        B = L - q * s
        gaps = [('end', F(0), ys[0][0])] + [('int', ys[j][1], ys[j + 1][0]) for j in range(q - 1)] + [('end', ys[-1][1], L)]
        assert sum(g1 - g0 for _, g0, g1 in gaps) == B
        for side in (+1, -1):
            cnt = {}
            for i, (p, u) in enumerate(sq):
                if i in own: continue
                dd = side * (p[0] - X)
                if not (0 < dd < F(1, 2)): continue
                y = p[1]
                inside = [j for j, (_, g0, g1) in enumerate(gaps) if g0 < y < g1]
                assert len(inside) == 1, 'counted centre in a closed rectangle range'
                j = inside[0]; cnt.setdefault(j, []).append(dd)
            t = e = 0
            for j, dl in cnt.items():
                kind, g0, g1 = gaps[j]; g = g1 - g0
                assert len(dl) == 1
                if kind == 'int':
                    t += 1; assert g < 1 and not sq_lt(g + 2 * dl[0], 2)   # g >= sqrt2-2d
                else:
                    e += 1; assert g > F(1, 2)
            assert e <= 1 and t + e <= 2
            if t + e:   # t(sqrt2-1)+e/2 < B  <=>  t*sqrt2 < B - e/2 + t
                r = B - F(e, 2) + t
                assert r > 0 and 2 * t * t < r * r
            if (B + 2) ** 2 <= 8: assert t + e <= 1
            res.append(dict(line=str(X), side=side, owners=own, t=t, e=e, B=str(B)))
    return dict(q=q, A=A, full=full, lines=res)

ax = (F(1), F(0)); rot = (F(119, 169), F(120, 169))
# producer control 1 (retyped data): two centres, L=97/25
two = [((F(1, 2), y), ax) for y in (F(1, 2), F(97, 50), F(169, 50))] + [((F(149, 100), y), rot) for y in (F(61, 50), F(133, 50))]
m2 = check_packing(F(97, 25), two)
r2 = fence_lines(F(97, 25), two, F(1), F(199, 200))
assert any(l['t'] + l['e'] == 2 for l in r2['lines'])
out['two_centres'] = dict(min_margin=str(m2), s='1', phase='199/200', lines=r2['lines'])
# producer control 2: one centre at V
one = [((F(1, 2), y), ax) for y in (F(1, 2), F(2), F(3), F(4))] + [((F(149, 100), F(5, 4)), rot)]
m1 = check_packing(V, one)
r1a = fence_lines(V, one, F(1), F(199, 200))
r1b = [fence_lines(V, one, S, a) for a in (F(3, 4), F(9, 10), F(98, 100))]
out['one_centre_producer'] = dict(min_margin=str(m1), at_s1=r1a['lines'],
    counted_at_project_s=[max(l['t'] + l['e'] for l in r['lines']) for r in r1b])
# own control 3: one centre attained at the corollary parameters s=3937/4000
own3 = [((F(1, 2), y), ax) for y in (F(1, 2), F(3, 2), V - F(3, 2), V - F(1, 2))] + [((F(29, 20), V / 2), rot)]
m3 = check_packing(V, own3)
r3 = fence_lines(V, own3, S, F(97, 100))
assert any(l['t'] + l['e'] == 1 and l['side'] == 1 for l in r3['lines'])
out['one_centre_at_project_s'] = dict(min_margin=str(m3), phase='97/100', lines=r3['lines'])
# control 4: sixteen-grid at V
grid = [((F(1, 2) + i, F(1, 2) + j), ax) for i in range(4) for j in range(4)]
mg = check_packing(V, grid)
rg = fence_lines(V, grid, S, F(4, 5)); rgr = fence_lines(V, swap(grid), S, F(4, 5))
assert len(rg['full']) == 4 and len(rgr['full']) == 4
out['grid16'] = dict(min_margin=str(mg), full_cols=rg['full'], full_rows=rgr['full'])

# control 5 (negative control, outcome-open): exact rational E1 packing at V
if len(sys.argv) > 1:
    E = json.load(open(sys.argv[1]))
    L = F(E['L']); assert L == V
    sqE = [((F(z['x']), F(z['y'])), (F(z['cos']), F(z['sin']))) for z in E['squares']]
    mE = check_packing(L, sqE)
    tilt_small = sum(1 for p, u in sqE if core_ok(u, S))
    stats = dict(cols_full=0, rows_full=0, phases=0, max_counted=0)
    N = 97
    for j in range(1, N):
        a = d17 + (S - d17) * F(j, N)
        try:
            rc = fence_lines(V, sqE, S, a); rr = fence_lines(V, swap(sqE), S, a)
        except AssertionError as ex:
            if 'non-generic' in str(ex): continue
            raise
        stats['phases'] += 1
        stats['cols_full'] += len(rc['full']); stats['rows_full'] += len(rr['full'])
        for l in rc['lines'] + rr['lines']:
            stats['max_counted'] = max(stats['max_counted'], l['t'] + l['e'])
    out['E1_at_V'] = dict(min_margin=str(mE), A_core_squares=tilt_small, **stats)
json.dump(out, open('fence_audit_checks.json', 'w'), indent=1, default=str)
print(json.dumps({k: (v if k != 'two_centres' else {'min_margin': v['min_margin'], 'counts': [(l['side'], l['t'], l['e']) for l in v['lines']]}) for k, v in out.items() if k not in ('one_centre_producer', 'one_centre_at_project_s')}, default=str))
print('one_centre_producer s=1:', [(l['side'], l['t'], l['e']) for l in out['one_centre_producer']['at_s1']], 'project s counted:', out['one_centre_producer']['counted_at_project_s'])
print('one_centre_at_project_s:', out['one_centre_at_project_s']['min_margin'], [(l['side'], l['t'], l['e']) for l in out['one_centre_at_project_s']['lines']])
print('PASS')
