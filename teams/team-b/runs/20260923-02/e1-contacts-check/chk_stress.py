"""chk_stress.py -- independent verification of the C5 stress statements (worker e1-contacts-check).

Replay (repository root, Python 3.12 stdlib, never -O):
    python teams/team-b/runs/20260923-02/e1-contacts-check/chk_stress.py
Last line on success: STRESS CHECK: PASS (512 selections)
Writes stress_check.json in this directory.

What is proved for EACH of the 512 first-order-distinct selections (one merged first-order option
per contact pair; rows and gradients built here, own derivation in chk_geom.py, exact in K):

 (Z) zero rows: the producer's motion d (read from stress_all.jsonl as DATA) is checked EXACTLY
     in K: d_L = 0, grad g_k . d >= 0 for every row of the selection and > 0 exactly on the claimed
     Z rows.  Hence lambda_k (grad g_k . d) = 0 for every stress, i.e. lambda_Z = 0.
 (N) null motions: own exact vectors (x2; u-translation of 4 and of 13; and depending on the
     (6,9) option: x9, y9, th9 | x9 | x9, pivot (y9, th9) = (1/2, 1)) with G_P d = 0 exactly and
     d_L = 0; their restriction to the dropped columns is diagonal with nonzero entries.
 (P) positive stress: nonbasic multipliers = the producer's rationals (DATA); the basic ones are
     the unique solution of the kept equations (all columns except the dropped ones), enclosed by
     own interval Gaussian elimination (fixed point 2^-256, outward rounding, every pivot interval
     excludes 0 => the kept square system is nonsingular for every matrix in the enclosure,
     so rank G_P >= #kept).  The residual of the dropped equations is then 0 because it is
     orthogonal to the exact null motions (N).  All multipliers are certified > 0 on P.
 (R) rank G_P = #kept (by (P) and (N)), and dim{stresses} = |P| - rank G_P.
 P and Z partition the rows of the selection.  This is the Goldman-Tucker partition.

Nothing of the producer's code is imported; stress_all.jsonl is read only as untrusted hints.
"""
import json
import os
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import chk_kfield as KF  # noqa: E402
import chk_geom as G  # noqa: E402
from chk_inventory import inventory, row_key  # noqa: E402
from chk_kfield import Kel  # noqa: E402

PROD = os.path.join(KF.ROOT, 'teams', 'team-b', 'runs', '20260923-02', 'e1-contacts')
S2 = 256
FAILS = []


def check(cond, msg):
    if not cond:
        FAILS.append(msg)
        if len(FAILS) < 30:
            print('FAIL:', msg)


# ---------------------------------------------------------------- coarse intervals (lo, hi) * 2^-S2
def coarse(v):
    if isinstance(v, Fr):
        return (v.numerator << S2) // v.denominator, -((-(v.numerator << S2)) // v.denominator)
    if v.is_zero():
        return (0, 0)
    e = v.enc()
    sh = KF.S - S2
    return e.lo >> sh, -((-e.hi) >> sh)


def imul(a, b):
    p = (a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1])
    return (min(p) >> S2, -((-max(p)) >> S2))


def isub(a, b):
    return (a[0] - b[1], a[1] - b[0])


