"""xc_postest.py -- whole-node soundness test of the auditor's certifier (xc_cert.py) against brute force.

For random exact PINNED configurations (four squares: corner bijection slot j -> corner j, tilt t_j with
rational tau, sign, offset e_j in F_{t_j} (FREE), site (i_j, l_j) satisfying the container), a tiny node
containing the configuration is built and the certifier's refutations are compared with the TRUE
grid-level violations computed by brute force from the actual squares (exact Fractions):
  P3_true      : some grid phase has >= 4 lattice points in the union of the open squares;
  FOLDX_true   : some grid a has sum_k need_k >= 4, need_k = max(max_b #points in column k at (a,b),
                 2 if one square has a point in row l+1 at b1 and in row l at b2 > b1, same column k);
  FOLDY_true   : transposed;  SITES_true: the four sites are not pairwise distinct.
Required implications (soundness of each refutation for every configuration of the node):
  p3_refutes(node)                       => P3_true
  fold_tuple_refuted(node, x*, 0)        => FOLDX_true   (x* = the actual x-site tuple)
  fold_tuple_refuted(node, y*, 1)        => FOLDY_true
  Search.refute(node, all tuples)        => P3_true or FOLDX_true or FOLDY_true or SITES_true
The test also reports how often each true violation occurs, so that the implications are exercised in
both directions (cases with FOLD_true false must not be refuted by FOLD).
Expected output ends with XC_POSTEST PASS."""
from fractions import Fraction as Fr
import random, sys, itertools
import xc_cert as X
from xc_trig import V, s, d, h, rot

random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 11)
ntrial = int(sys.argv[2]) if len(sys.argv) > 2 else 40
X.set_grid(sys.argv[3] if len(sys.argv) > 3 else 'A')
taumax = Fr(sys.argv[4]) if len(sys.argv) > 4 else Fr(1051, 10000)
HALF = Fr(1, 2)

def make_square(j):
    while True:
        tau = Fr(random.randint(300, int(taumax * 10000)), 10000)
        c, sn = rot(tau); w = c + sn; r = (s * w - 1) / 2
        if r >= 0:
            break
    sg = random.choice((1, -1))
    n1 = (c, sg * sn); n2 = (-sg * sn, c)
    u = r * Fr(random.randint(-1000, 1000), 1000); v = r * Fr(random.randint(-1000, 1000), 1000)
    e = (u * n1[0] + v * n2[0], u * n1[1] + v * n2[1])
    return dict(tau=tau, sg=sg, n1=n1, n2=n2, e=e, w=w)

def container_sites(kap, e, w):
    return [i for i in range(-3, 6) if w / 2 <= kap + s / 2 + e + i * s <= V - w / 2]

def pts_of(sq, a, b):
    cx, cy = sq['c']; n1, n2 = sq['n1'], sq['n2']; out = []
    for k in range(-1, 5):
        for l in range(-1, 5):
            px = a + k * s - cx; py = b + l * s - cy
            if abs(px * n1[0] + py * n1[1]) < HALF and abs(px * n2[0] + py * n2[1]) < HALF:
                out.append((k, l))
    return out

def truth(sqs):
    NQ = X.NQ; PH = X.PH
    P = [[[pts_of(q, PH[ia], PH[ib]) for q in sqs] for ib in range(NQ)] for ia in range(NQ)]
    p3 = any(sum(len(x) for x in P[ia][ib]) >= 4 for ia in range(NQ) for ib in range(NQ))
    def fold(axis):
        for u in range(NQ):
            tot = 0
            for k in range(4):
                best = 0; hm = False
                for v in range(NQ):
                    ia, ib = (u, v) if axis == 0 else (v, u)
                    c = sum(1 for x in P[ia][ib] for p in x if p[axis] == k)
                    best = max(best, c)
                for j in range(4):
                    for v1 in range(NQ):
                        for v2 in range(v1 + 1, NQ):
                            ia1, ib1 = (u, v1) if axis == 0 else (v1, u)
                            ia2, ib2 = (u, v2) if axis == 0 else (v2, u)
                            L1 = {p[1 - axis] for p in P[ia1][ib1][j] if p[axis] == k}
                            L2 = {p[1 - axis] for p in P[ia2][ib2][j] if p[axis] == k}
                            if any((l + 1) in L1 for l in L2):
                                hm = True; break
                        if hm:
                            break
                    if hm:
                        break
                tot += max(best, 2 if hm else 0)
            if tot >= 4:
                return True
        return False
    return p3, fold(0), fold(1)

