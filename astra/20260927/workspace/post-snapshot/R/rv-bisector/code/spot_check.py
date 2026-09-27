"""rv-bisector: INDEPENDENT spot-checker for g4b's bisector certificates (different code path: the LP rows are rebuilt
here from the tex definitions (tex/g4b_full.tex Def. 3.x/4.x, Lemma lem:bisector) and the link tables typed from the
geometry docstrings; nothing is imported from g4b's geom.py or the C++ checkers).

Per selected root:
  (P) point part, EXACT-ish (mpmath, 40 digits): for EVERY node certificate of the root, at the box centre, take the
      certificate's basis (row names), solve B x = r, lambda = B^{-T}(-e_L); check primal feasibility of x for all rows
      (max violation), dual feasibility (min lambda), and g0 = x_L >= stored primary bound; compare g0 with a full LP
      solve (HiGHS) at the centre (basis optimality).
  (B) box part, FLOAT: for every leaf, sample points in the leaf box; the bisector LP value must be >= target;
      also the ORIGINAL branched LP (min over 2^|pp| branches) at the same points must be >= the bisector value
      (G_bf <= G, the lemma in LP form) -- records the loss G - G_bf.
Root boxes and tree-walk conventions are re-implemented from the checker documentation (pre-order, split at the
midpoint, lower half first; orthant bit (4-u) of orth for frame tilt u; far roots = cell x full window box).
Usage: spot_check.py <cert.jsonl> <kind: l3loc|l3far|archfar> [--roots idx,idx|tightest:N|random:N] [--samples S]
       spot_check.py --compare-geom   (numerical comparison of my rows with g4b's geom.build_rows at random points)
"""
import sys, json, math, random, argparse, time
from fractions import Fraction as F
import mpmath as mp
import numpy as np
from scipy.optimize import linprog

U = mp.mpf('4.675530093604550951634')
TARGET = 4.675530093604551 + 1e-5          # checker target U_HI + 1e-5 (float; the checker rounds up twice)
W = F(1, 10)                                # window in degrees
KAPPA_BB = F(17455, 10**7)                  # >= sin(0.1 deg)   (checker: 0.0017455)
KAPPA_FF = F(34908, 10**7)                  # >= sin(0.2 deg)   (checker: 0.0034908)

# ---------------------------------------------------------------- definitions typed from the tex
DEFS = {
    'l3': dict(
        squares=(0, 1, 2, 3, 4, 5, 6, 8, 11, 13, 14, 16), block={0, 1, 2, 3, 4, 5, 6},
        params=('t', 'g', 'r0', 'r1', 'r4', 'r3', 'r2', 'd8', 'd11', 'd13', 'd14', 'd16'),
        angle={6: ('t',), 0: ('t', 'r0'), 1: ('t', 'r1'), 4: ('t', 'r4'), 3: ('t', 'r1', 'r3'), 2: ('t', 'r1', 'r3', 'r2'),
               5: ('g',), 8: ('d8',), 11: ('d11',), 13: ('d13',), 14: ('d14',), 16: ('d16',)},
        # name, A, B, kind, axis index k of the candidate normal(s)
        # name, A, B, kind, axis index k, owner of the separation normal (from the word: Q11<=_u Q0, Q13<=_e2 Q4, ...)
        links=[('L1', 0, 6, 'bb', 0, None), ('L2', 11, 0, 'bf', 0, 0), ('L3', 1, 3, 'bb', 1, None), ('L4', 6, 1, 'bb', 1, None),
               ('L5', 2, 3, 'bb', 0, None), ('L6', 16, 2, 'bf', 0, 2), ('L7', 4, 6, 'bb', 1, None), ('L8', 13, 4, 'bf', 1, 13),
               ('L9', 11, 5, 'bf', 1, 5), ('L10', 5, 16, 'bf', 1, 5), ('L11', 6, 14, 'bf', 0, 6), ('L12', 14, 8, 'ff', 1, None)],
        pp=('L1', 'L3', 'L4', 'L5', 'L7', 'L12')),
    'arch': dict(
        squares=(9, 3, 13, 15, 1, 16, 14, 4, 10), block={13, 15, 14, 16},
        params=('a', 'b', 'r15', 'r16', 'd9', 'd3', 'd1', 'd4', 'd10'),
        angle={13: ('a',), 15: ('a', 'r15'), 14: ('b',), 16: ('b', 'r16'), 9: ('d9',), 3: ('d3',), 1: ('d1',), 4: ('d4',),
               10: ('d10',)},
        # word: Q9<=_e2 Q3<=_e2 Q13<=_nR Q15<=_nR Q1, Q10<=_e2 Q4<=_e2 Q14<=_nL Q16<=_nL Q1; e2 of Q3/Q4 = frame-owned normals
        links=[('L1', 9, 3, 'ff', 1, None), ('L2', 3, 13, 'bf', 1, 3), ('L3', 13, 15, 'bb', 1, None), ('L4', 15, 1, 'bf', 1, 15),
               ('L5', 10, 4, 'ff', 1, None), ('L6', 4, 14, 'bf', 1, 4), ('L7', 14, 16, 'bb', 0, None), ('L8', 16, 1, 'bf', 0, 16)],
        pp=('L1', 'L3', 'L5', 'L7')),
}


