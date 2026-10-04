"""first_order.py -- exact first-order record at E1 for the FRAME version of TI (worker rti).

Replay (repository root; Python 3.12 stdlib; never -O):
    python teams/team-b/runs/20260923-01/rti/first_order.py
Last line: FIRST-ORDER RECORD: DONE (status line above it)

Frame version of TI (hypothesis Pi_frame, a positional hypothesis on the ten axis squares):
the lines y = 1 (full width), x = 1 (y >= 1), y = L-1 (x >= 1), x = L-1 (1 <= y <= L-1) meet no
interior of an axis square, and the four strips hold 4, 3, 2, 1 of them (E1's pattern).  By
Theorem RTI (eps = 0: TI) each strip count is at most the strip capacity:
  R_B  horizontal lines, y in (0, 1)                               >= 4
  R_L  vertical lines,   x in (0, 1),   cut y <= 1                 >= 3
  R_T  horizontal lines, y in (L-1, L), cut x <= 1                 >= 2
  R_R  vertical lines,   x in (L-1, L), cuts y <= 1 and y >= L-1   >= 1
At E1 (L = U) all four are tight (exact, checked).  First order at E1: for a motion v of the seven
tilted squares (dx, dy, dth each) and dL, each strip capacity has the one-sided derivative
    D R(v) = sum_j min(l_j(v), 0) / kappa_j        (j over the tight windows of the strip)
with explicit window functionals l_j (below) and positive slopes kappa_j.  This formula is VALIDATED
here exactly against the dual-jet capacity kernel on random rational directions (it is not assumed).
Then: the first-order problem  min dL  s.t.  l_j(v) >= 0 (all tight windows), linearised contacts
among the seven squares and with the walls >= 0  is decided exactly: either a Farkas certificate
y >= 0 (entries in K) with  sum y_j grad l_j + sum y_i grad g_i = grad(dL)  (then dL >= 0 for every
first-order admissible direction: min dL = 0), or an exact ray with dL < 0.
Floats are used ONLY to find the support of the certificate (discovery); the certificate itself is
verified in exact K arithmetic.
"""
import json
import os
import random
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from e1_local import T, bases, moved, PNAMES  # noqa: E402
from cap_kernel import Jet, verts, capacity, sgn, DUAL_TIES  # noqa: E402
from kfield import K  # noqa: E402

NV = 22   # 21 motion parameters + dL (h fixed)
RESULT = {}


def edge_y_at_x(sq, i, which, x):
    """y on the edge line of square i with outward normal 'u','-u','v','-v' at abscissa x."""
    cx, cy, c, s = sq[i]
    N = {'u': (c, s), '-u': (-c, -s), 'v': (-s, c), '-v': (s, -c)}[which]
    # N.(z - C) = 1/2  ->  y = cy + (1/2 - N_x (x - cx)) / N_y
    return cy + (Fr(1, 2) - N[0] * (x - cx)) / N[1]


def edge_x_at_y(sq, i, which, y):
    cx, cy, c, s = sq[i]
    N = {'u': (c, s), '-u': (-c, -s), 'v': (-s, c), '-v': (s, -c)}[which]
    return cx + (Fr(1, 2) - N[1] * (y - cy)) / N[0]


def vertex(sq, i, a, b):
    """vertex C + a*u/2 + b*v/2, a, b in {+1, -1}."""
    cx, cy, c, s = sq[i]
    return (cx + (a * c - b * s) / 2, cy + (a * s + b * c) / 2)


def windows(L, sq):
    """tight window functionals of the frame version at E1 (value 0 at E1 except B2), with the
    strip they belong to and their slope kappa (base value; used only in the validation)."""
    one = Fr(1)
    W = {}
    W['B1'] = ('R_B', edge_y_at_x(sq, 13, '-v', L - 2) - 1)            # 12's corner (L-2, 1)
    W['B2'] = ('R_B', edge_y_at_x(sq, 13, '-u', Fr(2)) - 1)            # 9's corner (2, 1)
    W['La'] = ('R_L', edge_y_at_x(sq, 3, '-u', one) - 2)               # 6's corner (1, 2)
    W['Lb'] = ('R_L', edge_y_at_x(sq, 7, '-u', one) - edge_y_at_x(sq, 3, 'v', one) - 1)  # 15
    W['Lc'] = ('R_L', L - 1 - edge_y_at_x(sq, 7, 'v', one))            # 1's corner (1, L-1)
    W['T1'] = ('R_T', edge_x_at_y(sq, 0, 'v', L - 1) - edge_x_at_y(sq, 7, 'u', L - 1) - 1)  # 10
    W['T2'] = ('R_T', L - edge_x_at_y(sq, 0, 'u', L - 1) - 1)          # 14's corner (L-1, L-1)
    W['R1'] = ('R_R', edge_y_at_x(sq, 4, '-v', L - 1) - 2)             # 16's corner (L-1, 2)
    W['R2'] = ('R_R', vertex(sq, 5, -1, -1)[1] - 2)                    # 5's lowest vertex on 16
    return W