percount = [0]; hmcount = [0]
bad = 0; cnt = {'p3': 0, 'fx': 0, 'fy': 0, 'sites': 0, 'ref': 0, 'foldref_x': 0, 'foldref_y': 0, 'p3ref': 0, 'none': 0}
for trial in range(ntrial):
    sqs = [make_square(j) for j in range(4)]
    ok = True
    for j, q in enumerate(sqs):
        kx, ky = X.CORNERS[j]
        xs = container_sites(kx, q['e'][0], q['w']); ys = container_sites(ky, q['e'][1], q['w'])
        if not xs or not ys:
            ok = False; break
        q['i'] = random.choice(xs); q['l'] = random.choice(ys)
        q['c'] = (kx + s / 2 + q['e'][0] + q['i'] * s, ky + s / 2 + q['e'][1] + q['l'] * s)
    if not ok:
        continue
    if sqs[0]['sg'] != 1:
        for q in sqs:
            pass
    sites_bad = len({(q['i'], q['l']) for q in sqs}) < 4
    node = []
    for j, q in enumerate(sqs):
        dt = Fr(random.randint(1, 30), 1000000); de = Fr(random.randint(1, 100), 1000000)
        T = X.TiltD(max(Fr(0), q['tau'] - dt), q['tau'] + dt)
        ex, ey = q['e']
        o = X.Opt(T, q['sg'], j, (ex - de, ex + de, ey - de, ey + de))
        if not o.valid or q['i'] not in o.xs or q['l'] not in o.ys:
            bad += 1; print('VALIDITY/SITE violation', trial, j)
        o.build(); node.append(o)
    p3t, fxt, fyt = truth(sqs)
    # per-line count soundness: the certifier's exact per-column (per-row) lower bounds and HM witnesses
    # never exceed the true values, at every grid line and every column/row (all tuples' logic reduces
    # to these quantities with the actual sites)
    NQ = X.NQ; PH = X.PH
    for axis in (0, 1):
        tt = [q['i'] for q in sqs] if axis == 0 else [q['l'] for q in sqs]
        for u in range(NQ):
            for k in range(4):
                mine = 0; true_best = 0
                for v in range(NQ):
                    ia, ib = (u, v) if axis == 0 else (v, u)
                    c = 0
                    for j, o in enumerate(node):
                        m = k - tt[j]
                        if m in (0, 1):
                            c += o.ex_col(ia, ib, m) if axis == 0 else o.ex_row(ia, ib, m)
                    mine = max(mine, c)
                    tc = sum(1 for q in sqs for p in pts_of(q, PH[ia], PH[ib]) if p[axis] == k)
                    true_best = max(true_best, tc)
                    percount[0] += 1
                    if c > tc:
                        bad += 1; print('per-phase column/row count violation', trial, axis, u, v, k, c, tc)
                # HM witnesses (certifier's exact form) must be true HM configurations
                for j, o in enumerate(node):
                    m = k - tt[j]
                    if m not in (0, 1):
                        continue
                    for v1 in range(NQ):
                        for v2 in range(v1 + 1, NQ):
                            if axis == 0:
                                okc = o.ex_in(u, v1, m, 1) and o.ex_in(u, v2, m, 0)
                            else:
                                okc = o.ex_in(v1, u, 1, m) and o.ex_in(v2, u, 0, m)
                            if okc:
                                hmcount[0] += 1
                                q = sqs[j]
                                ia1, ib1 = (u, v1) if axis == 0 else (v1, u)
                                ia2, ib2 = (u, v2) if axis == 0 else (v2, u)
                                L1 = {p[1 - axis] for p in pts_of(q, PH[ia1], PH[ib1]) if p[axis] == k}
                                L2 = {p[1 - axis] for p in pts_of(q, PH[ia2], PH[ib2]) if p[axis] == k}
                                if not any((l + 1) in L1 for l in L2):
                                    bad += 1; print('HM witness violation', trial, axis, u, k, j)
    xt = tuple(q['i'] for q in sqs); yt = tuple(q['l'] for q in sqs)
    r_p3 = X.p3_refutes(node)
    r_fx = X.fold_tuple_refuted(node, xt, 0); r_fy = X.fold_tuple_refuted(node, yt, 1)
    S = X.Search('fold', False, Fr(1, 128), Fr(1, 4000))
    r_all, _, _ = S.refute(node, X.all_sites(node, 0), X.all_sites(node, 1))
    cnt['p3'] += p3t; cnt['fx'] += fxt; cnt['fy'] += fyt; cnt['sites'] += sites_bad
    cnt['p3ref'] += r_p3; cnt['foldref_x'] += r_fx; cnt['foldref_y'] += r_fy; cnt['ref'] += r_all
    cnt['none'] += not (p3t or fxt or fyt or sites_bad)
    if r_p3 and not p3t:
        bad += 1; print('P3 refutation without true violation', trial)
    if r_fx and not fxt:
        bad += 1; print('FOLD-x refutation without true violation', trial)
    if r_fy and not fyt:
        bad += 1; print('FOLD-y refutation without true violation', trial)
    if r_all and not (p3t or fxt or fyt or sites_bad):
        bad += 1; print('node refutation without true violation', trial)
    print('trial', trial, 'true(p3,fx,fy,sites)', (p3t, fxt, fyt, sites_bad), 'cert(p3,fx,fy,all)', (r_p3, r_fx, r_fy, r_all),
          'tilts~', [round(2 * 57.29578 * float(q['tau']), 2) for q in sqs], flush=True)
print(cnt, 'per-phase count checks', percount[0], 'HM witnesses checked', hmcount[0])
assert bad == 0, bad
print('XC_POSTEST PASS')