def link_axes(defn, name, A, B, kind, k, owner):
    """candidate normals N and transverse axes T from (kind, k, owner) -- derived, not copied from a table."""
    if kind == 'bf':
        other = B if owner == A else A
        N = [(owner, k)]
        T = [(owner, 1 - k), (other, 0), (other, 1)]
    else:
        N = [(A, k), (B, k)]
        T = [(A, 1 - k), (B, 1 - k)]
    return N, T


def angles(defn, p):
    return {q: sum(p[nm] for nm in comb) for q, comb in defn['angle'].items()}


def build_rows(defn, p, variant='bis', branch=None, num=mp.mpf, cosf=mp.cos, sinf=mp.sin):
    """rows (name, {var: coef}, rhs) of  A z <= rhs ; z = (x_q, y_q)_q, L ; p: param -> value in DEGREES (num type)."""
    sq = defn['squares']
    vi = {}
    for i, q in enumerate(sq):
        vi[(q, 'x')] = 2 * i; vi[(q, 'y')] = 2 * i + 1
    iL = 2 * len(sq)
    torad = num(mp.pi) / 180 if num is mp.mpf else math.pi / 180
    ang = {q: v * torad for q, v in angles(defn, p).items()}
    cs = {q: (cosf(ang[q]), sinf(ang[q])) for q in sq}
    half, one = num(1) / 2, num(1)

    def u(q, k):
        c, s = cs[q]
        return (c, s) if k == 0 else (-s, c)

    rows = []
    for q in sq:
        c, s = cs[q]
        oms = [('', c + s)] if q in defn['block'] else [('+', c + s), ('-', c - s)]
        for coord in ('x', 'y'):
            iv = vi[(q, coord)]
            for sfx, om in oms:
                rows.append(('W%d%slo%s' % (q, coord, sfx), {iv: -one}, -half * om))
                rows.append(('W%d%shi%s' % (q, coord, sfx), {iv: one, iL: -one}, -half * om))
    for (nm, A, B, kind, k, owner) in defn['links']:
        N, T = link_axes(defn, nm, A, B, kind, k, owner)
        ixA, iyA, ixB, iyB = vi[(A, 'x')], vi[(A, 'y')], vi[(B, 'x')], vi[(B, 'y')]

        def sep_row(name, n, rho):   # n.(zB - zA) >= rho
            rows.append((name, {ixB: -n[0], iyB: -n[1], ixA: n[0], iyA: n[1]}, -rho))

        if kind == 'bf':
            blk, frm = (A, B) if A in defn['block'] else (B, A)
            a = ang[blk] - ang[frm]
            rho = half * (one + cosf(a) + sinf(a))
            rhobar = rho
            sep_row('S' + nm, u(*N[0]), rho)
        else:
            r = ang[B] - ang[A]
            kappa = num(KAPPA_BB.numerator) / KAPPA_BB.denominator if kind == 'bb' else num(KAPPA_FF.numerator) / KAPPA_FF.denominator
            rhobar = half * (one + cosf(r) + kappa)
            if variant == 'bis':
                psi = ang[A] + (half * r) + (k * num(mp.pi) / 2 if num is mp.mpf else k * math.pi / 2)
                nbar = (cosf(psi), sinf(psi))            # u_{psi_A + r/2}, psi_A = phi_A + k pi/2 (Lemma lem:bisector)
                sep_row('S' + nm, nbar, cosf(half * r) - one / 100000)
            else:
                bit = branch.get(nm, 0)
                n = u(*N[bit])
                sep_row('S' + nm + '+', n, half * (one + cosf(r) + sinf(r)))
                sep_row('S' + nm + '-', n, half * (one + cosf(r) - sinf(r)))
        for (q, kk) in T:
            m = u(q, kk)
            rows.append(('T%s_%d%d+' % (nm, q, kk), {ixB: m[0], iyB: m[1], ixA: -m[0], iyA: -m[1]}, rhobar))
            rows.append(('T%s_%d%d-' % (nm, q, kk), {ixB: -m[0], iyB: -m[1], ixA: m[0], iyA: m[1]}, rhobar))
        for (q, kk) in N:
            n = u(q, kk)
            rows.append(('N%s_%d%d' % (nm, q, kk), {ixB: -n[0], iyB: -n[1], ixA: n[0], iyA: n[1]}, rhobar))
    return rows, iL + 1, iL


