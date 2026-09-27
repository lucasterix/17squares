"""FAST second checker (python-flint arb arithmetic, own rows/tree walk/verification formulas; linear solves: float preconditioner C=inv(mid A), then arb_mat.solve of (C A) x = C b) for runs/wordcert/wc2_*.json and wcC_*.json.
Same logic as wordcertC_check.py (mpmath.iv), different arithmetic library; used where the mpmath checker is too slow.
Original description follows:
 (cell rows: s*u(theta_q+i pi/2).(z_B-z_A) >= -(1+om(theta_A-theta_B))/2, appended after the links) (path 2: mpmath.iv, own row construction, own tree walk).

Certificate format: spec (squares q with k_q, group g_q; links (b, a, j)), box [lo, hi] (rationals, degrees), target T,
tree in pre-order: {"s": d} split at the exact midpoint of dimension d, {"m": "mv", "B": rows} or {"m": "nv", "y": [...]}.
Row order (fixed by the format): for q in spec.sq: for c in (x, y): [z_qc >= w_q], [L - z_qc >= w_q]; then the links.
Row facts used: w_q = om(theta_q)/2, om = |cos| + |sin|; link (b, a, j): n.(z_a - z_b) >= (1 + om(theta_a - psi))/2,
psi = theta_b + j pi/2, n = u(psi).  theta_q = k_q pi/2 + p_{g_q} pi/180 (group tilt p in degrees; axis squares g = -1).
mv leaf: B square (nv rows) regular on the box (preconditioned interval LU), lambda0 = B(t0)^{-T} e_L, g0 = e_L.B(t0)^{-1}h(t0);
  lam(Box) enclosure lamB, x(Box) enclosure xB; g in g0 + sum_k lamB.(dh_k - dB_k xB) [-r_k, r_k];
  lam in lam0 + sum_k (B^{-T}(-dB_k^T lamB)) [-r_k, r_k];  LB = g + sum_i min(0, lower lam_i) * smax_i;  need LB >= T.
nv leaf: LB = sum_r y_r h_r(Box) + sum_j min(0, lower res_j) * T, res = e_L - G(Box)^T y.
Exit 0 iff every leaf verifies and the tree covers the box exactly (walk ends exactly at the end of the list).
Usage: wordcert_check.py <cert.json> [--target T] [--tamper k]
"""
import sys, json, math
from fractions import Fraction as Fr
import numpy as np
from flint import arb, arb_mat, fmpq, ctx
ctx.prec = 100


class _IV:
    """minimal interval layer on arb with the mpmath.iv names used below"""
    pi = arb.pi()

    @staticmethod
    def mpf(x):
        if isinstance(x, list):
            return arb.union(_IV.mpf(x[0]), _IV.mpf(x[1]))
        if isinstance(x, arb):
            return x
        if isinstance(x, float):
            f = Fr(x)
            return arb(fmpq(f.numerator, f.denominator))
        return arb(x)

    @staticmethod
    def cos(x):
        return x.cos()

    @staticmethod
    def sin(x):
        return x.sin()

    @staticmethod
    def sqrt(x):
        return arb(x).sqrt()


iv = _IV()
ONE = arb(1)


def fr(x):
    x = Fr(x)
    return arb(fmpq(x.numerator, x.denominator))


def hull(a, b):
    return arb.union(a, b)


def omega(t):
    return abs(iv.cos(t)) + abs(iv.sin(t))


def sgn(t):
    if t > 0:
        return ONE
    if t < 0:
        return -ONE
    return arb(0, 1)


def domega(t):
    return -sgn(iv.cos(t)) * iv.sin(t) + sgn(iv.sin(t)) * iv.cos(t)


