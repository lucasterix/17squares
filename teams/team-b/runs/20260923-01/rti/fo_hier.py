"""fo_hier.py -- exact first-order record (C) at E1 for a hierarchy of TI hypothesis sets (worker rti).

Replay (repository root; Python 3.12 stdlib; never -O):
    python teams/team-b/runs/20260923-01/rti/fo_hier.py
Last line: FO HIERARCHY: DONE     (about 2 minutes)

Every TI inequality used below is valid for completions of the seven tilted squares by ten
axis-parallel squares whose axis family has E1's fault lines (a positional hypothesis stated per
set).  For each capacity that is TIGHT at E1 (exact, K), its one-sided derivative along a motion v of
the seven tilted squares (dx, dy, dth each) and dL is modelled as
    D cap(v) = sum lin c*l(v) + sum c*min(l(v), 0) + sum c*min(l1(v), l2(v)) + sum c*max(l(v), 0)
over a library of window functionals l (value 0 at E1).  Each model is VALIDATED exactly against the
dual-jet capacity kernel on random rational directions (not assumed).  Then for each hypothesis set
the first-order problem  {D cap(v) >= 0 for all its tight capacities, linearised contacts/walls >= 0,
dL = -1}  is decided exactly in K: an exact ray (first-order descent exists: the set is NOT
first-order rigid), or exact Farkas certificates (one per branch of the max-terms): min dL = 0.
Floats only locate supports/bases (discovery); every certificate and ray is verified in K.
"""
import itertools
import json
import os
import random
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from e1_local import T, bases, moved, PNAMES  # noqa: E402
from cap_kernel import verts, capacity, sgn, DUAL_TIES  # noqa: E402
from first_order import (windows, gains, edge_y_at_x, contact_functionals, gradient, kdot,  # noqa: E402
                         nnls_support, descent_ray, solve_exact, NV)
from kfield import K  # noqa: E402
from lp_exact import feasible_nonneg  # noqa: E402

BASE = 'E1'
RAYS = {}
L0, SQ0 = bases()[BASE]
Y15B = SQ0[15][1] - Fr(1, 2)
c, s = SQ0[3][2], SQ0[3][3]
c7, s7 = SQ0[7][2], SQ0[7][3]
KAP = {'La': c / s, 'Lb': c7 / s7 + s / c, 'Lc': s7 / c7, 'R1': s / c, 'R2': 1 / (s / c + c / s),
       'Lb15': c7 / s7}


def library(L, sq):
    W = {k: v[1] for k, v in windows(L, sq).items()}
    W['G5'] = gains(L, sq)['G5'][1]
    W['Lb15'] = edge_y_at_x(sq, 7, '-u', Fr(1)) - Y15B - 1
    return W


H10, H01 = ((1, 0), (0, -1)), ((0, 1), (1, 0))