def lp_value(rows, nv, iL):
    A = np.zeros((len(rows), nv)); b = np.zeros(len(rows))
    for i, (nm, co, rhs) in enumerate(rows):
        for j, v in co.items():
            A[i, j] = float(v)
        b[i] = float(rhs)
    c = np.zeros(nv); c[iL] = 1.0
    res = linprog(c, A_ub=A, b_ub=b, bounds=[(None, None)] * nv, method='highs')
    if res.status != 0:
        return None
    return float(res.fun)


def branched_value(defn, p):
    pp = defn['pp']
    best = None
    for bits in range(1 << len(pp)):
        br = {pp[t]: (bits >> (len(pp) - 1 - t)) & 1 for t in range(len(pp))}
        rows, nv, iL = build_rows(defn, p, 'orig', br, num=float, cosf=math.cos, sinf=math.sin)
        v = lp_value(rows, nv, iL)
        if v is not None and (best is None or v < best):
            best = v
    return best


def point_check(defn, p, basis):
    """exact-ish point part: basis square system at parameter point p (mpmath)."""
    rows, nv, iL = build_rows(defn, p, 'bis', num=mp.mpf)
    byname = {nm: (co, rhs) for nm, co, rhs in rows}
    for nm in basis:
        if nm not in byname:
            return dict(err='unknown row ' + nm)
    n = nv
    if len(basis) != n or len(set(basis)) != n:
        return dict(err='basis size')
    B = mp.matrix(n, n); rb = mp.matrix(n, 1)
    for i, nm in enumerate(basis):
        co, rhs = byname[nm]
        for j, v in co.items():
            B[i, j] = v
        rb[i] = rhs
    try:
        x = mp.lu_solve(B, rb)
        e = mp.matrix(n, 1); e[iL] = -1
        lam = mp.lu_solve(B.T, e)
    except ZeroDivisionError:
        return dict(err='singular basis')
    viol = mp.mpf(0)
    for nm, co, rhs in rows:
        s = sum(v * x[j] for j, v in co.items())
        viol = max(viol, s - rhs)
    # slack penalty of the S4.2 calculus for dual-infeasible (reused) bases: pen = sum_{lam_i<0} |lam_i| S_type
    SB = {'W': mp.mpf('3.68'), 'S': mp.mpf('4.25'), 'T': mp.mpf('2.5'), 'N': mp.mpf('6.5')}
    pen = sum(-lam[i] * SB[basis[i][0]] for i in range(n) if lam[i] < 0)
    return dict(g0=x[iL], minlam=min(lam[i] for i in range(n)), viol=viol, pen=pen)


