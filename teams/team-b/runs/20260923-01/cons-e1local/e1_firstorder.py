"""Numerical first-order (KKT / Farkas) test of E1 as a local minimiser of L.

DISCOVERY / NUMERICAL ANALYSIS ONLY (float gradients from the 60-digit E1 data).

Replay:  python teams/team-b/runs/20260923-01/cons-e1local/e1_firstorder.py
Writes:  teams/team-b/runs/20260923-01/cons-e1local/analysis/e1_firstorder.json

Variables dz = (dx_i, dy_i, dth_i)_{i=0..16} and dL (index 51).
Active constraints g_k(z) >= 0 with g_k(E1) = 0 (from e1_contacts.py):
  * tight wall vertices (smooth, one row each);
  * tight pairs.  A pair's local feasible set is the UNION over its tight separating
    faces ('options'); an option is the conjunction of the rows 'face gap >= 0' of its
    tight vertices.  Face-face contacts give 2 options, corner-corner contacts 4.
    All other axes of a tight pair have strictly negative gap at E1, so locally
    only the listed options matter (separating-axis theorem, edge normals suffice).
First-order test: for a fixed choice of one option per disjunctive pair the
linearised feasible directions form a polyhedral cone C.  There is no direction
in C with dL < 0 iff e_L lies in cone(rows) (Farkas), tested by NNLS:
  min || G^T lam - e_L ||,  lam >= 0.
Residual ~ 0 => no first-order descent in C (lam is an equilibrium stress).
Residual > 0 => dz = -(e_L - G^T lam) is a first-order descent direction in C.
E1 has no first-order descent direction iff this holds for EVERY combination.

Rigidity: for a combination with stress lam, the critical cone is
  K = {dz : dL = 0, row_k.dz = 0 (lam_k > 0), row_k.dz >= 0 (other active k)}.
Coordinate c can increase in K iff -e_c is NOT in cone(ineq rows) + span(eq rows)
(Farkas), again tested by NNLS.  This is first-order information only.
"""
import itertools, json, math, os, sys, time
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from linalg import nnls  # noqa: E402
import e1_contacts  # noqa: E402

NV = 52
IL = 51


def perp(v):
    return (-v[1], v[0])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def build(L, sq):
    fsq = [tuple(float(t) for t in q) for q in sq]
    V = [[tuple(float(c) for c in w) for w in e1_contacts.verts(q)] for q in sq]
    walls, pairs, _, _ = e1_contacts.analyse(L, sq)

    def wall_row(w):
        i, k = w['square'], w['vertex']
        a = fsq[i][:2]
        p = (V[i][k][0] - a[0], V[i][k][1] - a[1])
        r = [0.0] * NV
        if w['wall'] == 'x>=0':
            r[3 * i] = 1.0; r[3 * i + 2] = -p[1]
        elif w['wall'] == 'y>=0':
            r[3 * i + 1] = 1.0; r[3 * i + 2] = p[0]
        elif w['wall'] == 'x<=L':
            r[IL] = 1.0; r[3 * i] = -1.0; r[3 * i + 2] = p[1]
        else:
            r[IL] = 1.0; r[3 * i + 1] = -1.0; r[3 * i + 2] = -p[0]
        return r

    def face_row(o, f, j, k):
        c, s = fsq[o][2], fsq[o][3]
        n = [(c, s), (-s, c), (-c, -s), (s, -c)][f]
        ao = fsq[o][:2]
        aj = fsq[j][:2]
        w = V[j][k]
        r = [0.0] * NV
        r[3 * o] = -n[0]; r[3 * o + 1] = -n[1]
        r[3 * o + 2] = dot(perp(n), (w[0] - ao[0], w[1] - ao[1]))
        r[3 * j] += n[0]; r[3 * j + 1] += n[1]
        r[3 * j + 2] += dot(n, perp((w[0] - aj[0], w[1] - aj[1])))
        return r

    fixed_rows, fixed_names = [], []
    for w in walls:
        fixed_rows.append(wall_row(w))
        fixed_names.append('wall %s sq%d v%d' % (w['wall'], w['square'], w['vertex']))
    disj = []  # list of (pair, [ (option_name, rows, names) ])
    for p in pairs:
        opts = []
        for tf in p['tight_faces']:
            rows = [face_row(tf['owner'], tf['face'], tf['other'], k) for k in tf['tight_vertices']]
            names = ['F%d(sq%d)<-sq%d v%d' % (tf['face'], tf['owner'], tf['other'], k) for k in tf['tight_vertices']]
            opts.append(('F%d(sq%d)' % (tf['face'], tf['owner']), rows, names))
        # merge numerically identical options (same row set up to 1e-12)
        merged = []
        for o in opts:
            dup = False
            for m in merged:
                if len(m[1]) == len(o[1]) and all(
                        min(max(abs(a - b) for a, b in zip(r1, r2)) for r2 in m[1]) < 1e-12 for r1 in o[1]):
                    m[3].append(o[0]); dup = True; break
            if not dup:
                merged.append([o[0], o[1], o[2], [o[0]]])
        if len(merged) == 1:
            fixed_rows += merged[0][1]
            fixed_names += merged[0][2]
        else:
            disj.append((p['pair'], merged, [len(opts)]))
    return fixed_rows, fixed_names, disj, pairs, walls