def caps(L, sq):
    obs = [verts(sq[i]) for i in T]
    Hd, Hn = H10
    Vd, Vn = H01
    return {
        'band1': (capacity(L, obs, Hd, Hn, w_range=(-1, 0)), 4),
        'above1': (capacity(L, obs, Vd, Vn, cut_lo=1), 6),
        'RL_v': (capacity(L, obs, Vd, Vn, w_range=(0, 1), cut_lo=1), 3),
        'RR_v': (capacity(L, obs, Vd, Vn, w_range=(L - 1, L), cut_lo=1, cut_hi=L - 1), 1),
        'RT_h': (capacity(L, obs, Hd, Hn, w_range=(-L, -(L - 1)), cut_lo=1), 2),
        'RT_v': (capacity(L, obs, Vd, Vn, w_range=(1, L), cut_lo=L - 1), 2),
        'above_y15b': (capacity(L, obs, Vd, Vn, cut_lo=Y15B), 4),
        'aboveL1': (capacity(L, obs, Vd, Vn, cut_lo=L - 1), 3),
        'x1_left': (capacity(L, obs, Vd, Vn, w_range=(0, 1)), 4),
        'xL1_right': (capacity(L, obs, Vd, Vn, w_range=(L - 1, L)), 3),
        'RL_h': (capacity(L, obs, Hd, Hn, w_range=(-L, -1), cut_hi=1), 3),
        'vert': (capacity(L, obs, Vd, Vn), 10),
        'horiz': (capacity(L, obs, Hd, Hn), 10),
        'band_y15t': (capacity(L, obs, Hd, Hn, w_range=(-(Y15B + 1), 0)), 7),
        'band2': (capacity(L, obs, Hd, Hn, w_range=(-2, 0)), 6),
        # finest cells of E1's fault pattern (one axis square per cell)
        'c12': (capacity(L, obs, Hd, Hn, w_range=(-1, 0), cut_lo=L - 2, cut_hi=L - 1), 1),
        'c6': (capacity(L, obs, Vd, Vn, w_range=(0, 1), cut_lo=1, cut_hi=2), 1),
        'c15': (capacity(L, obs, Vd, Vn, w_range=(0, 1), cut_lo=2, cut_hi=L - 1), 1),
        'c1': (capacity(L, obs, Vd, Vn, w_range=(0, 1), cut_lo=L - 1), 1),
        'c10': (capacity(L, obs, Vd, Vn, w_range=(1, L - 1), cut_lo=L - 1), 1),
        'c14': (capacity(L, obs, Vd, Vn, w_range=(L - 1, L), cut_lo=L - 1), 1),
        'c16': (capacity(L, obs, Vd, Vn, w_range=(L - 1, L), cut_lo=1, cut_hi=2), 1),
    }


def one(k):
    return 1 / KAP[k]


MODELS = {
    'band1': [('min', 'B1', Fr(1))],
    'above1': [('lin', 'La', one('La')), ('lin', 'Lb', one('Lb')), ('lin', 'Lc', one('Lc')),
               ('lin', 'T1', Fr(1)), ('lin', 'T2', Fr(1)), ('lin', 'R1', one('R1')),
               ('min', 'R2', one('R2')), ('max', 'G5', Fr(1))],
    'RL_v': [('min', 'La', one('La')), ('min', 'Lb', one('Lb')), ('min', 'Lc', one('Lc'))],
    'RR_v': [('min', 'R1', one('R1')), ('min', 'R2', one('R2')), ('max', 'G5', Fr(1))],
    'RT_v': [('lin', 'T1', Fr(1)), ('lin', 'T2', Fr(1)), ('max', 'Lc', one('Lc'))],
    'above_y15b': [('min2', 'Lb15', one('Lb15'), 'Lb', one('Lb')), ('lin', 'Lc', one('Lc')),
                   ('lin', 'T1', Fr(1)), ('lin', 'T2', Fr(1)), ('max', 'G5', Fr(1))],
    'aboveL1': [('lin', 'Lc', one('Lc')), ('lin', 'T1', Fr(1)), ('lin', 'T2', Fr(1))],
    'x1_left': [('min', 'La', one('La')), ('min', 'Lb', one('Lb')), ('min', 'Lc', one('Lc'))],
    'xL1_right': [('min', 'R1', one('R1')), ('min', 'R2', one('R2')), ('min', 'T2', Fr(1)),
                  ('max', 'G5', Fr(1))],
    'RL_h': [('lin', 'La', Fr(1)), ('lin', 'Lb', Fr(1)), ('lin', 'Lc', Fr(1))],
    'c12': [('min', 'B1', Fr(1))],
    'c6': [('min', 'La', one('La'))],
    'c15': [('min', 'Lb', one('Lb'))],
    'c1': [('min', 'Lc', one('Lc'))],
    'c10': [('lin', 'T1', Fr(1)), ('max', 'Lc', one('Lc')), ('max', 'T2', Fr(1))],
    'c14': [('min', 'T2', Fr(1))],
    'c16': [('min', 'R1', one('R1')), ('min', 'R2', one('R2'))],
}
# not a TI statement: the actual constraints of the ten axis squares at their E1 frame positions
ACTUAL = ['B1', 'La', 'Lb', 'Lc', 'T1', 'T2', 'R1', 'R2']

