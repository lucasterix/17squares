"""cons-lpx exact step (Python 3.12 stdlib, fractions only; never run with python -O).

Given exact rational (cos, sin) per square, a branch assignment beta (136 branch ids) and a
float-proposed LP basis (35 row ids), re-solve the fixed-angle branch LP exactly:
  * solve A_B z = b_B in Fractions; if some row is violated, continue with exact dual-simplex
    pivots (Bland's rule) from that basis until the basic point is feasible (optimality of the
    cell is recorded but not needed: a certificate needs feasibility only);
  * fallback: exact uniform dilation of the centres (never used silently; recorded);
  * independent exact admissibility check of the ACTUAL squares (68 vertex-wall conditions and
    136 pairs via the separating-axis test on the 4 edge normals), not of the LP rows;
  * write CANDIDATE_FORMAT JSON and run the master verifier (inputs/verify_rational_packing.py).
Row conventions are those of lpx.js (see its header).  LP rows are used only in the trivial
direction: a satisfied branch row implies disjoint interiors (DERIVATION.tex Thm 1, <= part).
"""
from fractions import Fraction as F
import json, subprocess, sys, os, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
N, NV, NP, NW, NR, IL = 17, 35, 136, 68, 204, 34
PAIRS = [(i, j) for i in range(N) for j in range(i + 1, N)]


def rat(v):
    if isinstance(v, F):
        return v
    if isinstance(v, int):
        return F(v)
    return F(str(v))


def geom(cos_list, sin_list):
    c = [rat(v) for v in cos_list]
    s = [rat(v) for v in sin_list]
    for i in range(N):
        assert c[i] * c[i] + s[i] * s[i] == 1, ('norm', i)
    h = [(abs(c[i]) + abs(s[i])) / 2 for i in range(N)]
    tau = []
    for (i, j) in PAIRS:
        cd = c[i] * c[j] + s[i] * s[j]
        sd = c[i] * s[j] - s[i] * c[j]
        tau.append((1 + abs(cd) + abs(sd)) / 2)
    return c, s, h, tau


def branch_normal(c, s, p, b):
    i, j = PAIRS[p]
    o = j if (b & 4) else i
    k = (b >> 1) & 1
    sg = -1 if (b & 1) else 1
    if k == 0:
        nx, ny = c[o], s[o]
    else:
        nx, ny = -s[o], c[o]
    return sg * nx, sg * ny


def row(c, s, h, tau, beta, r):
    """sparse row {var: coef}, rhs"""
    if r < NW:
        i, t = r >> 2, r & 3
        if t == 0:
            return {i: F(1)}, h[i]
        if t == 1:
            return {i: F(-1), IL: F(1)}, h[i]
        if t == 2:
            return {17 + i: F(1)}, h[i]
        return {17 + i: F(-1), IL: F(1)}, h[i]
    p = r - NW
    i, j = PAIRS[p]
    nx, ny = branch_normal(c, s, p, beta[p])
    d = {}
    for var, coef in ((j, nx), (17 + j, ny), (i, -nx), (17 + i, -ny)):
        if coef != 0:
            d[var] = d.get(var, F(0)) + coef
    return d, tau[p]