def farkas(rows, target):
    """Is target in cone(rows)?  Returns (residual, lam, r)."""
    A = [[rows[k][i] for k in range(len(rows))] for i in range(NV)]
    lam, res, r = nnls(A, target)
    return res, lam, r


def main():
    t0 = time.time()
    L, sq = e1_contacts.load_e1()
    fixed_rows, fixed_names, disj, pairs, walls = build(L, sq)
    eL = [0.0] * NV
    eL[IL] = 1.0
    print('fixed rows:', len(fixed_rows), ' disjunctive pairs:', len(disj))
    for p, merged, n in disj:
        print('  pair', p, 'raw options', n[0], '-> distinct first-order options', len(merged),
              [m[3] for m in merged])
    # relaxation: drop all disjunctive pairs
    res0, _, _ = farkas(fixed_rows, eL)
    print('relaxation (disjunctive pairs dropped): Farkas residual %.3e' % res0)
    combos = list(itertools.product(*[range(len(m)) for _, m, _ in disj]))
    results = []
    worst = None
    for combo in combos:
        rows = fixed_rows[:]
        names = fixed_names[:]
        for (p, merged, _), ci in zip(disj, combo):
            rows += merged[ci][1]
            names += merged[ci][2]
        res, lam, r = farkas(rows, eL)
        results.append((res, combo))
        if worst is None or res > worst[0]:
            worst = (res, combo, lam, names, r)
    print('combinations tested:', len(combos), ' max Farkas residual %.3e' % max(r for r, _ in results),
          ' min %.3e' % min(r for r, _ in results))
    # stress of the first combination (all first options) and rigidity analysis
    combo = combos[0]
    rows = fixed_rows[:]
    names = fixed_names[:]
    for (p, merged, _), ci in zip(disj, combo):
        rows += merged[ci][1]
        names += merged[ci][2]
    res, lam, _ = farkas(rows, eL)
    stressed = [k for k in range(len(rows)) if lam[k] > 1e-10]
    stress = [{'constraint': names[k], 'lambda': lam[k]} for k in stressed]
    print('combination 0 residual %.3e; stressed constraints %d' % (res, len(stressed)))
    eq = [rows[k] for k in stressed]
    ineq = [rows[k] for k in range(len(rows)) if k not in stressed]
    eLrow = eL[:]
    cone_rows = ineq + eq + [[-t for t in r] for r in eq] + [eLrow, [-t for t in eLrow]]
    free = {}
    for c in range(51):
        for sgn in (1, -1):
            tgt = [0.0] * NV
            tgt[c] = -sgn
            rr, _, _ = farkas(cone_rows, tgt)
            if rr > 1e-9:
                free.setdefault(c // 3, []).append(('dx', 'dy', 'dth')[c % 3] + ('+' if sgn > 0 else '-'))
    print('first-order free coordinates in the critical cone (combination 0):')
    for i in sorted(free):
        print('  sq%d: %s' % (i, free[i]))
    stressed_squares = sorted({int(s) for k in stressed for s in
                               [t[2:] for t in names[k].replace('(', ' ').replace(')', ' ').replace('<-', ' ').split() if t.startswith('sq')]})
    print('squares appearing in stressed constraints:', stressed_squares)
    out = {
        'scope': 'numerical first-order analysis of the 60-digit E1 data; not a certificate; local only',
        'fixed_rows': len(fixed_rows),
        'disjunctive_pairs': [{'pair': p, 'raw_options': n[0], 'distinct_first_order_options': [m[3] for m in merged]}
                              for p, merged, n in disj],
        'relaxation_dropping_disjunctive_pairs_residual': res0,
        'combinations_tested': len(combos),
        'max_farkas_residual_over_combinations': max(r for r, _ in results),
        'worst_combination': list(worst[1]),
        'combination0_stress': stress,
        'combination0_free_coordinates': free,
        'squares_in_combination0_stress': stressed_squares,
        'runtime_s': time.time() - t0,
    }
    os.makedirs(os.path.join(HERE, 'analysis'), exist_ok=True)
    with open(os.path.join(HERE, 'analysis', 'e1_firstorder.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(out, fh, indent=1)
    print('runtime %.1fs' % (time.time() - t0))


if __name__ == '__main__':
    main()