def gains(L, sq):
    """gain functionals (value 0 at E1): G5 = L - x(right vertex of 5); when 5 leaves the right wall
    the column between its right vertex and the wall holds [1, L-1] (floor 2) in R_R: gain +G5."""
    return {'G5': ('R_R', L - vertex(sq, 5, 1, -1)[0])}


def kappas(sq):
    """|slopes| (base values) converting a window functional into lost strip measure."""
    c, s = sq[3][2], sq[3][3]
    c7, s7 = sq[7][2], sq[7][3]
    return {'B1': Fr(1), 'B2': Fr(1), 'La': c / s, 'Lb': c7 / s7 + s / c, 'Lc': s7 / c7,
            'T1': c / s + s7 / c7, 'T2': s / c, 'R1': s / c, 'R2': 1 / (s / c + c / s)}


def strips(L, sq):
    obs = [verts(sq[i]) for i in T]
    H = ((1, 0), (0, -1))     # horizontal lines, w = -y
    Vv = ((0, 1), (1, 0))     # vertical lines, w = x
    return {
        'R_B': capacity(L, obs, H[0], H[1], w_range=(-1, 0)),
        'R_L': capacity(L, obs, Vv[0], Vv[1], w_range=(0, 1), cut_lo=1),
        'R_T': capacity(L, obs, H[0], H[1], w_range=(-L, -(L - 1)), cut_lo=1),
        'R_R': capacity(L, obs, Vv[0], Vv[1], w_range=(L - 1, L), cut_lo=1, cut_hi=L - 1),
    }


REQ = {'R_B': 4, 'R_L': 3, 'R_T': 2, 'R_R': 1}


def contact_functionals(base):
    """linearised non-overlap among the seven tilted squares and with the walls: every
    (vertex of b, edge line of a) incidence with exact margin 0 at the base, where the vertex lies
    on the closed edge segment; returns dict label -> function(L, sq) -> margin."""
    L0, sq0 = bases()[base]
    out = {}
    for ia in range(len(T)):
        for ib in range(len(T)):
            if ia == ib:
                continue
            a, b = T[ia], T[ib]
            cx, cy, c, s = sq0[a]
            for nm, N, Tg in (('u', (c, s), (-s, c)), ('-u', (-c, -s), (s, -c)),
                              ('v', (-s, c), (c, s)), ('-v', (s, -c), (-c, -s))):
                for k, (px, py) in enumerate(verts(sq0[b])):
                    m = N[0] * (px - cx) + N[1] * (py - cy) - Fr(1, 2)
                    if not m.is_zero():
                        continue
                    tg = Tg[0] * (px - cx) + Tg[1] * (py - cy)
                    tga = tg if sgn(tg) >= 0 else -tg
                    if sgn(tga - Fr(1, 2)) > 0:
                        continue
                    def f(L, sq, a=a, b=b, nm=nm, k=k):
                        cx, cy, c, s = sq[a]
                        N = {'u': (c, s), '-u': (-c, -s), 'v': (-s, c), '-v': (s, -c)}[nm]
                        px, py = verts(sq[b])[k]
                        return N[0] * (px - cx) + N[1] * (py - cy) - Fr(1, 2)
                    out[f'v{k}({b}) on {nm}-edge({a})'] = f
    for i in T:
        for k, (px, py) in enumerate(verts(sq0[i])):
            for lab, g in (('x>=0', px), ('y>=0', py), ('x<=L', L0 - px), ('y<=L', L0 - py)):
                if g.is_zero():
                    def f(L, sq, i=i, k=k, lab=lab):
                        px, py = verts(sq[i])[k]
                        return {'x>=0': px, 'y>=0': py, 'x<=L': L - px, 'y<=L': L - py}[lab]
                    out[f'wall {lab} v{k}({i})'] = f
    return out


def gradient(base, fn):
    """exact gradient (K entries) of fn(L, sq) at the base w.r.t. the 22 parameters (dual jets)."""
    g = []
    val = None
    for k in range(NV):
        v = {k: Fr(1)}
        L, sq, h = moved(base, v, 'dual')
        x = fn(L, sq)
        val = x.p
        g.append(x.q)
    return val, g