def idiv(a, b):
    assert b[0] > 0 or b[1] < 0
    qs = []
    for x in a:
        for y in b:
            qs.append((x << S2, y))
    lo = min((n // d) for n, d in qs)
    hi = max(-((-n) // d) for n, d in qs)
    return (lo, hi)


def interval_solve(M, r):
    """interval Gaussian elimination with partial pivoting on midpoints; returns enclosure list or None."""
    n = len(M)
    A = [row[:] + [r[i]] for i, row in enumerate(M)]
    for col in range(n):
        piv = max(range(col, n), key=lambda i: abs(A[i][col][0] + A[i][col][1]))
        p = A[piv][col]
        if not (p[0] > 0 or p[1] < 0):
            return None
        A[col], A[piv] = A[piv], A[col]
        for i in range(col + 1, n):
            a = A[i][col]
            if a == (0, 0):
                continue
            f = idiv(a, A[col][col])
            Ai, Ac = A[i], A[col]
            for j in range(col + 1, n + 1):
                if Ac[j] != (0, 0):
                    Ai[j] = isub(Ai[j], imul(f, Ac[j]))
            Ai[col] = (0, 0)
    x = [None] * n
    for i in range(n - 1, -1, -1):
        acc = A[i][n]
        for j in range(i + 1, n):
            if A[i][j] != (0, 0):
                acc = isub(acc, imul(A[i][j], x[j]))
        x[i] = idiv(acc, A[i][i])
    return x


def dot_exact(g, d):
    acc = Kel.const(0)
    for c, v in d.items():
        if c in g:
            acc = acc + g[c] * v
    return acc


def main():
    t_start = time.time()
    E = KF.e1_exact()
    L, sq = E['L'], E['sq']
    V = [G.verts(q) for q in sq]
    inv = inventory(L, sq)
    contacts = sorted(p for p, r in inv['pairs'].items() if r['contact'])
    walls = sorted(inv['walls'])
    # wall rows
    wall_rows = {}
    for (q, k, w) in walls:
        wall_rows[G.row_name_wall(q, k, w)] = G.wall_row(sq, V, q, k, w)
    # options per pair (merged when the row sets are exactly equal); representative = first face
    options = {}
    for p in contacts:
        act = inv['pairs'][p]['active']
        opts = []
        for f in act:
            o, F, q, ks = f
            rows = {G.row_name_pair(o, F, q, k): G.pair_row(sq, V, o, F, q, k) for k in ks}
            key = frozenset(row_key(r) for r in rows.values())
            for op in opts:
                if op['key'] == key:
                    op['names'].append('F%d(sq%d)' % (F, o))
                    break
            else:
                opts.append({'key': key, 'names': ['F%d(sq%d)' % (F, o)], 'rows': rows})
        options[p] = opts
    multi = [p for p in contacts if len(options[p]) > 1]
    print('[rows] %d wall rows; %d contact pairs; multi-option pairs %s' % (len(wall_rows), len(contacts), multi))
    # enclosures of all gradient entries (coarse)
    genc = {}

    def grad_enc(name, g):
        if name not in genc:
            genc[name] = {c: coarse(v) for c, v in g.items() if not G.is_zero(v)}
        return genc[name]

    c4, s4 = sq[4][2], sq[4][3]
    c13, s13 = sq[13][2], sq[13][3]
    check(c4.sign() != 0 and c13.sign() != 0, 'cos of squares 4, 13 nonzero')
    base_null = [{6: Fr(1)}, {12: c4, 13: s4}, {39: c13, 40: s13}]
    extra_null = {'F0(sq6)': ([{27: Fr(1)}, {28: Fr(1)}, {29: Fr(1)}], [27, 28, 29]),
                  'F2(sq9)': ([{27: Fr(1)}, {28: Fr(1)}, {29: Fr(1)}], [27, 28, 29]),
                  'F3(sq6)': ([{27: Fr(1)}], [27]),
                  'F1(sq9)': ([{27: Fr(1)}, {28: Fr(1, 2), 29: Fr(1)}], [27, 29])}
    recs = [json.loads(ln) for ln in open(os.path.join(PROD, 'stress_all.jsonl'), encoding='utf-8')]
    check(len(recs) == 512, '512 records')
    seen = set()
    per_opt = {}
    minlb = None
    zero_everywhere = None

    def verify(rec, extra_override=None, dropped_override=None, lam_scale=None, d_override=None, kept_swap=None):
        """returns (ok_partition, ok_Z, ok_null, ok_P, x, P, Z, kept, choice)."""
        sel = rec['selection']
        rows = dict(wall_rows)
        choice = []
        for p in contacts:
            opts = options[p]
            if len(opts) == 1:
                op = opts[0]
            else:
                want = sel['%d-%d' % p]
                cand = [op for op in opts if op['names'] == want]
                if len(cand) != 1:
                    return (False, False, False, False, None, None, None, None, None)
                op = cand[0]
            choice.append(op['names'][0])
            rows.update(op['rows'])
        opt69 = sel['6-9'][0]
        Z = set(rec['Z_rows'])
        B = list(rec['basis_rows'])
        Nb = {k: Fr(v) for k, v in rec['lambda_fixed_nonbasic'].items()}
        if lam_scale is not None:
            k0 = sorted(Nb)[0]
            Nb[k0] = Nb[k0] * lam_scale
        P = set(B) | set(Nb)
        okpart = (not (Z & P) and (Z | P) == set(rows) and len(rows) == rec['n_rows'] and len(P) == rec['n_P'])
        # (Z) exact motion
        d = {int(c): Fr(v) for c, v in rec['motion_d'].items() if Fr(v) != 0}
        if d_override is not None:
            d = d_override
        okz = G.LCOL not in d
        for nm, g in rows.items():
            sgv = dot_exact(g, d).sign()
            if sgv < 0 or (nm in Z and sgv <= 0) or (nm in P and sgv != 0):
                okz = False
        # (N) exact null motions of G_P
        extra, dropx = extra_null[opt69]
        if extra_override is not None:
            extra = extra_override
        nulls = base_null + extra
        dropped = [6, 12, 39] + (dropx if dropped_override is None else dropped_override)
        okn = all(dot_exact(rows[nm], nv).is_zero() for nm in P for nv in nulls)
        kept = [c for c in range(G.NV) if c not in dropped]
        if kept_swap is not None:
            kept = [kept_swap[1] if c == kept_swap[0] else c for c in kept]
        okn = okn and len(kept) == len(B) == rec['rank_G_P']
        # (P) interval solve of the kept equations
        M, rhs = [], []
        for c in kept:
            M.append([grad_enc(b, rows[b]).get(c, (0, 0)) for b in B])
            acc = (1 << S2, 1 << S2) if c == G.LCOL else (0, 0)
            for nm, lam in Nb.items():
                ge = grad_enc(nm, rows[nm])
                if c in ge:
                    acc = isub(acc, imul(ge[c], coarse(lam)))
            rhs.append(acc)
        x = interval_solve(M, rhs)
        okp = x is not None and all(v[0] > 0 for v in x) and all(v > 0 for v in Nb.values())
        return (okpart, okz, okn, okp, x, P, Z, kept, tuple(choice))

    for rec in recs:
        okpart, okz, okn, okp, x, P, Z, kept, choice = verify(rec)
        idx = rec['index']
        check(okpart, 'rec %d: P, Z partition the rows (counts as recorded)' % idx)
        check(okz, 'rec %d: exact Z motion' % idx)
        check(okn, 'rec %d: exact null motions of G_P, #kept = #basis = rank' % idx)
        check(okp, 'rec %d: positive stress certified' % idx)
        seen.add(choice)
        opt69 = rec['selection']['6-9'][0]
        if x is not None:
            lb = min(Fr(v[0], 1 << S2) for v in x)
            minlb = lb if minlb is None else min(minlb, lb)
        st = per_opt.setdefault(opt69, {'count': 0, 'nP': set(), 'rank': set(), 'dim': set(), 'Z': set()})
        st['count'] += 1
        st['nP'].add(len(P))
        st['rank'].add(len(kept))
        st['dim'].add(len(P) - len(kept))
        st['Z'].add(tuple(sorted(Z)))
        zero_everywhere = Z if zero_everywhere is None else (zero_everywhere & Z)
    # ---------------------------------------------------------------- negative controls (must FAIL)
    r0 = recs[0]
    ctrl = {
        'wrong null vector (x4 alone)': verify(r0, extra_override=[{12: Fr(1)}, {28: Fr(1)}, {29: Fr(1)}])[2],
        'wrong Z motion (d = y2)': verify(r0, d_override={7: Fr(1)})[1],
        'singular kept set (keep x9 column instead of y0)': verify(r0, kept_swap=(1, 27))[3],
        'nonbasic multiplier x 1000': verify(r0, lam_scale=Fr(1000))[3],
        'nonbasic multiplier x (-1)': verify(r0, lam_scale=Fr(-1))[3],
    }
    for k, v in ctrl.items():
        check(v is False, 'negative control accepted: %s' % k)
    print('[controls] every mutated certificate rejected: %s' % all(v is False for v in ctrl.values()))
    check(len(seen) == 512, '512 distinct selections covered')
    print('[selections] %d distinct selections verified; %d failures' % (len(seen), len(FAILS)))
    for o, st in sorted(per_opt.items()):
        print('  (6,9) option %s: %d selections; |P| %s; rank G_P %s; dim %s; distinct Z sets %d: %s'
              % (o, st['count'], sorted(st['nP']), sorted(st['rank']), sorted(st['dim']), len(st['Z']),
                 list(st['Z'])[0] if len(st['Z']) == 1 else '...'))
    print('  rows zero in every stress of every selection: %s' % sorted(zero_everywhere))
    print('  min certified lower bound over all basic multipliers: %.4e' % float(minlb))
    # full-G rank for sigma0 (SOLUTION.tex: |S| = 62, rank 50)
    rec0 = recs[0]
    rows0 = dict(wall_rows)
    for p in contacts:
        opts = options[p]
        op = opts[0] if len(opts) == 1 else [op for op in opts if op['names'] == rec0['selection']['%d-%d' % p]][0]
        rows0.update(op['rows'])
    names0 = sorted(rows0)
    okfull = all(dot_exact(rows0[nm], nv).is_zero() for nm in names0 for nv in base_null[1:])
    # rank >= 50: interval elimination on a 50 x 50 submatrix, columns = all except 12, 39 (u4, u13 dropped)
    cols = [c for c in range(G.NV) if c not in (12, 39)]
    # choose 50 rows greedily by elimination on midpoints (float discovery), then certify by interval solve
    Mf = [[(genc_get(rows0[nm], c)) for c in cols] for nm in names0]
    chosen = greedy_rows(Mf)
    Msub = [[coarse(rows0[names0[r]][c]) if c in rows0[names0[r]] and not G.is_zero(rows0[names0[r]][c]) else (0, 0)
             for r in chosen] for c in cols]
    rhs = [(0, 0)] * len(cols)
    rhs[0] = (1 << S2, 1 << S2)
    xs = interval_solve(Msub, rhs)
    okr = okfull and xs is not None and len(chosen) == 50
    check(okr, 'sigma0 full G: rank = 50')
    print('[sigma0 full G] 62 rows; u4, u13 exact null motions: %s; 50 x 50 interval-nonsingular minor: %s '
          '=> rank 50, affine solution set of the equations has dimension 12; stress polytope dimension %s'
          % (okfull, xs is not None and len(chosen) == 50, sorted(per_opt['F0(sq6)']['dim'])))
    out = {'selections_verified': len(seen), 'failures': FAILS,
           'per_option': {o: {'count': st['count'], 'n_P': sorted(st['nP']), 'rank_G_P': sorted(st['rank']),
                              'dim': sorted(st['dim']), 'Z': [list(z) for z in st['Z']]} for o, st in per_opt.items()},
           'zero_in_every_stress_of_every_selection': sorted(zero_everywhere),
           'min_certified_lower_bound': '%.6e' % float(minlb), 'sigma0_full_rank': 50 if okr else None}
    with open(os.path.join(HERE, 'stress_check.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
    print('time %.1f s' % (time.time() - t_start))
    print('STRESS CHECK: %s' % ('PASS (%d selections)' % len(seen) if not FAILS else 'FAIL (%d)' % len(FAILS)))


def genc_get(g, c):
    v = g.get(c)
    if v is None or G.is_zero(v):
        return 0.0
    return float(v.approx()) if isinstance(v, Kel) else float(v)


def greedy_rows(Mf):
    """float discovery: rows giving a maximal independent set (Gaussian elimination on a copy)."""
    A = [r[:] for r in Mf]
    chosen = []
    ncol = len(A[0])
    basis = []    # reduced rows with pivot columns
    for i, r in enumerate(A):
        v = r[:]
        for (pc, br) in basis:
            if v[pc] != 0.0:
                f = v[pc] / br[pc]
                v = [a - f * b for a, b in zip(v, br)]
        pc = max(range(ncol), key=lambda j: abs(v[j]))
        if abs(v[pc]) > 1e-9:
            basis.append((pc, v))
            chosen.append(i)
    return chosen


if __name__ == '__main__':
    main()