HYP = {
    'H0 none (vertical, horizontal only)': [],
    'H1 single fault y=1': ['band1', 'above1'],
    'H2 frame (R_B^h, R_L^v, R_T^h, R_R^v)': ['band1', 'RL_v', 'RR_v'],
    'H3 frame + R_T^v': ['band1', 'RL_v', 'RR_v', 'RT_v'],
    'H4 all tight TI capacities listed': ['band1', 'above1', 'RL_v', 'RR_v', 'RT_v', 'above_y15b',
                                          'aboveL1', 'x1_left', 'xL1_right', 'RL_h'],
    'H5 finest cells (one axis square per cell) + H4': ['band1', 'above1', 'RL_v', 'RR_v', 'RT_v',
                                                       'above_y15b', 'aboveL1', 'x1_left', 'xL1_right',
                                                       'RL_h', 'c12', 'c6', 'c15', 'c1', 'c10', 'c14',
                                                       'c16'],
    'H6 (comparison, not TI) actual windows l_j >= 0 individually': ['ACTUAL'],
}


def exact_ray(rows, NX, fix_zero=()):
    """exact decision of {x : rows.x >= 0, x[21] = -1, x[k] = 0 (k in fix_zero)} via the split
    system (x+, x-, s) >= 0."""
    m = len(rows)
    fz = list(fix_zero)
    cols = []
    for k in range(NX):
        cols.append([r[k] for r in rows] + [Fr(1) if k == 21 else Fr(0)] + [Fr(1) if k == j else Fr(0) for j in fz])
        cols.append([-r[k] for r in rows] + [Fr(-1) if k == 21 else Fr(0)] + [Fr(-1) if k == j else Fr(0) for j in fz])
    for i in range(m):
        cols.append([Fr(-1) if i == j else Fr(0) for j in range(m)] + [Fr(0)] + [Fr(0)] * len(fz))
    b = [Fr(0)] * m + [Fr(-1)] + [Fr(0)] * len(fz)
    ok, y = feasible_nonneg(cols, b)
    if not ok:
        return False, None
    x = [Fr(0)] * NX
    for k in range(NX):
        x[k] = y[2 * k] - y[2 * k + 1]
    return True, x


def _approx(x):
    if isinstance(x, K):
        if x.is_zero():
            return Fr(0)
        return x.approx(160).limit_denominator(10 ** 40)
    return Fr(x)


def approx_then_exact(rows, NX, eL, only_ray=False, fix_zero=()):
    """discovery with 40-digit rational approximations (exact zeros kept), exact K re-solve of the
    basis found.  Returns ('ray', x, None) or ('farkas', y_support_values, support) or None."""
    m = len(rows)
    fz = list(fix_zero)
    # ray system
    cols, tags = [], []
    for k in range(NX):
        cols.append([r[k] for r in rows] + [Fr(1) if k == 21 else Fr(0)] + [Fr(1) if k == j else Fr(0) for j in fz])
        tags.append(('+', k))
        cols.append([-r[k] for r in rows] + [Fr(-1) if k == 21 else Fr(0)] + [Fr(-1) if k == j else Fr(0) for j in fz])
        tags.append(('-', k))
    for i in range(m):
        cols.append([Fr(-1) if i == j else Fr(0) for j in range(m)] + [Fr(0)] + [Fr(0)] * len(fz))
        tags.append(('s', i))
    b = [Fr(0)] * m + [Fr(-1)] + [Fr(0)] * len(fz)
    acols = [[_approx(x) for x in c] for c in cols]
    ok, y = feasible_nonneg(acols, b)
    if ok:
        supp = [j for j in range(len(cols)) if y[j] != 0]
        ye = solve_exact([cols[j] for j in supp], b)
        if ye is not None and all(sgn(v) >= 0 for v in ye):
            x = [Fr(0)] * NX
            for yj, j in zip(ye, supp):
                kind, k = tags[j]
                if kind == '+':
                    x[k] = x[k] + yj
                elif kind == '-':
                    x[k] = x[k] - yj
            vals = [kdot(r, x) for r in rows]
            if all(sgn(v) >= 0 for v in vals) and sgn(x[21] + 1) == 0 and all(sgn(x[j]) == 0 for j in fz):
                return ('ray', x, None)
        return None
    if only_ray:
        return None
    arows = [[_approx(x) for x in r] for r in rows]
    okf, yf = feasible_nonneg(arows, [Fr(x) for x in eL])
    if not okf:
        return None
    supp = [j for j in range(len(rows)) if yf[j] != 0]
    ye = solve_exact([rows[j] for j in supp], eL)
    if ye is None or not all(sgn(v) >= 0 for v in ye):
        return None
    return ('farkas', ye, supp)