def kdot(g, v):
    s = Fr(0)
    for gk, vk in zip(g, v):
        if vk:
            s = s + gk * vk
    return s


# ----------------------------------------------------------------------------- simplex (floats; discovery)
def nnls_support(A, b, iters=5000, want_basis=False):
    """find y >= 0 with A y = b (A: list of columns as float lists) by phase-1 simplex (Bland).
    Returns the support (list of column indices) or None if infeasible."""
    m = len(b)
    n = len(A)
    # tableau rows: m equations, columns n + m artificials
    rows = []
    for i in range(m):
        sign = 1.0 if b[i] >= 0 else -1.0
        rows.append([sign * A[j][i] for j in range(n)] + [1.0 if r == i else 0.0 for r in range(m)] + [sign * b[i]])
    basis = [n + i for i in range(m)]
    ncol = n + m
    for _ in range(iters):
        # reduced costs of phase-1 objective (sum of artificials)
        cost = [0.0] * ncol
        for i in range(m):
            if basis[i] >= n:
                for j in range(ncol):
                    cost[j] -= rows[i][j]
        for i in range(m):
            cost[basis[i]] = 0.0
        enter = None
        for j in range(ncol):
            if cost[j] < -1e-11 and j not in basis:
                enter = j
                break
        if enter is None:
            break
        ratio = None
        leave = None
        for i in range(m):
            a = rows[i][enter]
            if a > 1e-12:
                r = rows[i][-1] / a
                if ratio is None or r < ratio - 1e-15 or (abs(r - ratio) <= 1e-15 and basis[i] < basis[leave]):
                    ratio, leave = r, i
        if leave is None:
            return None
        piv = rows[leave][enter]
        rows[leave] = [x / piv for x in rows[leave]]
        for i in range(m):
            if i != leave and abs(rows[i][enter]) > 0:
                f = rows[i][enter]
                rows[i] = [x - f * y for x, y in zip(rows[i], rows[leave])]
        basis[leave] = enter
    art = sum(rows[i][-1] for i in range(m) if basis[i] >= n)
    if art > 1e-9:
        return None
    if want_basis:
        return [basis[i] for i in range(m) if basis[i] < n]
    return sorted(basis[i] for i in range(m) if basis[i] < n and rows[i][-1] > 1e-13)


def descent_ray(rows, NX, fix_zero=()):
    """exact x (K) with rows.x >= 0 and x[21] = -1 (and x[k] = 0 for k in fix_zero), via a float
    phase-1 basis on the split system [R, -R, -I] (x+, x-, s) and an exact re-solve of that basis."""
    m = len(rows)
    cols = []
    for k in range(NX):
        cols.append(([r[k] for r in rows] + [Fr(1) if k == 21 else Fr(0)] + [Fr(1) if k == j else Fr(0) for j in fix_zero], ('+', k)))
        cols.append(([-r[k] for r in rows] + [Fr(-1) if k == 21 else Fr(0)] + [Fr(-1) if k == j else Fr(0) for j in fix_zero], ('-', k)))
    for i in range(m):
        cols.append(([Fr(-1) if i == j else Fr(0) for j in range(m)] + [Fr(0)] + [Fr(0)] * len(fix_zero), ('s', i)))
    b = [Fr(0)] * m + [Fr(-1)] + [Fr(0)] * len(fix_zero)
    A = [[float(x) for x in c[0]] for c in cols]
    basis = nnls_support(A, [float(x) for x in b], want_basis=True)
    if basis is None:
        return None
    sel = [cols[j][0] for j in basis]
    y = solve_exact(sel, b)
    if y is None or not all(sgn(v) >= 0 for v in y):
        return None
    x = [Fr(0)] * NX
    for yj, j in zip(y, basis):
        kind, k = cols[j][1]
        if kind == '+':
            x[k] = x[k] + yj
        elif kind == '-':
            x[k] = x[k] - yj
    return x