def solve_dense(M, rhs):
    """Solve M x = rhs exactly (M list of lists of Fractions, square). Returns None if singular."""
    n = len(M)
    A = [list(M[r]) + [rhs[r]] for r in range(n)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if A[r][col] != 0:
                piv = r
                break
        if piv is None:
            return None
        A[col], A[piv] = A[piv], A[col]
        pv = A[col][col]
        rowc = A[col]
        for r in range(n):
            if r != col and A[r][col] != 0:
                f = A[r][col] / pv
                ar = A[r]
                for k in range(col, n + 1):
                    if rowc[k] != 0:
                        ar[k] -= f * rowc[k]
    return [A[r][n] / A[r][r] for r in range(n)]


def exact_lp(cos_list, sin_list, beta, basis, max_pivots=60, log=None):
    c, s, h, tau = geom(cos_list, sin_list)
    rows = [row(c, s, h, tau, beta, r) for r in range(NR)]
    basis = list(basis)
    info = {'pivots': 0, 'dual_feasible_start': None}
    for it in range(max_pivots + 1):
        M = [[rows[r][0].get(k, F(0)) for k in range(NV)] for r in basis]
        z = solve_dense(M, [rows[r][1] for r in basis])
        if z is None:
            return None, dict(info, error='singular basis')
        MT = [[M[r][k] for r in range(NV)] for k in range(NV)]
        eL = [F(0)] * NV
        eL[IL] = F(1)
        y = solve_dense(MT, eL)
        if it == 0:
            info['dual_feasible_start'] = all(v >= 0 for v in y)
        slack = []
        for r in range(NR):
            d, rhs = rows[r]
            slack.append(sum(coef * z[k] for k, coef in d.items()) - rhs)
        viol = [r for r in range(NR) if slack[r] < 0 and r not in basis]
        if not viol:
            info.update(primal_feasible=True, dual_feasible=all(v >= 0 for v in y),
                        min_slack=str(min(slack)), n_tight=sum(1 for v in slack if v == 0))
            return {'z': z, 'y': y, 'basis': basis, 'slack': slack, 'c': c, 's': s, 'h': h, 'tau': tau}, info
        if it == max_pivots:
            break
        # exact dual simplex step (primal simplex on max b^T y, A^T y = e_L, y >= 0), Bland's rule
        q = viol[0]
        dq, _ = rows[q]
        aq = [dq.get(k, F(0)) for k in range(NV)]
        w = solve_dense(MT, aq)  # A_B^T w = A_q^T
        best = None
        for rr in range(NV):
            if w[rr] > 0:
                ratio = max(y[rr], F(0)) / w[rr]
                if best is None or ratio < best[0] or (ratio == best[0] and basis[rr] < basis[best[1]]):
                    best = (ratio, rr)
        if best is None:
            return None, dict(info, error='exact LP infeasible (dual unbounded) for this branch cell')
        basis[best[1]] = q
        info['pivots'] += 1
    return None, dict(info, error='pivot limit')


def vertices(x, y, c, s):
    return [(x + (a * c - b * s) / 2, y + (a * s + b * c) / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def check_packing(L, xs, ys, cs, ss):
    """Independent exact admissibility check of actual squares. Returns dict."""
    for i in range(N):
        assert cs[i] * cs[i] + ss[i] * ss[i] == 1
    P = [vertices(xs[i], ys[i], cs[i], ss[i]) for i in range(N)]
    wall_min = None
    for i in range(N):
        for (vx, vy) in P[i]:
            m = min(vx, vy, L - vx, L - vy)
            wall_min = m if wall_min is None else min(wall_min, m)
    pair_min = None
    worst = None
    for (i, j) in PAIRS:
        best = None
        for o in (i, j):
            for (nx, ny) in ((cs[o], ss[o]), (-ss[o], cs[o])):
                a = [nx * vx + ny * vy for vx, vy in P[i]]
                b = [nx * vx + ny * vy for vx, vy in P[j]]
                gap = max(min(b) - max(a), min(a) - max(b))
                if best is None or gap > best:
                    best = gap
        if pair_min is None or best < pair_min:
            pair_min, worst = best, (i, j)
    ok = wall_min >= 0 and pair_min >= 0
    return {'admissible': ok, 'min_wall_margin': wall_min, 'min_pair_gap': pair_min, 'worst_pair': worst}


def dilate_fix(L, xs, ys, cs, ss):
    """Exact fallback: scale centres by lam >= 1 (rounded up to a short rational) so every pair has a
    separating axis with gap >= 0 at scale lam; then translate/shrink-wrap L.  Pair gaps on a fixed
    axis n are n.(a_j-a_i) - (h_i(n)+h_j(n)); scaling a by lam multiplies n.(a_j - a_i)."""
    lam = F(1)
    for (i, j) in PAIRS:
        bestr = None
        for o in (i, j):
            for (nx, ny) in ((cs[o], ss[o]), (-ss[o], cs[o])):
                d = nx * (xs[j] - xs[i]) + ny * (ys[j] - ys[i])
                hi = (abs(nx * cs[i] + ny * ss[i]) + abs(-nx * ss[i] + ny * cs[i])) / 2
                hj = (abs(nx * cs[j] + ny * ss[j]) + abs(-nx * ss[j] + ny * cs[j])) / 2
                need = hi + hj
                for dd in (d, -d):
                    if dd > 0:
                        r = need / dd
                        if bestr is None or r < bestr:
                            bestr = r
        if bestr is not None and bestr > lam:
            lam = bestr
    den = 10 ** 30
    lam = F(-((-lam.numerator * den) // lam.denominator), den)  # ceil to 1e-30
    X = [lam * v for v in xs]
    Y = [lam * v for v in ys]
    hw = [(abs(cs[i]) + abs(ss[i])) / 2 for i in range(N)]
    mx = min(X[i] - hw[i] for i in range(N))
    my = min(Y[i] - hw[i] for i in range(N))
    X = [v - mx for v in X]
    Y = [v - my for v in Y]
    L2 = max(max(X[i] + hw[i] for i in range(N)), max(Y[i] + hw[i] for i in range(N)))
    return L2, X, Y, lam


def candidate_json(L, xs, ys, cs, ss):
    return {'L': str(L), 'squares': [{'x': str(xs[i]), 'y': str(ys[i]), 'cos': str(cs[i]), 'sin': str(ss[i])} for i in range(N)]}


def run_master(path, require_improvement=False):
    cmd = [sys.executable, os.path.join(HERE, 'inputs', 'verify_rational_packing.py'), path]
    if require_improvement:
        cmd.append('--require-improvement')
    pr = subprocess.run(cmd, capture_output=True, text=True)
    out = json.loads(pr.stdout)
    out.pop('pair_witnesses', None)
    return pr.returncode, out


def compare_U(Lf):
    sys.path.insert(0, os.path.join(HERE, 'inputs'))
    import verify_rational_packing as V
    return V.compare_reference(Lf)


def exact_step(cell, out_prefix, run_verifier=True, max_pivots=60):
    """cell: {'cos':[17 str], 'sin':[17 str], 'beta':[136], 'basis':[35]} -> writes out_prefix.exact.json etc."""
    res, info = exact_lp(cell['cos'], cell['sin'], cell['beta'], cell['basis'], max_pivots=max_pivots)
    rec = {'lp_info': info}
    cs = [rat(v) for v in cell['cos']]
    ss = [rat(v) for v in cell['sin']]
    if res is None:
        if 'x_float' not in cell:
            rec['status'] = 'exact LP step failed: ' + info.get('error', '?')
            return rec
        # fallback from float positions rounded to 1e-12 + exact dilation
        xs = [F(round(v * 10 ** 12), 10 ** 12) for v in cell['x_float']]
        ys = [F(round(v * 10 ** 12), 10 ** 12) for v in cell['y_float']]
        L, xs, ys, lam = dilate_fix(None, xs, ys, cs, ss)
        rec['fallback'] = 'dilation from float positions, lam=%s' % lam
    else:
        z = res['z']
        L = z[IL]
        xs, ys = z[:17], z[17:34]
        rec['cell_optimal_exact'] = info.get('dual_feasible')
        rec['stress_rows'] = [[res['basis'][r], str(res['y'][r])] for r in range(NV) if res['y'][r] > 0]
    chk = check_packing(L, xs, ys, cs, ss)
    if not chk['admissible']:
        L2, xs, ys, lam = dilate_fix(L, xs, ys, cs, ss)
        rec['fallback'] = 'exact dilation lam=%s' % lam
        L = L2
        chk = check_packing(L, xs, ys, cs, ss)
    rec['own_check'] = {'admissible': chk['admissible'], 'min_wall_margin': str(chk['min_wall_margin']),
                        'min_pair_gap': str(chk['min_pair_gap'])}
    rec['L'] = str(L)
    rec['L_float'] = float(L)
    rec['L_digits'] = len(str(L))
    rec['compare_U'] = compare_U(L)
    cand = candidate_json(L, xs, ys, cs, ss)
    path = out_prefix + '.exact.json'
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(cand, f, indent=1)
    rec['candidate_path'] = os.path.relpath(path, HERE).replace('\\', '/')
    with open(path, 'rb') as f:
        rec['candidate_sha256'] = hashlib.sha256(f.read()).hexdigest()
    if run_verifier:
        code, out = run_master(path)
        rec['master_verifier'] = {'exit': code, 'geometry': out.get('geometry'),
                                  'comparison_to_reference_U': out.get('comparison_to_reference_U'),
                                  'minimum_wall_margin': out.get('minimum_wall_margin')}
        if rec['compare_U'] == 'less':
            code2, out2 = run_master(path, require_improvement=True)
            rec['master_verifier_require_improvement'] = {'exit': code2, 'strict_improvement': out2.get('strict_improvement_over_reference')}
    rec['status'] = 'ok'
    return rec


if __name__ == '__main__':
    # usage: python exact_lpx.py CELL.json OUT_PREFIX
    cell = json.load(open(sys.argv[1], encoding='utf-8'))
    rec = exact_step(cell, sys.argv[2])
    with open(sys.argv[2] + '.exact_record.json', 'w', encoding='utf-8', newline='\n') as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({k: v for k, v in rec.items() if k not in ('stress_rows',)}, indent=1))