# ---------------------------------------------------------------- root boxes and tree walk
def root_box(kind, d):
    w = W
    if kind == 'l3loc':
        t0, g0 = F(d['t0']), F(d['g0'])
        lo = {'t': t0, 'g': g0}; hi = {'t': t0 + F(1, 4), 'g': g0 + F(1, 4)}
        for nm in ('r0', 'r1', 'r4', 'r3', 'r2'):
            lo[nm], hi[nm] = -w, w
        frm = ('d8', 'd11', 'd13', 'd14', 'd16')
        for u, nm in enumerate(frm):
            bit = (int(d['orth']) >> (4 - u)) & 1
            lo[nm], hi[nm] = (F(0), w) if bit else (-w, F(0))
        return DEFS['l3'], lo, hi
    if kind == 'l3far':
        t0, g0 = F(d['t0']), F(d['g0'])
        assert t0 == 10 + d['k'] and g0 == 10 + d['l'] and d['orth'] == -1 and d['slab'] == '1'
        lo = {'t': t0, 'g': g0}; hi = {'t': t0 + 1, 'g': g0 + 1}
        for nm in DEFS['l3']['params'][2:]:
            lo[nm], hi[nm] = -w, w
        return DEFS['l3'], lo, hi
    if kind == 'archfar':
        a0, b0 = F(d['a0']), F(d['b0'])
        # cell (i, j): tau_R in [10+i, 11+i] <-> a = 90 - tau_R in [79-i, 80-i]; tau_L = b in [10+j, 11+j]
        assert a0 == 79 - d['i'] and b0 == 10 + d['j'] and d['orth'] == -1 and d['slab'] == '1' and d['i'] <= d['j']
        lo = {'a': a0, 'b': b0}; hi = {'a': a0 + 1, 'b': b0 + 1}
        for nm in DEFS['arch']['params'][2:]:
            lo[nm], hi[nm] = -w, w
        return DEFS['arch'], lo, hi
    raise ValueError(kind)


def walk(defn, tree, pos, lo, hi, out, depth=0):
    """pre-order tree walk; out: list of (lo, hi, certs, is_leaf)."""
    e = tree[pos]; pos += 1
    split, certs = e[0], e[1]
    out.append((dict(lo), dict(hi), certs, split < 0))
    if split < 0:
        return pos
    nm = defn['params'][split]
    m = (lo[nm] + hi[nm]) / 2
    assert lo[nm] < m < hi[nm]
    hi1 = dict(hi); hi1[nm] = m
    lo2 = dict(lo); lo2[nm] = m
    pos = walk(defn, tree, pos, lo, hi1, out, depth + 1)
    pos = walk(defn, tree, pos, lo2, hi, out, depth + 1)
    return pos