def solve_exact(cols, target):
    """exact least-squares-free solve: find y (K) with sum y_j cols_j = target, cols independent
    (Gaussian elimination in K on the normal system restricted to a maximal independent row set)."""
    n = len(cols)
    m = len(target)
    # augmented matrix rows = parameters
    M = [[cols[j][i] for j in range(n)] + [target[i]] for i in range(m)]
    piv_rows = []
    r = 0
    where = [-1] * n
    for col in range(n):
        sel = None
        for i in range(r, m):
            if not (M[i][col].is_zero() if isinstance(M[i][col], K) else M[i][col] == 0):
                sel = i
                break
        if sel is None:
            continue
        M[r], M[sel] = M[sel], M[r]
        pv = M[r][col]
        inv = pv.inv() if isinstance(pv, K) else 1 / pv
        M[r] = [x * inv for x in M[r]]
        for i in range(m):
            if i != r:
                f = M[i][col]
                if not (f.is_zero() if isinstance(f, K) else f == 0):
                    M[i] = [x - f * y for x, y in zip(M[i], M[r])]
        where[col] = r
        r += 1
    # consistency
    for i in range(r, m):
        z = M[i][-1]
        if not (z.is_zero() if isinstance(z, K) else z == 0):
            return None
    y = []
    for col in range(n):
        y.append(M[where[col]][-1] if where[col] >= 0 else K.const(0))
    return y


