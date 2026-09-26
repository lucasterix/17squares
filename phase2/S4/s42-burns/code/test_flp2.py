import sys, math, time
import numpy as np
sys.path.insert(0, '.'); sys.path.insert(0, '../ref')
import geom, flp
D2R = math.pi/180
# variant: exact |sin r| in bb cells (kappa replaced by |sin r|), optionally ff cells with exact rho
def rows_variant(sub, branch, p, exact_bb=True, ff_cells=True):
    ang = geom.angles_from_params(sub, p)
    rows = geom.build_rows(sub, branch, ang, math.cos, math.sin, 0.5, 1.0, float(geom.KAPPA_BB), float(geom.KAPPA_FF))
    vi = geom.var_index(sub)
    out = []
    for (nm, co, rhs) in rows:
        if exact_bb and nm[0] in 'TN':
            j = nm[1:].split('_')[0]
            A, B, kind, N, T = geom.LINKS[j]
            if kind == 'bb':
                r = ang[B] - ang[A]
                rhs = 0.5*(1 + math.cos(r) + abs(math.sin(r)))
        out.append((nm, co, rhs))
    if ff_cells:
        for j in geom.SUB[sub]['links']:
            A, B, kind, N, T = geom.LINKS[j]
            if kind != 'ff': continue
            r = ang[B] - ang[A]; rho = 0.5*(1 + math.cos(r) + abs(math.sin(r)))
            def axis(q, k):
                c, s = math.cos(ang[q]), math.sin(ang[q]); return (c, s) if k == 0 else (-s, c)
            ixA, iyA, ixB, iyB = vi[(A,'x')], vi[(A,'y')], vi[(B,'x')], vi[(B,'y')]
            for (q, k) in T:
                m = axis(q, k)
                out.append(('T+', {ixB: m[0], iyB: m[1], ixA: -m[0], iyA: -m[1]}, rho))
                out.append(('T-', {ixB: -m[0], iyB: -m[1], ixA: m[0], iyA: m[1]}, rho))
            for (q, k) in N:
                m = axis(q, k)
                out.append(('N', {ixB: -m[0], iyB: -m[1], ixA: m[0], iyA: m[1]}, rho))
    return out

def val(sub, p, **kw):
    best = math.inf
    for br in geom.branches(sub):
        rows = rows_variant(sub, br, p, **kw) if kw else flp.float_rows(sub, br, p)
        A, r, names = flp.to_matrix(sub, rows)
        res = flp.solve_lp(A, r)
        if res['value'] is not None: best = min(best, res['value'])
    return best

rng = np.random.default_rng(1)
for trial in range(8):
    b = (50.0 + rng.uniform(-3, 3))*D2R
    w = 0.1*D2R
    for sub in ('pocket', 'chain'):
        pars = geom.SUB[sub]['params']
        p = {'b': b}
        for nm in pars[1:]:
            p[nm] = rng.uniform(-w, w) if trial > 0 else 0.0
        v0 = val(sub, p)
        v1 = val(sub, p, exact_bb=True, ff_cells=False)
        v2 = val(sub, p, exact_bb=False, ff_cells=True)
        v3 = val(sub, p, exact_bb=True, ff_cells=True)
        print(trial, sub, 'relaxed %.10f exact_bb %.10f ff_cells %.10f both %.10f' % (v0, v1, v2, v3))