class Chk:
    def __init__(self, cert):
        sp = cert['spec']
        self.sqs = [s['q'] for s in sp['sq']]
        self.k = {s['q']: s['k'] for s in sp['sq']}
        self.g = {s['q']: s['g'] for s in sp['sq']}
        self.links = [(l['b'], l['a'], l['j']) for l in sp['links']]
        self.ix = {q: i for i, q in enumerate(self.sqs)}
        self.N = 2 * len(self.sqs) + 1; self.IL = self.N - 1
        self.ng = len(sp['p0'])
        self.rows = []
        for q in self.sqs:
            for c in (0, 1):
                self.rows.append(('lo', q, c)); self.rows.append(('hi', q, c))
        for (b, a, j) in self.links:
            self.rows.append(('ln', b, a, j))
        for c in sp.get('cells', []):
            self.rows.append(('cell', c['A'], c['B'], c['q'], c['i'], c['s']))

    def th(self, par):
        return {q: self.k[q] * iv.pi / 2 + (par[self.g[q]] if self.g[q] >= 0 else 0) for q in self.sqs}

    def row(self, r, T, par):
        """dense coefficient row (list of intervals), rhs, d-rows, d-rhs"""
        N, IL, ng = self.N, self.IL, self.ng
        co = [iv.mpf(0)] * N; dco = [[iv.mpf(0)] * N for _ in range(ng)]; drh = [iv.mpf(0)] * ng
        t = self.rows[r]
        if t[0] in ('lo', 'hi'):
            q, c = t[1], t[2]; j = 2 * self.ix[q] + c
            rh = omega(T[q]) / 2
            if self.g[q] >= 0:
                drh[self.g[q]] = domega(T[q]) / 2
            if t[0] == 'lo':
                co[j] = ONE
            else:
                co[j] = -ONE; co[IL] = ONE
            return co, rh, dco, drh
        if t[0] == 'cell':
            _, A_, B_, q_, i_, s_ = t
            m = T[q_] + i_ * iv.pi / 2
            cs, sn = iv.cos(m) * s_, iv.sin(m) * s_
            ja, jb = 2 * self.ix[A_], 2 * self.ix[B_]
            co[jb] += cs; co[jb + 1] += sn; co[ja] -= cs; co[ja + 1] -= sn
            dd = T[A_] - T[B_]
            rh = -(1 + omega(dd)) / 2
            for kk in range(ng):
                if self.g[q_] == kk:
                    dco[kk][jb] += -sn; dco[kk][jb + 1] += cs; dco[kk][ja] -= -sn; dco[kk][ja + 1] -= cs
                da = 1 if self.g[A_] == kk else 0; db = 1 if self.g[B_] == kk else 0
                if da - db:
                    drh[kk] = -domega(dd) * (da - db) / 2
            return co, rh, dco, drh
        _, b, a, jj = t
        psi = T[b] + jj * iv.pi / 2
        cs, sn = iv.cos(psi), iv.sin(psi)
        ia, ib = 2 * self.ix[a], 2 * self.ix[b]
        co[ia] += cs; co[ia + 1] += sn; co[ib] -= cs; co[ib + 1] -= sn
        tt = T[a] - psi
        rh = (1 + omega(tt)) / 2
        for kk in range(ng):
            db = 1 if self.g[b] == kk else 0; da = 1 if self.g[a] == kk else 0
            if db:
                dco[kk][ia] += -sn; dco[kk][ia + 1] += cs; dco[kk][ib] -= -sn; dco[kk][ib + 1] -= cs
            if da - db:
                drh[kk] = domega(tt) * (da - db) / 2
        return co, rh, dco, drh


class Pre:
    """float preconditioner C = inv(mid A) (exact doubles as arb), then arb_mat.solve on (C A) x = C b"""
    def __init__(self, A):
        n = len(A); self.n = n; self.ok = False
        mid = np.array([[float(A[i][j].mid()) for j in range(n)] for i in range(n)])
        try:
            C = np.linalg.inv(mid)
        except np.linalg.LinAlgError:
            return
        self.C = arb_mat([[arb(float(C[i][j])) for j in range(n)] for i in range(n)])
        self.A2 = self.C * arb_mat(A)
        self.ok = True

    def solve(self, b):
        if not self.ok:
            return None
        b2 = self.C * arb_mat([[x] for x in b])
        try:
            x = self.A2.solve(b2)
        except ZeroDivisionError:
            return None
        out = [x[i, 0] for i in range(self.n)]
        if any(not v.is_finite() for v in out):
            return None
        return out


def leaf_mv(ch, B, lo, hi, Tt):
    N = ch.N; ng = ch.ng
    D = iv.pi / 180
    p0 = [fr((a + b) / 2) * D for a, b in zip(lo, hi)]
    pB = [hull(fr(a), fr(b)) * D for a, b in zip(lo, hi)]
    rad = [fr((b - a) / 2) * D for a, b in zip(lo, hi)]
    if len(B) != N or len(set(B)) != N:
        return None
    T0, TB = ch.th(p0), ch.th(pB)
    R0 = [ch.row(r, T0, p0) for r in B]; RB = [ch.row(r, TB, pB) for r in B]
    A0 = [R0[i][0] for i in range(N)]; h0 = [R0[i][1] for i in range(N)]
    AB = [RB[i][0] for i in range(N)]; hB = [RB[i][1] for i in range(N)]
    A0T = [[A0[j][i] for j in range(N)] for i in range(N)]; ABT = [[AB[j][i] for j in range(N)] for i in range(N)]
    c = [iv.mpf(0)] * N; c[ch.IL] = ONE
    P0, P0T, PB, PBT = Pre(A0), Pre(A0T), Pre(AB), Pre(ABT)
    x0 = P0.solve(h0); lam0 = P0T.solve(c); lamB = PBT.solve(c); xB = PB.solve(hB)
    if x0 is None or lam0 is None or lamB is None or xB is None:
        return None
    g = x0[ch.IL]
    lam = list(lam0)
    for k in range(ng):
        dA = [RB[i][2][k] for i in range(N)]; dh = [RB[i][3][k] for i in range(N)]
        box = arb.union(-rad[k], rad[k])
        rhs = [-sum((dA[j][i] * lamB[j] for j in range(N)), iv.mpf(0)) for i in range(N)]
        dl = PBT.solve(rhs)
        if dl is None:
            return None
        lam = [lam[i] + dl[i] * box for i in range(N)]
        dg = sum((lamB[i] * (dh[i] - sum((dA[i][j] * xB[j] for j in range(N)), iv.mpf(0))) for i in range(N)), iv.mpf(0))
        g = g + dg * box
    tot = g
    for i, r in enumerate(B):
        if lam[i].lower() < 0:
            rr = ch.rows[r]
            if rr[0] in ('lo', 'hi'):
                sm = fr(Tt)
            elif rr[0] == 'cell' and ('cell', rr[1], rr[2], rr[3], rr[4], -rr[5]) in ch.rows:
                sm = 1 + iv.sqrt(2)          # transverse cell: slack in (0, 2 rho), rho <= (1 + sqrt2)/2
            else:
                sm = fr(Tt) * 2 * iv.sqrt(2)
            tot = tot + lam[i].lower() * sm
    return tot