def main():
    t0 = time.time()
    base = 'E1'
    L0, sq0 = bases()[base]
    print('strip capacities at E1 (exact):')
    st = strips(L0, sq0)
    for k, x in st.items():
        z = sgn(x - REQ[k]) == 0
        print(f'  {k}: {float(x):.12f}  {"= " + str(REQ[k]) + " exactly" if z else ""}')
        assert sgn(x - REQ[k]) >= 0
    Wb = windows(L0, sq0)
    for k, (reg, x) in Wb.items():
        print(f'  window {k} ({reg}): value {float(x):.3e} {"(exact 0)" if sgn(x) == 0 else ""}')
    tight_strips = [k for k, x in st.items() if sgn(x - REQ[k]) == 0]
    slack_strips = {k: float(x - REQ[k]) for k, x in st.items() if sgn(x - REQ[k]) > 0}
    print(f'  tight strips: {tight_strips}; strips with slack (no first-order constraint): {slack_strips}')
    tight = [k for k, (reg, x) in Wb.items() if sgn(x) == 0 and reg in tight_strips]
    kap = kappas(sq0)
    # gradients of window functionals
    grads = {}
    for k in Wb:
        val, g = gradient(base, lambda L, sq, k=k: windows(L, sq)[k][1])
        grads[k] = g
    Gb = gains(L0, sq0)
    ggrads = {}
    for g in Gb:
        assert sgn(Gb[g][1]) == 0
        val, gg = gradient(base, lambda L, sq, g=g: gains(L, sq)[g][1])
        ggrads[g] = gg
    # validation against the dual kernel on random directions
    rng = random.Random(7)
    nval = 0
    for trial in range(8):
        v = {k: Fr(rng.randint(-20, 20), 10) for k in range(NV)}
        vv = [v.get(k, 0) for k in range(NV)]
        L, sq, h = moved(base, v, 'dual')
        ker = strips(L, sq)
        for reg in tight_strips:
            pred = Fr(0)
            for k in tight:
                if Wb[k][0] != reg:
                    continue
                lk = kdot(grads[k], vv)
                if sgn(lk) < 0:
                    pred = pred + lk / kap[k]
            for g in Gb:
                if Gb[g][0] != reg:
                    continue
                lg = kdot(ggrads[g], vv)
                if sgn(lg) > 0:
                    pred = pred + lg
            diff = ker[reg].q - pred
            assert sgn(diff) == 0, f'validation failed: {reg} trial {trial}: kernel {float(ker[reg].q)} vs {float(pred)}'
            nval += 1
    print(f'validation: D R(v) = sum_j min(l_j(v),0)/kappa_j exactly on {nval} (strip, random direction) '
          f'pairs; dual ties {DUAL_TIES[0]}')
    # contacts
    C = contact_functionals(base)
    cgrads = {}
    for lab, f in C.items():
        val, g = gradient(base, f)
        assert sgn(val) == 0
        cgrads[lab] = g
    print(f'{len(C)} active contact/wall incidences among the seven tilted squares:')
    for lab in C:
        print('   ', lab)
    # First-order problem in x = (v[0..21], z_j for the R_R loss windows):
    #   l_j(v) >= 0 for tight windows of R_B, R_L (their strip has no gain term: each must hold);
    #   R_R: l_j(v)/kappa_j - z_j >= 0, -z_j >= 0 (z_j <= min(l_j/kappa_j, 0)), sum z_j + G5(v) >= 0;
    #   contacts and walls >= 0.   Farkas: no x with all rows >= 0 and dL < 0  <=>  e_L in cone(rows).
    rr = [k for k in tight if Wb[k][0] == 'R_R']
    NX = NV + len(rr)
    rows, labels = [], []
    def ext(g, zc=None):
        r = list(g) + [Fr(0)] * len(rr)
        if zc:
            for idx, val in zc.items():
                r[NV + idx] = val
        return r
    for k in tight:
        if Wb[k][0] == 'R_R':
            continue
        rows.append(ext(grads[k])); labels.append(k)
    for idx, k in enumerate(rr):
        rows.append(ext([x / kap[k] for x in grads[k]], {idx: Fr(-1)})); labels.append(f'{k}/kappa - z_{k}')
        rows.append(ext([Fr(0)] * NV, {idx: Fr(-1)})); labels.append(f'-z_{k}')
    rows.append(ext(ggrads['G5'], {idx: Fr(1) for idx in range(len(rr))})); labels.append('sum z + G5 (R_R)')
    for lab in C:
        rows.append(ext(cgrads[lab])); labels.append(lab)
    eL = [Fr(0)] * NX
    eL[21] = Fr(1)
    Af = [[float(x) for x in r] for r in rows]
    supp = nnls_support(Af, [float(x) for x in eL])
    record = {'tight_windows': tight, 'tight_strips': tight_strips, 'slack_strips': slack_strips,
              'gains': list(Gb), 'contacts': list(C), 'strips_at_E1': {k: float(x) for k, x in st.items()},
              'rows': labels}
    if supp is None:
        print('float phase-1 finds NO Farkas certificate; searching an exact descent ray')
        ray = descent_ray(rows, NX)
        if ray is None:
            record['status'] = 'undecided (no certificate, no ray found)'
        else:
            vals = [kdot(r, ray) for r in rows]
            assert all(sgn(x) >= 0 for x in vals) and sgn(ray[21] + 1) == 0
            print('EXACT first-order descent ray (dL = -1), entries in K:')
            for k in range(NX):
                if sgn(ray[k]) != 0:
                    nm = PNAMES[k] if k < NV else f'z{k - NV}'
                    print(f'   {nm:6s} {float(ray[k]):+.10f}')
            rot = [PNAMES[k] for k in range(NV) if k % 3 == 2 and k < 21 and sgn(ray[k]) != 0]
            print(f'   rotation components used: {rot or "none"}')
            record['status'] = 'first-order descent ray exists (exact, K): frame-TI is NOT first-order rigid at E1'
            record['ray'] = {(PNAMES[k] if k < NV else f'z{k - NV}'): float(ray[k]) for k in range(NX)}
            ray_t = descent_ray(rows, NX, fix_zero=tuple(k for k in range(21) if k % 3 == 2))
            if ray_t is None:
                print('no translation-only descent ray (rotations fixed at 0)')
                record['translation_only_ray'] = None
            else:
                vals = [kdot(r, ray_t) for r in rows]
                assert all(sgn(x) >= 0 for x in vals) and sgn(ray_t[21] + 1) == 0
                print('EXACT translation-only descent ray (dL = -1):')
                for k in range(NX):
                    if sgn(ray_t[k]) != 0:
                        nm = PNAMES[k] if k < NV else f'z{k - NV}'
                        print(f'   {nm:6s} {float(ray_t[k]):+.10f}')
                record['translation_only_ray'] = {(PNAMES[k] if k < NV else f'z{k - NV}'): float(ray_t[k]) for k in range(NX)}
                RESULT['ray_t'] = ray_t
    else:
        cols = [rows[j] for j in supp]
        y = solve_exact(cols, eL)
        good = y is not None and all(sgn(x) >= 0 for x in y)
        if good:
            for i in range(NX):
                sres = Fr(0)
                for yj, cj in zip(y, cols):
                    sres = sres + yj * cj[i]
                assert sgn(sres - eL[i]) == 0
        print(f'Farkas certificate on support of size {len(supp)}: exact and nonnegative: {good}')
        for j, yj in zip(supp, y or []):
            print(f'   y[{labels[j]}] = {float(yj):.10f}')
        record['status'] = ('min dL = 0 at first order (exact Farkas certificate in K)' if good
                            else 'float support found but exact certificate failed')
        record['certificate'] = {labels[j]: float(yj) for j, yj in zip(supp, y or [])}
    # gradients table (floats for the record; exact values are recomputed by this script)
    record['gradients'] = {lab: [float(x) for x in r] for lab, r in zip(labels, rows)}
    record['param_names'] = PNAMES[:NV]
    with open(os.path.join(HERE, 'logs', 'first_order.json'), 'w', encoding='utf-8', newline=chr(10)) as f:
        json.dump(record, f, indent=1)
    print(f'status: {record["status"]}   ({time.time() - t0:.0f} s)')
    print('FIRST-ORDER RECORD: DONE')


if __name__ == '__main__':
    main()