def eval_model(model, lv):
    tot = Fr(0)
    for term in model:
        if term[0] == 'lin':
            tot = tot + term[2] * lv[term[1]]
        elif term[0] == 'min':
            x = term[2] * lv[term[1]]
            tot = tot + (x if sgn(x) < 0 else 0)
        elif term[0] == 'max':
            x = term[2] * lv[term[1]]
            tot = tot + (x if sgn(x) > 0 else 0)
        elif term[0] == 'min2':
            x1, x2 = term[2] * lv[term[1]], term[4] * lv[term[3]]
            tot = tot + (x1 if sgn(x1 - x2) <= 0 else x2)
    return tot


def main():
    t0 = time.time()
    rec = {}
    C0 = caps(L0, SQ0)
    tight = {k: sgn(x - r) == 0 for k, (x, r) in C0.items()}
    print('capacities at E1 (exact; = means tight):')
    for k, (x, r) in C0.items():
        assert sgn(x - r) >= 0
        print(f'   {k:11s} {float(x):.10f} (req {r}) {"= tight" if tight[k] else "slack " + format(float(x - r), ".4f")}')
    for k in MODELS:
        assert tight[k], f'model given for non-tight {k}'
    lib0 = library(L0, SQ0)
    for k, x in lib0.items():
        if k != 'B2':
            assert sgn(x) == 0, f'functional {k} not zero at E1'
    grads = {k: gradient(BASE, lambda L, sq, k=k: library(L, sq)[k])[1] for k in lib0}
    # validation
    rng = random.Random(11)
    nval = 0
    for trial in range(6):
        v = {k: Fr(rng.randint(-20, 20), 10) for k in range(NV)}
        vv = [v.get(k, 0) for k in range(NV)]
        L, sq, h = moved(BASE, v, 'dual')
        ck = caps(L, sq)
        lv = {k: kdot(g, vv) for k, g in grads.items()}
        for name, model in MODELS.items():
            pred = eval_model(model, lv)
            ker = ck[name][0].q
            assert sgn(ker - pred) == 0, f'model {name} trial {trial}: kernel {float(ker)} vs model {float(pred)}'
            nval += 1
    print(f'validated {len(MODELS)} first-order models exactly against the kernel on {nval} '
          f'(model, random direction) pairs')
    C = contact_functionals(BASE)
    cg = {lab: gradient(BASE, f)[1] for lab, f in C.items()}
    rec['models'] = {k: [list(map(str, t)) for t in m] for k, m in MODELS.items()}
    rec['capacities_at_E1'] = {k: [float(x), r, tight[k]] for k, (x, r) in C0.items()}
    rec['hypotheses'] = {}
    for hname, names in HYP.items():
        # max-terms: branch variables
        maxf = sorted({t[1] for n in names if n in MODELS for t in MODELS[n] if t[0] == 'max'})
        forced = {'G5'}   # G5 >= 0 is the wall constraint of square 5 (a contact row)
        free_max = [f for f in maxf if f not in forced]
        out = {'branches': {}}
        any_ray = None
        for signs in itertools.product((1, -1), repeat=len(free_max)):
            br = dict(zip(free_max, signs))
            for f in forced:
                br[f] = 1
            rows, labels = [], []
            aux = []

            def ext(g):
                return list(g) + [Fr(0)] * 0
            # build rows lazily after counting aux
            terms_rows = []
            if names == ['ACTUAL']:
                for f in ACTUAL:
                    terms_rows.append((f'{f} >= 0', list(grads[f]), {}))
                names_iter = []
            else:
                names_iter = names
            for n in names_iter:
                row = [Fr(0)] * NV
                auxcoef = {}
                for t in MODELS[n]:
                    if t[0] == 'lin' or (t[0] == 'max' and br[t[1]] > 0):
                        row = [a + t[2] * b for a, b in zip(row, grads[t[1]])]
                    elif t[0] == 'max':
                        pass
                    elif t[0] == 'min':
                        aux.append([('le', t[2], t[1])])
                        auxcoef[len(aux) - 1] = Fr(1)
                    elif t[0] == 'min2':
                        aux.append([('le', t[2], t[1]), ('le', t[4], t[3])])
                        auxcoef[len(aux) - 1] = Fr(1)
                terms_rows.append((n, row, auxcoef))
            NX = NV + len(aux)
            for n, row, auxcoef in terms_rows:
                r = row + [Fr(0)] * len(aux)
                for j, cf in auxcoef.items():
                    r[NV + j] = cf
                rows.append(r)
                labels.append(f'D {n} >= 0')
            for j, conds in enumerate(aux):
                r = [Fr(0)] * NX
                r[NV + j] = Fr(-1)
                rows.append(r)
                labels.append(f'z{j} <= 0')
                for (_, cf, f) in conds:
                    r = [cf * x for x in grads[f]] + [Fr(0)] * len(aux)
                    r[NV + j] = Fr(-1)
                    rows.append(r)
                    labels.append(f'z{j} <= {f}/kappa')
            for f, sgn_ in br.items():
                if f in forced:
                    continue
                rows.append([sgn_ * x for x in grads[f]] + [Fr(0)] * len(aux))
                labels.append(f'branch {f} {">=" if sgn_ > 0 else "<="} 0')
            for lab in C:
                rows.append(list(cg[lab]) + [Fr(0)] * len(aux))
                labels.append(lab)
            ray = descent_ray(rows, NX)
            if ray is not None:
                vals = [kdot(r, ray) for r in rows]
                assert all(sgn(x) >= 0 for x in vals) and sgn(ray[21] + 1) == 0
                ray_t = descent_ray(rows, NX, fix_zero=tuple(k for k in range(21) if k % 3 == 2))
                out['branches'][str(br)] = {
                    'result': 'exact descent ray (dL = -1)',
                    'ray': {PNAMES[k]: float(ray[k]) for k in range(NV) if sgn(ray[k]) != 0},
                    'translation_only_ray': (None if ray_t is None else
                                             {PNAMES[k]: float(ray_t[k]) for k in range(NV) if sgn(ray_t[k]) != 0})}
                any_ray = ray_t if ray_t is not None else (any_ray or ray)
                if ray_t is not None:
                    RAYS[(hname, str(br))] = ray_t
                continue
            eL = [Fr(0)] * NX
            eL[21] = Fr(1)
            supp = nnls_support([[float(x) for x in r] for r in rows], [float(x) for x in eL])
            good = False
            y = None
            if supp is not None:
                cols = [rows[j] for j in supp]
                y = solve_exact(cols, eL)
                good = y is not None and all(sgn(x) >= 0 for x in y)
            if not good:
                # (i) rational-approximation simplex (40 digits, exact zeros kept exact) to find a basis,
                #     then exact re-solve in K; (ii) if that fails, exact phase-1 simplex in K.
                res = approx_then_exact(rows, NX, eL)
                if res is not None:
                    kind, val, supp_a = res
                    if kind == 'ray':
                        okt = approx_then_exact(rows, NX, eL, only_ray=True,
                                                fix_zero=tuple(k for k in range(21) if k % 3 == 2))
                        out['branches'][str(br)] = {'result': 'exact descent ray (dL = -1) [approx basis, exact K]',
                                                    'ray': {PNAMES[k]: float(val[k]) for k in range(NV) if sgn(val[k]) != 0},
                                                    'translation_only_ray': (None if okt is None else
                                                                             {PNAMES[k]: float(okt[1][k]) for k in range(NV) if sgn(okt[1][k]) != 0})}
                        if okt is not None:
                            RAYS[(hname, str(br))] = okt[1]
                        continue
                    supp, y = supp_a, val
                    cols = [rows[j] for j in supp]
                    good = True
            if not good:
                # exact phase-1 simplex in K: ray system first, then the Farkas system
                okr, yr = exact_ray(rows, NX)
                if okr:
                    vals = [kdot(r, yr) for r in rows]
                    assert all(sgn(x) >= 0 for x in vals) and sgn(yr[21] + 1) == 0
                    okt, yt = exact_ray(rows, NX, fix_zero=tuple(k for k in range(21) if k % 3 == 2))
                    out['branches'][str(br)] = {'result': 'exact descent ray (dL = -1) [exact simplex]',
                                                'ray': {PNAMES[k]: float(yr[k]) for k in range(NV) if sgn(yr[k]) != 0},
                                                'translation_only_ray': (None if not okt else
                                                                         {PNAMES[k]: float(yt[k]) for k in range(NV) if sgn(yt[k]) != 0})}
                    if okt:
                        RAYS[(hname, str(br))] = yt
                    continue
                okf, yf = feasible_nonneg(rows, eL)
                assert okf, 'Farkas alternative violated'
                supp = [j for j in range(len(rows)) if sgn(yf[j]) != 0]
                cols = [rows[j] for j in supp]
                y = [yf[j] for j in supp]
                good = True
            if good:
                for i in range(NX):
                    acc = Fr(0)
                    for yj, cj in zip(y, cols):
                        acc = acc + yj * cj[i]
                    assert sgn(acc - eL[i]) == 0
            out['branches'][str(br)] = {
                'result': 'exact Farkas certificate: min dL = 0' if good else 'certificate failed exactness',
                'certificate': {labels[j]: float(yj) for j, yj in zip(supp, y or [])}}
        verdict = ('NOT first-order rigid (exact descent ray)' if any(
            b['result'].startswith('exact descent') for b in out['branches'].values())
            else ('first-order rigid: min dL = 0 (exact Farkas certificates on all branches)' if all(
                b['result'].startswith('exact Farkas') for b in out['branches'].values()) else 'undecided'))
        out['verdict'] = verdict
        rec['hypotheses'][hname] = out
        print(f'== {hname}: {verdict}')
        for br, b in out['branches'].items():
            print(f'   branch {br}: {b["result"]}')
            if 'translation_only_ray' in b:
                print(f'      translation-only ray: {"none" if b["translation_only_ray"] is None else "exists"}')
                if b['translation_only_ray']:
                    print('      ' + ', '.join(f'{k} {v:+.4f}' for k, v in b['translation_only_ray'].items()))
            if 'certificate' in b:
                print('      ' + ', '.join(f'{k}: {v:.4f}' for k, v in b['certificate'].items()))
    with open(os.path.join(HERE, 'logs', 'fo_hier.json'), 'w', encoding='utf-8', newline=chr(10)) as f:
        json.dump(rec, f, indent=1)
    # exact translation-only rays (K elements as integer numerator lists + denominator)
    def kser(x):
        if isinstance(x, K):
            return {'n': [str(a) for a in x.n], 'd': str(x.d)}
        x = Fr(x)
        return {'q': str(x)}
    with open(os.path.join(HERE, 'logs', 'fo_rays.json'), 'w', encoding='utf-8', newline=chr(10)) as f:
        json.dump({f'{h} | {b}': [kser(x) for x in ray[:NV]] for (h, b), ray in RAYS.items()}, f)
    print(f'dual ties {DUAL_TIES[0]}; time {time.time() - t0:.0f} s')
    print('FO HIERARCHY: DONE')


if __name__ == '__main__':
    main()