def check_root(kind, d, samples, rng, do_branched=True, debug=None):
    defn, lo, hi = root_box(kind, d)
    out = []
    pos = walk(defn, d['tree'], 0, lo, hi, out)
    assert pos == len(d['tree']), 'trailing tree entries'
    res = dict(nodes=len(out), leaves=sum(1 for o in out if o[3]), certs=0, point_bad=0, min_g0pen_minus_stored=None,
               min_g0pen_minus_target=None, min_lam=None, max_pen=None, max_viol=None, min_lp_minus_g0pen=None, max_g0_vs_lp=None,
               min_lp_sample=None, max_loss=None, min_G_minus_Gbf=None, nsamples=0, pending_bad=0, dbg_n=0, dbg_max_dg0=None, dbg_min_cpen_minus_pen=None)
    dbg = list(debug) if debug else None
    for (blo, bhi, certs, leaf) in out:
        if leaf and len(certs) != 1:
            res['pending_bad'] += 1      # branch-free tree: exactly one certificate (branch 0) at every leaf
        for c in certs:
            bi, basis, stored = c[0], c[1], c[2]
            if bi != 0:
                res['pending_bad'] += 1
            res['certs'] += 1
            centre = {nm: (blo[nm] + bhi[nm]) / 2 for nm in defn['params']}
            pc = point_check(defn, {nm: mp.mpf(v.numerator) / v.denominator for nm, v in centre.items()}, basis)
            if 'err' in pc:
                res['point_bad'] += 1; print('  POINT ERR', pc['err']); continue
            g0pen = pc['g0'] - pc['pen']
            dg = float(g0pen - mp.mpf(repr(stored)))       # primary's stored bound <= g0 - loss - pen <= g0 - pen
            res['min_g0pen_minus_stored'] = dg if res['min_g0pen_minus_stored'] is None else min(res['min_g0pen_minus_stored'], dg)
            dt = float(g0pen) - TARGET
            res['min_g0pen_minus_target'] = dt if res['min_g0pen_minus_target'] is None else min(res['min_g0pen_minus_target'], dt)
            ml = float(pc['minlam']); res['min_lam'] = ml if res['min_lam'] is None else min(res['min_lam'], ml)
            mpn = float(pc['pen']); res['max_pen'] = mpn if res['max_pen'] is None else max(res['max_pen'], mpn)
            mv = float(pc['viol']); res['max_viol'] = mv if res['max_viol'] is None else max(res['max_viol'], mv)
            # weak duality with slack penalty at the centre: full LP value >= g0 - pen; and |LP - g0| small when lam >= 0
            rows, nv, iL = build_rows(defn, {nm: float(v) for nm, v in centre.items()}, 'bis', num=float, cosf=math.cos, sinf=math.sin)
            v = lp_value(rows, nv, iL)
            dl = (v - float(g0pen)) if v is not None else float('-inf')
            res['min_lp_minus_g0pen'] = dl if res['min_lp_minus_g0pen'] is None else min(res['min_lp_minus_g0pen'], dl)
            dv = abs(v - float(pc['g0'])) if v is not None else float('inf')
            res['max_g0_vs_lp'] = dv if res['max_g0_vs_lp'] is None else max(res['max_g0_vs_lp'], dv)
            # validity needs only dual feasibility (with the slack penalty): primal infeasibility of a reused basis (mv > 0) is informational
            if dg < -1e-9 or dt < 0 or dl < -1e-9:
                res['point_bad'] += 1
            if dbg is not None and dbg:
                cg0, cpen = dbg.pop(0)                      # checker's own g0.lo and pen for this certificate (walk order)
                res['dbg_n'] += 1
                d1 = abs(cg0 - float(pc['g0'])); d2 = cpen - float(pc['pen'])   # checker pen uses the box-wide Lambda: must be >= my centre pen
                res['dbg_max_dg0'] = d1 if res['dbg_max_dg0'] is None else max(res['dbg_max_dg0'], d1)
                res['dbg_min_cpen_minus_pen'] = d2 if res['dbg_min_cpen_minus_pen'] is None else min(res['dbg_min_cpen_minus_pen'], d2)
                if d1 > 1e-9 or d2 < -1e-12:
                    res['point_bad'] += 1
        if leaf and samples > 0:
            for s in range(samples):
                if s == 0:
                    p = {nm: float(blo[nm]) for nm in defn['params']}          # low corner
                elif s == 1:
                    p = {nm: float(bhi[nm]) for nm in defn['params']}          # high corner
                else:
                    p = {nm: float(blo[nm]) + rng.random() * float(bhi[nm] - blo[nm]) for nm in defn['params']}
                rows, nv, iL = build_rows(defn, p, 'bis', num=float, cosf=math.cos, sinf=math.sin)
                v = lp_value(rows, nv, iL)
                res['nsamples'] += 1
                res['min_lp_sample'] = v if res['min_lp_sample'] is None else min(res['min_lp_sample'], v)
                if do_branched:
                    G = branched_value(defn, p)
                    loss = G - v
                    res['max_loss'] = loss if res['max_loss'] is None else max(res['max_loss'], loss)
                    res['min_G_minus_Gbf'] = loss if res['min_G_minus_Gbf'] is None else min(res['min_G_minus_Gbf'], loss)
    return res