def leaf_nv(ch, y, lo, hi, Tt):
    N = ch.N
    D = iv.pi / 180
    pB = [hull(fr(a), fr(b)) * D for a, b in zip(lo, hi)]
    TB = ch.th(pB)
    yv = [iv.mpf(Fr(float(v)).numerator) / Fr(float(v)).denominator for v in y]
    if any(v.lower() < 0 for v in yv) or len(yv) != len(ch.rows):
        return None
    res = [iv.mpf(0)] * N; res[ch.IL] = ONE
    acc = iv.mpf(0)
    for r in range(len(ch.rows)):
        co, rh, _, _ = ch.row(r, TB, pB)
        acc += yv[r] * rh
        for j in range(N):
            if not co[j].is_zero():
                res[j] -= yv[r] * co[j]
    tot = acc
    for j in range(N):
        if res[j].lower() < 0:
            tot += res[j].lower() * fr(Tt)
    return tot


def main():
    cert = json.load(open(sys.argv[1]))
    Tt = Fr(cert['T'])
    if '--target' in sys.argv:
        Tt = Fr(sys.argv[sys.argv.index('--target') + 1])
    tamper = int(sys.argv[sys.argv.index('--tamper') + 1]) if '--tamper' in sys.argv else -1
    # --sample K SEED: verify only K randomly chosen leaves (tree structure still fully walked); a SPOT CHECK, never a certificate
    sample = None
    if '--sample' in sys.argv:
        import random
        K = int(sys.argv[sys.argv.index('--sample') + 1]); seed = int(sys.argv[sys.argv.index('--sample') + 2])
        nleaves = sum(1 for nd in cert['tree'] if 's' not in nd)
        sample = set(random.Random(seed).sample(range(nleaves), min(K, nleaves)))
    ch = Chk(cert)
    tree = cert['tree']
    lo0 = [Fr(x) for x in cert['box_lo']]; hi0 = [Fr(x) for x in cert['box_hi']]
    stats = dict(leaves=0, mv=0, nv=0, fail=0, min_margin=math.inf)
    pos = [0]; leafno = [0]

    def walk(lo, hi):
        if pos[0] >= len(tree):
            raise ValueError('tree truncated')
        nd = tree[pos[0]]; pos[0] += 1
        if 's' in nd:
            d = nd['s']; m = (lo[d] + hi[d]) / 2
            lo1, hi1 = list(lo), list(hi); hi1[d] = m
            lo2, hi2 = list(lo), list(hi); lo2[d] = m
            walk(lo1, hi1); walk(lo2, hi2)
            return
        stats['leaves'] += 1
        me = leafno[0]; leafno[0] += 1
        if sample is not None and me not in sample:
            return
        if nd.get('m') == 'mv':
            B = list(nd['B'])
            if me == tamper:
                B = B[:-1] + [B[0]]
            t = leaf_mv(ch, B, lo, hi, Tt); stats['mv'] += 1
        else:
            y = list(nd['y'])
            if me == tamper:
                y = [repr(float(v) * 0.5) for v in y]
            t = leaf_nv(ch, y, lo, hi, Tt); stats['nv'] += 1
        if t is None or not (t.lower() >= fr(Tt).upper()):
            stats['fail'] += 1
        else:
            stats['min_margin'] = min(stats['min_margin'], float(t.lower()) - float(fr(Tt).upper()))
    walk(lo0, hi0)
    complete = (pos[0] == len(tree))
    ok = stats['fail'] == 0 and complete and stats['leaves'] > 0
    if sample is not None:
        print('SPOT CHECK ONLY: %d sampled leaves verified of the tree' % len(sample))
    print('%s: target %s leaves %d (mv %d, nv %d) failed %d complete %s min margin %.3e -> %s' % (
        sys.argv[1].split('/')[-1], Tt, stats['leaves'], stats['mv'], stats['nv'], stats['fail'], complete, stats['min_margin'],
        'VERIFIED' if ok else 'REJECTED'))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