def compare_geom():
    """numerical comparison of my rows with g4b's geom.build_rows (read-only import) at random points."""
    import importlib.util, os
    G = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell/code'
    os.environ['G4B_W'] = '1/10'
    rng = random.Random(7)
    worst = {}
    for kind, sub, path in (('l3', 'l3h', 's42l3bf'), ('arch', 'arch', 's42cbf')):
        spec = importlib.util.spec_from_file_location('geom_' + kind, G + '/' + path + '/geom.py')
        g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
        defn = DEFS[kind]
        names_g = [nm for nm, _ in g.row_names(sub)]
        vi_g = g.var_index(sub)
        for trial in range(20):
            if kind == 'l3':
                p = {'t': 10 + 70 * rng.random(), 'g': 10 + 70 * rng.random()}
            else:
                p = {'a': 10 + 70 * rng.random(), 'b': 10 + 70 * rng.random()}
            for nm in defn['params'][2:]:
                p[nm] = (2 * rng.random() - 1) * 0.1
            prad = {nm: v * math.pi / 180 for nm, v in p.items()}
            ang_g = g.angles_from_params(sub, prad)
            rows_g = g.build_rows(sub, {}, ang_g, math.cos, math.sin, 0.5, 1.0, float(g.KAPPA_BB), float(g.KAPPA_FF))
            mine, nv, iL = build_rows(defn, p, 'bis', num=float, cosf=math.cos, sinf=math.sin)
            dm = {nm: (co, rhs) for nm, co, rhs in mine}
            assert set(dm) == set(names_g) == set(nm for nm, _, _ in rows_g), (set(dm) ^ set(names_g))
            # map my variable indices to g4b's (both: position in squares list, L last) -- squares order identical by definition
            for nm, co, rhs in rows_g:
                mco, mrhs = dm[nm]
                dd = abs(rhs - mrhs)
                for j, v in co.items():
                    dd = max(dd, abs(v - mco.get(j, 0.0)))
                for j, v in mco.items():
                    dd = max(dd, abs(v - co.get(j, 0.0)))
                worst[kind] = max(worst.get(kind, 0.0), dd)
    print('compare_geom: max |row difference| (coef or rhs) over 20 random points:', worst)
    return worst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cert', nargs='?'); ap.add_argument('kind', nargs='?')
    ap.add_argument('--roots', default='tightest:3'); ap.add_argument('--samples', type=int, default=3)
    ap.add_argument('--no-branched', action='store_true'); ap.add_argument('--compare-geom', action='store_true')
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--debug', default=None, help='stderr of the C++ checker run with S42_DEBUG=1 on a single-root file (per-certificate g0/pen)')
    a = ap.parse_args()
    debug = None
    if a.debug:
        import re
        debug = []
        for l in open(a.debug):
            m = re.match(r'debug: g0=\[([-0-9.e]+),([-0-9.e]+)\] loss=([-0-9.e]+) pen=([-0-9.e]+) bound=', l)
            if m:
                debug.append((float(m.group(1)), float(m.group(4))))
        print('debug lines', len(debug))
    mp.mp.dps = 40
    if a.compare_geom:
        compare_geom(); return
    lines = [l for l in open(a.cert) if l.strip()]
    recs = [json.loads(l) for l in lines]
    def minb(d):
        return min(c[2] for e in d['tree'] for c in e[1])
    if a.roots.startswith('tightest:'):
        n = int(a.roots.split(':')[1])
        idx = sorted(range(len(recs)), key=lambda i: minb(recs[i]))[:n]
    elif a.roots.startswith('random:'):
        n = int(a.roots.split(':')[1]); rng0 = random.Random(a.seed)
        idx = rng0.sample(range(len(recs)), n)
    else:
        idx = [int(x) for x in a.roots.split(',')]
    rng = random.Random(a.seed)
    allok = True
    t0 = time.process_time()
    for i in idx:
        d = recs[i]
        key = {k: d[k] for k in ('t0', 'g0', 'orth', 'k', 'l', 'i', 'j', 'a0', 'b0') if k in d}
        res = check_root(a.kind, d, a.samples, rng, not a.no_branched, debug)
        ok = (res['point_bad'] == 0 and res['pending_bad'] == 0 and (res['min_lp_sample'] is None or res['min_lp_sample'] >= TARGET)
              and (res['min_G_minus_Gbf'] is None or res['min_G_minus_Gbf'] >= -1e-9))
        allok &= ok
        print('root', i, key, 'stored min bound %.12f' % minb(d), json.dumps({k: (('%.3e' % v) if isinstance(v, float) else v) for k, v in res.items()}),
              'OK' if ok else 'FAIL', flush=True)
    print('cpu %.1f s' % (time.process_time() - t0))
    print('SPOT-CHECK', 'PASS' if allok else 'FAIL')
    sys.exit(0 if allok else 1)


if __name__ == '__main__':
    main()
