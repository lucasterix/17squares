"""iface-adv: non-author exact controls for ISC-E1V-10 (B-20260924-011, stage 1).

Replay from the repository root (Python 3 standard library only):

    python teams/team-b/runs/20260924-07/iface-adv/adv_check.py

Written independently of teams/team-b/runs/20260924-07/iface/check_interface.py
(that module is NOT imported).  Geometry is computed from exact rational
VERTICES (support values and separation gaps by vertex projection), not from the
author's closed-form h(n,u).  Every certified statement uses fractions.Fraction
and an explicit raise; floats appear only in the labelled discovery LP (section
LP), whose output points are re-verified exactly before anything is reported.
Never run with python -O (no assert is used, but do not do it anyway).
Writes AUDIT_CHECKS.json next to this file (deterministic) and prints PASS lines.
"""
import hashlib
import json
import random
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUN = HERE.parent
ROOT = HERE.parents[4]
IFACE = RUN / 'iface'

PINS = {
    IFACE / 'inputs' / 'WITNESS_SIMPLE.json': '1436aff5aa0165546fa591204e3eb72493163b4f9a5721b28a2d8dadb5811628',
    HERE / 'inputs' / 'WITNESS.json': 'bd56e0001fe2a4dc12a27cceb3e24f488272cf1ebf8af61609d91c320147b436',
    IFACE / 'inputs' / 'e1v.json': '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70',
    IFACE / 'CERTIFICATE.json': 'cbc6e4f0ba4157717c9e156bd27e98a697d57ec19de7ff13890787f2db6cb902',
    IFACE / 'COUNTEREXAMPLE_S1.json': '772b1c7dcd753c42384947075b1ca366569f2166560d29c5fa8d1f154abc9b14',
    IFACE / 'CHECKS.json': '568576548baebf0a0614f97a7609b079fe815cc2a99dca6426c0397fe42228cb',
    ROOT / 'archive' / 'legacy_workspace' / 'candidate_data.json':
        '3928c7e56f612e1aa44228ba4c20013e3cc2d9d84ba4b8ef60407cbff7496f53',
}
L_W = F(2337, 500)
PHI_A = 2385185156470758799783378264176179627201311940
PHI_B = 510142188953780410183402374183418186712983407
MASTER_OVERLAPS = [(0, 10), (0, 14), (1, 7), (3, 6), (3, 15), (4, 16), (7, 10), (7, 15), (9, 13), (12, 13)]
MASTER_COMPONENTS = [[0, 3, 4, 5, 7, 8, 13], [1], [2, 6, 9, 15], [10], [11, 12, 16], [14]]
CROSS = [(1, 7), (3, 15), (4, 16), (7, 15), (12, 13)]


def need(cond, msg):
    if not cond:
        raise RuntimeError('ADV CHECK FAILED: ' + msg)


def load(path):
    raw = path.read_bytes()
    hx = hashlib.sha256(raw).hexdigest()
    need(hx == PINS[path], 'pinned sha256 of %s' % path.name)
    return json.loads(raw), hx


# ------------------------------------------------------------------ geometry
def J(v):
    return (-v[1], v[0])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def rotq(u, q):
    for _ in range(q % 4):
        u = J(u)
    return u


def rot_t(u, t):
    """Exact rotation of u by 2*atan(t) (rational t)."""
    c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
    return (c * u[0] - s * u[1], s * u[0] + c * u[1])


def verts(c, u):
    v = J(u)
    return [(c[0] + (s * u[0] + t * v[0]) / 2, c[1] + (s * u[1] + t * v[1]) / 2)
            for s, t in ((1, 1), (1, -1), (-1, -1), (-1, 1))]


def proj(n, P):
    return [n[0] * x + n[1] * y for x, y in P]


def pgap(n, Pi, Pj):
    """min over Q_j of n.z minus max over Q_i of n.z (vertex projection)."""
    return min(proj(n, Pj)) - max(proj(n, Pi))


def hv(n, u):
    return max(proj(n, verts((F(0), F(0)), u)))


def axes(u):
    return [rotq(u, q) for q in range(4)]


def disjoint(ci, ui, cj, uj):
    Pi, Pj = verts(ci, ui), verts(cj, uj)
    return max(pgap(n, Pi, Pj) for n in axes(ui) + axes(uj)) >= 0


def best_gap(ci, ui, cj, uj):
    Pi, Pj = verts(ci, ui), verts(cj, uj)
    return max((pgap(n, Pi, Pj), n) for n in axes(ui) + axes(uj))


def contained(c, u, L):
    return all(0 <= x <= L and 0 <= y <= L for x, y in verts(c, u))


def wslack(wall, c, u, L):
    P = verts(c, u)
    xs, ys = [p[0] for p in P], [p[1] for p in P]
    return {'left': min(xs), 'right': L - max(xs), 'bottom': min(ys), 'top': L - max(ys)}[wall]


def wdir(wall):
    return (F(1), F(0)) if wall in ('left', 'right') else (F(0), F(1))


def components(C):
    n = len(C)
    par = list(range(n))

    def f(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for a, b in combinations(range(n), 2):
        d = sub(C[a], C[b])
        if dot(d, d) < F(5, 4):
            par[f(a)] = f(b)
    groups = {}
    for a in range(n):
        groups.setdefault(f(a), []).append(a)
    return sorted(groups.values())


# --------------------------------------------------------------- certificate
def load_cert():
    cert, hx = load(IFACE / 'CERTIFICATE.json')
    pairs = []
    for p in cert['pairs']:
        i, j, o, q, lam = p['i'], p['j'], p['owner'], p['side'], F(p['lambda'])
        need(o in (i, j) and lam > 0 and q in (0, 1, 2, 3), 'certificate pair format')
        pairs.append({'i': i, 'j': j, 'o': o, 'p': j if o == i else i, 'q': q, 'lam': lam})
    walls = []
    for w in cert['walls']:
        mu = F(w['mu'])
        need(mu > 0 and w['wall'] in ('left', 'right', 'bottom', 'top'), 'wall format')
        walls.append({'i': w['square'], 'wall': w['wall'], 'mu': mu})
    return pairs, walls, hx


def sigma(k, C, U):
    n = rotq(U[k['o']], k['q'])
    return pgap(n, verts(C[k['i']], U[k['i']]), verts(C[k['j']], U[k['j']]))


def stress_sum(pairs, walls, C, U, L):
    return (sum(k['lam'] * sigma(k, C, U) for k in pairs)
            + sum(w['mu'] * wslack(w['wall'], C[w['i']], U[w['i']], L) for w in walls))


def force_balance(pairs, walls, U, n):
    Fx, Fy, M = [F(0)] * n, [F(0)] * n, F(0)
    for k in pairs:
        v = rotq(U[k['o']], k['q'])
        Fx[k['j']] += k['lam'] * v[0]
        Fy[k['j']] += k['lam'] * v[1]
        Fx[k['i']] -= k['lam'] * v[0]
        Fy[k['i']] -= k['lam'] * v[1]
    for w in walls:
        s = {'left': (1, 0), 'right': (-1, 0), 'bottom': (0, 1), 'top': (0, -1)}[w['wall']]
        Fx[w['i']] += s[0] * w['mu']
        Fy[w['i']] += s[1] * w['mu']
        if w['wall'] in ('right', 'top'):
            M += w['mu']
    return all(x == 0 for x in Fx) and all(y == 0 for y in Fy), M


def D_margin(pairs, C, U):
    """Largest gap over all non-designated side normals of stressed pairs at
    the given frames (Theorem A needs it < 0)."""
    worst = None
    for k in pairs:
        i, j = k['i'], k['j']
        nstar = rotq(U[k['o']], k['q'])
        Pi, Pj = verts(C[i], U[i]), verts(C[j], U[j])
        for n in set(axes(U[i]) + axes(U[j])):
            if n == nstar:
                continue
            g = pgap(n, Pi, Pj)
            worst = g if worst is None or g > worst else worst
    return worst


def Pfun(pairs, walls, C, Ua, Uref):
    """Frame-dependent part P = Phi(u) - sum lam (n_k - n_k*).(c_j - c_i)."""
    tot = F(0)
    for k in pairs:
        n = rotq(Ua[k['o']], k['q'])
        ns = rotq(Uref[k['o']], k['q'])
        tot += k['lam'] * (F(1, 2) + hv(n, Ua[k['p']]))
        tot -= k['lam'] * dot(sub(n, ns), sub(C[k['j']], C[k['i']]))
    for w in walls:
        tot += w['mu'] * hv(wdir(w['wall']), Ua[w['i']])
    return tot


# -------------------------------------------------- Theorem B (own version)
def smooth(n, u):
    c, s = dot(n, u), dot(n, J(u))
    if c == 0 or s == 0:
        return None
    s1, s2 = (1 if c > 0 else -1), (1 if s > 0 else -1)
    return abs(c) + abs(s), s2 * c - s1 * s       # value and derivative of s1 cos + s2 sin


def twin_q(n, u):
    qs = [q for q in range(4) if rotq(u, q) == n]
    return qs[0] if qs else None


def gradient(pairs, walls, C0, U, n):
    g = [F(0)] * n
    for k in pairs:
        o, p, lam = k['o'], k['p'], k['lam']
        nn = rotq(U[o], k['q'])
        d0 = sub(C0[k['j']], C0[k['i']])
        sm = smooth(nn, U[p])
        if sm is not None:
            g[o] += lam * sm[1] / 2
            g[p] -= lam * sm[1] / 2
        g[o] -= lam * dot(J(nn), d0)
    for w in walls:
        sm = smooth(wdir(w['wall']), U[w['i']])
        if sm is not None:
            g[w['i']] -= w['mu'] * sm[1] / 2
    return g


def kinks(pairs, walls, U, n):
    """Coefficient of |eps_m| in P when only square m turns (nonsmooth terms)."""
    kk = [F(0)] * n
    for k in pairs:
        if smooth(rotq(U[k['o']], k['q']), U[k['p']]) is None:
            kk[k['o']] += k['lam'] / 2
            kk[k['p']] += k['lam'] / 2
    for w in walls:
        if smooth(wdir(w['wall']), U[w['i']]) is None:
            kk[w['i']] += w['mu'] / 2
    return kk


def Delta(pairs, walls, C0, U, eta, rho, n):
    g = gradient(pairs, walls, C0, U, n)
    lin = eta * sum(abs(x) for x in g)
    sec = rt = tw = F(0)
    for k in pairs:
        nn = rotq(U[k['o']], k['q'])
        d0 = sub(C0[k['j']], C0[k['i']])
        a, t = dot(nn, d0), dot(J(nn), d0)
        if smooth(nn, U[k['p']]) is not None:
            sec += k['lam'] * F(3, 2) * eta ** 2
        else:
            need(twin_q(nn, U[k['p']]) is not None, 'nonsmooth pair is a twin pair')
            tw += k['lam'] * (2 * eta ** 2 * (abs(a) + 3 * rho) + 2 * eta * (abs(t) + 3 * rho))
        sec += k['lam'] * (abs(a) * eta ** 2 / 2 + abs(t) * eta ** 3 / 6)
        rt += k['lam'] * 3 * rho * eta
    for w in walls:
        if smooth(wdir(w['wall']), U[w['i']]) is not None:
            sec += w['mu'] * F(3, 8) * eta ** 2
    return {'Delta': lin + sec + rt + tw, 'Delta0': lin + sec + rt, 'linear': lin,
            'second': sec, 'rho_eta': rt, 'twin': tw, 'g': g}


def BF(pairs, C0, U, eta, rho):
    worst = None
    for k in pairs:
        i, j = k['i'], k['j']
        nstar = rotq(U[k['o']], k['q'])
        tq = twin_q(nstar, U[k['p']])
        d0 = sub(C0[j], C0[i])
        for m in (i, j):
            mb = j if m == i else i
            for q in range(4):
                if (m == k['o'] and q == k['q']) or (m == k['p'] and tq is not None and q == tq):
                    continue
                n0 = rotq(U[m], q)
                sm = smooth(n0, U[mb])
                ell = F(1, 2)
                if sm is not None:
                    ell = max(ell, (sm[0] - 2 * abs(sm[1]) * eta - 3 * eta ** 2) / 2)
                ub = dot(n0, d0) + eta * (abs(d0[0]) + abs(d0[1])) + 3 * rho - F(1, 2) - ell
                worst = ub if worst is None or ub > worst else worst
    return worst


# ------------------------------------------------ discovery LP (floats only)
def simplex_max(A, b, c):
    """Dense tableau simplex, max c.x s.t. A x <= b, x >= 0, b >= 0.  Floats;
    DISCOVERY ONLY: every point it returns is re-verified exactly."""
    m, n = len(A), len(A[0])
    T = [list(map(float, A[r])) + [1.0 if s == r else 0.0 for s in range(m)] + [float(b[r])] for r in range(m)]
    z = [-float(x) for x in c] + [0.0] * m + [0.0]
    basis = [n + r for r in range(m)]
    tol = 1e-11
    for it in range(20000):
        if it < 5000:
            cand = min(range(n + m), key=lambda j: z[j])
            e = cand if z[cand] < -tol else None
        else:
            e = next((j for j in range(n + m) if z[j] < -tol), None)
        if e is None:
            break
        best = None
        for r in range(m):
            if T[r][e] > tol:
                ratio = T[r][-1] / T[r][e]
                if best is None or ratio < best[0] - 1e-14 or (abs(ratio - best[0]) <= 1e-14 and basis[r] < basis[best[1]]):
                    best = (ratio, r)
        need(best is not None, 'LP unbounded (discovery)')
        r = best[1]
        pv = T[r][e]
        T[r] = [x / pv for x in T[r]]
        for s in range(m):
            if s != r and T[s][e] != 0.0:
                f = T[s][e]
                T[s] = [x - f * y for x, y in zip(T[s], T[r])]
        f = z[e]
        z = [x - f * y for x, y in zip(z, T[r])]
        basis[r] = e
    else:
        raise RuntimeError('LP iteration cap (discovery)')
    x = [0.0] * n
    for r, bi in enumerate(basis):
        if bi < n:
            x[bi] = T[r][-1]
    return x


def drop_lp(I, pairs, C0, U, L, rho, drops, normals):
    """Max common margin tau over centres in the rho-box (fixed frames U), all
    ten squares in [0,L]^2, every pair of I not in `drops` separated by its
    chosen normal.  Returns (tau_float, exact verified configuration or None)."""
    idx = {a: r for r, a in enumerate(I)}
    nv = 2 * len(I) + 1
    Mbig, cap = F(1), F(1, 20)
    A, b = [], []
    for a, bb in combinations(I, 2):
        if (a, bb) in drops:
            continue
        n = normals[(a, bb)]
        g0 = n[0] * (C0[bb][0] - C0[a][0]) + n[1] * (C0[bb][1] - C0[a][1]) - hv(n, U[a]) - hv(n, U[bb])
        row = [F(0)] * nv
        row[2 * idx[bb]] -= n[0]
        row[2 * idx[bb] + 1] -= n[1]
        row[2 * idx[a]] += n[0]
        row[2 * idx[a] + 1] += n[1]
        row[-1] = F(1)
        A.append(row)
        b.append(g0 + Mbig)
    for a in I:
        hx, hy = hv((F(1), F(0)), U[a]), hv((F(0), F(1)), U[a])
        for coord, hh in ((0, hx), (1, hy)):
            lo = [F(0)] * nv
            lo[2 * idx[a] + coord] = F(-1)
            lo[-1] = F(1)
            A.append(lo)
            b.append(C0[a][coord] - rho - hh + Mbig)
            hi = [F(0)] * nv
            hi[2 * idx[a] + coord] = F(1)
            hi[-1] = F(1)
            A.append(hi)
            b.append(L - C0[a][coord] + rho - hh + Mbig)
            bx = [F(0)] * nv
            bx[2 * idx[a] + coord] = F(1)
            A.append(bx)
            b.append(2 * rho)
    capr = [F(0)] * nv
    capr[-1] = F(1)
    A.append(capr)
    b.append(Mbig + cap)
    need(all(x >= 0 for x in b), 'LP initial basis feasible')
    obj = [F(0)] * (nv - 1) + [F(1)]
    x = simplex_max(A, b, obj)
    tau = x[-1] - float(Mbig)
    if tau <= 1e-9:
        return tau, None
    C = list(C0)
    for a in I:
        xs = []
        for coord in (0, 1):
            v = F(round(x[2 * idx[a] + coord] * 10 ** 13), 10 ** 13)
            v = min(max(v, F(0)), 2 * rho)
            xs.append(C0[a][coord] - rho + v)
        C[a] = (xs[0], xs[1])
    ok_pairs = all(disjoint(C[a], U[a], C[bb], U[bb]) for a, bb in combinations(I, 2) if (a, bb) not in drops)
    ok_cont = all(contained(C[a], U[a], L) for a in I)
    ok_box = all(abs(C[a][0] - C0[a][0]) <= rho and abs(C[a][1] - C0[a][1]) <= rho for a in I)
    need(ok_pairs and ok_cont and ok_box, 'exact re-verification of LP point, drops %s' % (drops,))
    marg = min(best_gap(C[a], U[a], C[bb], U[bb])[0] for a, bb in combinations(I, 2) if (a, bb) not in drops)
    need(len(drops) > 0, 'full network feasible in the box: contradicts Theorem A (investigate)')
    dgap = {'%d-%d' % d: float(best_gap(C[d[0]], U[d[0]], C[d[1]], U[d[1]])[0]) for d in drops}
    return tau, {'min_pair_margin': marg, 'dropped_pair_best_gap': dgap,
                 'min_wall_margin': min(min(wslack(w, C[a], U[a], L) for w in ('left', 'right', 'bottom', 'top')) for a in I),
                 'centres': {a: [str(C[a][0]), str(C[a][1])] for a in I}}


# ---------------------------------------------------------------------- main
def main():
    out = {'arithmetic': 'exact Fractions (vertex-projection geometry); floats only in the labelled discovery LP, '
                         'whose points are re-verified exactly',
           'author_module_imported': False}
    Wd, hW = load(IFACE / 'inputs' / 'WITNESS_SIMPLE.json')
    Wf, hWf = load(HERE / 'inputs' / 'WITNESS.json')
    Ed, hE = load(IFACE / 'inputs' / 'e1v.json')
    E1d, hE1 = load(ROOT / 'archive' / 'legacy_workspace' / 'candidate_data.json')
    Sx, hS = load(IFACE / 'COUNTEREXAMPLE_S1.json')
    AC, hC = load(IFACE / 'CHECKS.json')
    pairs, walls, hcert = load_cert()
    out['inputs_sha256'] = {'WITNESS_SIMPLE': hW, 'WITNESS (7779d0f2)': hWf, 'e1v': hE, 'E1 candidate_data': hE1,
                            'COUNTEREXAMPLE_S1': hS, 'author CHECKS': hC, 'CERTIFICATE': hcert}

    def poses(d):
        return ([(F(s['x']), F(s['y'])) for s in d['squares']],
                [(F(s['cos']), F(s['sin'])) for s in d['squares']])
    Cw, Uw = poses(Wd)
    Cf, Uf = poses(Wf)
    Ce, Ue = poses(Ed)
    Lw, Lf, Le = F(Wd['L']), F(Wf['L']), F(Ed['L'])
    N = 17
    need(Lw == L_W and Le == F(11689, 2500), 'container sides')
    need(all(dot(u, u) == 1 for u in Ue), 'E1V frames exactly unit')
    need(Uw == Ue and Uf == Ue, 'witness, full witness and E1V share frames exactly')
    U = Ue
    I = sorted({k['i'] for k in pairs} | {k['j'] for k in pairs} | {w['i'] for w in walls})
    need(I == [1, 3, 4, 7, 8, 11, 12, 13, 15, 16], 'ten certificate squares')

    # ---- (1) balance, Phi*, identity (own route: Phi = L - stress sum)
    ok, M = force_balance(pairs, walls, U, N)
    need(ok and M == 1, 'exact force balance and normalisation')
    rng = random.Random(20260925)
    phis = []
    for C, L in ((Cw, Lw), (Ce, Le), (Cf, Lf)):
        phis.append(L - stress_sum(pairs, walls, C, U, L))
    Cr = [(F(rng.randint(0, 10 ** 6), 10 ** 5), F(rng.randint(0, 10 ** 6), 10 ** 5)) for _ in range(N)]
    phis.append(F(7) - stress_sum(pairs, walls, Cr, U, F(7)))
    need(len(set(phis)) == 1, 'L - stress sum independent of centres and L')
    Phi = phis[0]
    need(Phi == F(PHI_A, PHI_B), 'Phi* equals the stated a/b')
    need(str(Phi) == AC['Phi_star'], 'Phi* equals author CHECKS')
    out['Phi_star'] = str(Phi)
    out['Phi_star_float'] = float(Phi)
    print('PASS 1: force balance exact, Phi* = a/b = %.16f (independent of centres, own vertex route)' % float(Phi))

    # ---- (2) components and witness verdicts
    comps = components(Cw)
    need(comps == MASTER_COMPONENTS and components(Ce) == MASTER_COMPONENTS and components(Cf) == MASTER_COMPONENTS,
         'short-neighbour components (strict sqrt5/2)')
    cid = {a: r for r, g in enumerate(comps) for a in g}
    wit = {}
    for name, C, L in (('WITNESS_SIMPLE', Cw, Lw), ('WITNESS_full_7779d0f2', Cf, Lf)):
        cont = all(contained(C[a], U[a], L) for a in range(N))
        ov = [(a, b) for a, b in combinations(range(N), 2) if not disjoint(C[a], U[a], C[b], U[b])]
        intra_ok = all(disjoint(C[a], U[a], C[b], U[b]) for a, b in combinations(range(N), 2) if cid[a] == cid[b])
        dm = D_margin(pairs, C, U)
        sig = {(k['i'], k['j']): sigma(k, C, U) for k in pairs}
        neg = sorted(p for p, s in sig.items() if s < 0)
        wsl = [wslack(w['wall'], C[w['i']], U[w['i']], L) for w in walls]
        need(cont, name + ' contained')
        need(ov == MASTER_OVERLAPS, name + ' has exactly the master ten overlaps')
        need(intra_ok, name + ' every intra-component pair disjoint')
        need(dm < 0, name + ' in D(u*)')
        need(L < Phi, name + ' L < Phi*')
        need(neg == CROSS, name + ' negative designated gaps = five cross pairs')
        need(all(s >= 0 for s in wsl), name + ' stressed wall slacks >= 0')
        need(L - Phi == stress_sum(pairs, walls, C, U, L), name + ' identity')
        wit[name] = {'L': str(L), 'L_float': float(L), 'L_minus_Phi_float': float(L - Phi),
                     'D_margin_float': float(dm), 'overlaps': ov,
                     'designated_gaps_float': {'%d-%d' % p: float(s) for p, s in sig.items()},
                     'min_stressed_wall_slack_float': float(min(wsl)),
                     'all_intra_component_pairs_disjoint': True, 'contained': True}
    out['witness_verdicts'] = wit
    print('PASS 2: both witness files: ten master overlaps, all cross; intra legal; in D(u*); L < Phi*; '
          'negative designated gaps exactly the five cross pairs')

    # ---- (3) E1V retained
    need(all(disjoint(Ce[a], U[a], Ce[b], U[b]) for a, b in combinations(range(N), 2)), 'E1V 136 pairs disjoint')
    need(all(contained(Ce[a], U[a], Le) for a in range(N)), 'E1V contained')
    dmE = D_margin(pairs, Ce, U)
    need(dmE < 0, 'E1V in D(u*)')
    sE = [sigma(k, Ce, U) for k in pairs]
    need(all(s >= 0 for s in sE), 'E1V designated gaps >= 0')
    need(Le >= Phi and Le - Phi == stress_sum(pairs, walls, Ce, U, Le), 'E1V retained, identity')
    out['E1V'] = {'legal_136_pairs_and_contained': True, 'D_margin_float': float(dmE),
                  'V_minus_Phi_float': float(Le - Phi), 'min_designated_gap_float': float(min(sE))}
    print('PASS 3: E1V legal (136 pairs, containment), in D(u*), all stressed slacks >= 0, V - Phi* = %.3e'
          % float(Le - Phi))

    # distance-angle rows at the witness (comparison claim)
    for a, b in combinations(range(N), 2):
        d = sub(Cw[a], Cw[b])
        w = abs(dot(U[a], U[b])) + abs(dot(J(U[a]), U[b]))
        need(4 * dot(d, d) >= (1 + w) ** 2, 'distance-angle row %d-%d' % (a, b))
    out['witness_passes_136_distance_angle_rows'] = True

    # ---- (4) Theorem B boxes: own Delta and (BF); compare with author
    boxes = []
    for (eta, rho, ref), arow in zip(((F(1, 2000), F(1, 100), 'witness'), (F(1, 1000), F(1, 200), 'witness'),
                                      (F(1, 2000), F(1, 100), 'E1V')), AC['theorem_B_boxes']):
        C0 = Cw if ref == 'witness' else Ce
        D = Delta(pairs, walls, C0, U, eta, rho, N)
        bf = BF(pairs, C0, U, eta, rho)
        need(bf < 0, 'BF %s %s %s' % (eta, rho, ref))
        need(str(D['Delta']) == arow['Delta'], 'Delta equals author value exactly')
        bound = Phi - D['Delta']
        boxes.append({'eta': str(eta), 'rho': str(rho), 'ref': ref, 'Delta_float': float(D['Delta']),
                      'bound_float': float(bound), 'BF_worst_float': float(bf),
                      'bound_gt_2337_500': bound > L_W})
    need(boxes[0]['bound_gt_2337_500'] and boxes[1]['bound_gt_2337_500'], 'witness boxes exclude 2337/500')
    extra = []
    for eta, rho in ((F(1, 1000), F(1, 100)), (F(1, 125), F(1, 100)), (F(1, 125), F(1, 200))):
        D = Delta(pairs, walls, Cw, U, eta, rho, N)
        bf = BF(pairs, Cw, U, eta, rho)
        extra.append({'eta': str(eta), 'rho': str(rho), 'BF_holds': bf < 0, 'bound_float': float(Phi - D['Delta']),
                      'bound_gt_2337_500': Phi - D['Delta'] > L_W})
    out['theorem_B_boxes_own'] = boxes
    out['theorem_B_extra_boxes'] = extra
    gW = gradient(pairs, walls, Cw, U, N)
    need(all(abs(float(x) - y) < 1e-12 for x, y in zip(gW, AC['gradient_float_witness_box'])), 'gradient = author')
    print('PASS 4: own Delta equals author Delta exactly on the three boxes; BF holds; extra boxes %s'
          % [(e['eta'], e['rho'], e['BF_holds'], round(e['bound_float'], 7)) for e in extra])

    # ---- (5) gradient and kinks by exact symmetric differences at the witness centres
    kk = kinks(pairs, walls, U, N)
    t = F(1, 10 ** 9)
    eps_approx = 2 * t
    P0 = Pfun(pairs, walls, Cw, U, U)
    need(P0 == Phi, 'P at reference frames equals Phi*')
    grad_rows = {}
    for m in I:
        Up = list(U)
        Um = list(U)
        Up[m] = rot_t(U[m], t)
        Um[m] = rot_t(U[m], -t)
        Pp, Pm = Pfun(pairs, walls, Cw, Up, U), Pfun(pairs, walls, Cw, Um, U)
        g_est = (Pp - Pm) / (2 * eps_approx)
        k_est = (Pp + Pm - 2 * Phi) / (2 * eps_approx)
        need(abs(g_est - gW[m]) < F(1, 10 ** 6), 'finite-difference gradient square %d' % m)
        need(abs(k_est - kk[m]) < F(1, 10 ** 6), 'finite-difference kink square %d' % m)
        grad_rows[m] = {'g_formula': float(gW[m]), 'g_fd': float(g_est), 'kink_formula': float(kk[m]),
                        'kink_fd': float(k_est)}
    out['gradient_finite_difference'] = grad_rows
    print('PASS 5: exact finite differences (t=1e-9) reproduce g_m and the |eps| kinks for all ten squares')

    # ---- (6) random + adversarial-corner samples in the box eta=1/1000, rho=1/200 (B1, B2, B3, identity)
    eta, rho = F(1, 1000), F(1, 200)
    D = Delta(pairs, walls, Cw, U, eta, rho, N)
    minB3 = None
    minB1 = None
    twin_ratio = F(0)
    K = 1000
    nsamp = 0
    for s in range(48):
        Ua = list(U)
        C = list(Cw)
        for m in I:
            if s < 16:
                tm = -(1 if gW[m] > 0 else -1) * eta / 2          # adversarial to the linear term
            else:
                tm = F(rng.randint(-K, K), K) * eta / 2
            Ua[m] = rot_t(U[m], tm)
            C[m] = (Cw[m][0] + F(rng.choice((-K, K)) if s < 16 else rng.randint(-K, K), K) * rho,
                    Cw[m][1] + F(rng.choice((-K, K)) if s < 16 else rng.randint(-K, K), K) * rho)
        P = Pfun(pairs, walls, C, Ua, U)
        need(stress_sum(pairs, walls, C, Ua, L_W) == L_W - P, 'Lemma 3.2 identity at perturbed frames')
        need(P >= Phi - D['Delta0'], 'B3 lower bound on the frame-dependent part')
        minB3 = P - Phi + D['Delta0'] if minB3 is None else min(minB3, P - Phi + D['Delta0'])
        for k in pairs:
            i, j = k['i'], k['j']
            nstar = rotq(U[k['o']], k['q'])
            tq = twin_q(nstar, U[k['p']])
            Pi, Pj = verts(C[i], Ua[i]), verts(C[j], Ua[j])
            for m in (i, j):
                for q in range(4):
                    if (m == k['o'] and q == k['q']) or (m == k['p'] and tq is not None and q == tq):
                        continue
                    g = pgap(rotq(Ua[m], q), Pi, Pj)
                    need(g < 0, 'B1 at a sample')
                    minB1 = g if minB1 is None or g > minB1 else minB1
            if tq is not None:
                d0 = sub(Cw[j], Cw[i])
                a0, t0 = dot(nstar, d0), dot(J(nstar), d0)
                tau = 2 * eta ** 2 * (abs(a0) + 3 * rho) + 2 * eta * (abs(t0) + 3 * rho)
                diff = pgap(rotq(Ua[k['o']], k['q']), Pi, Pj) - pgap(rotq(Ua[k['p']], tq), Pi, Pj)
                need(abs(diff) <= tau, 'B2 twin allowance at a sample')
                twin_ratio = max(twin_ratio, abs(diff) / tau)
        nsamp += 1
    out['box_samples'] = {'eta': '1/1000', 'rho': '1/200', 'samples': nsamp, 'adversarial_corner_samples': 16,
                          'min_B3_slack_float': float(minB3), 'max_nondesignated_gap_float': float(minB1),
                          'max_twin_ratio_float': float(twin_ratio)}
    print('PASS 6: %d exact box samples: identity, B1, B2 (max ratio %.3f), B3 (min slack %.3e)'
          % (nsamp, float(twin_ratio), float(minB3)))

    # ---- (6b) kink-aware adversarial frames: tilted squares turn (twins together) against g, axis squares fixed
    sgn = {}
    for grp in ((3, 13), (4, 8), (7,)):
        tot = sum(gW[m] for m in grp)
        for m in grp:
            sgn[m] = -1 if tot > 0 else 1
    sharp = []
    for s in range(8):
        Ua, C = list(U), list(Cw)
        for m in I:
            if m in sgn:
                Ua[m] = rot_t(U[m], sgn[m] * eta / 2)
            C[m] = (Cw[m][0] + rng.choice((-1, 1)) * rho, Cw[m][1] + rng.choice((-1, 1)) * rho)
        P = Pfun(pairs, walls, C, Ua, U)
        need(P >= Phi - D['Delta0'], 'B3 at kink-aware adversarial sample')
        sharp.append(P - Phi)
    out['box_samples']['kink_aware_adversarial_P_minus_Phi_float'] = [float(x) for x in sharp]
    out['box_samples']['Delta0_float'] = float(D['Delta0'])
    print('PASS 6b: kink-aware adversarial samples: min P-Phi* = %.3e >= -Delta0 = %.3e (linear term eta*sum|g| = %.3e)'
          % (float(min(sharp)), float(-D['Delta0']), float(D['linear'])))

    # ---- (7) E1 negative control (60-digit legacy record; data uncertainty ~1e-60)
    CE1, UE1 = poses(E1d)
    Ue1 = F(E1d['L'])
    cross = [UE1[m][1] * U[m][0] - UE1[m][0] * U[m][1] for m in range(N)]     # sin(eps_m) to data precision
    etaE = F(10001, 10000) * max(abs(cross[m]) for m in I) + F(1, 10 ** 55)
    rhoE = F(1, 10 ** 55)
    DE = Delta(pairs, walls, CE1, U, etaE, rhoE, N)
    bfE = BF(pairs, CE1, U, etaE, rhoE)
    need(bfE < 0, 'BF at the E1 box')
    boundE = Phi - DE['Delta']
    need(boundE <= Ue1, 'Theorem B at E1 must not exceed U')
    PE = Pfun(pairs, walls, CE1, UE1, U)
    SE = stress_sum(pairs, walls, CE1, UE1, Ue1)
    idres = Ue1 - PE - SE
    need(abs(idres) < F(1, 10 ** 50), 'identity at E1 up to data precision')
    need(SE > -F(1, 10 ** 50), 'E1 stressed slacks nonnegative up to data precision')
    need(PE >= Phi - DE['Delta0'], 'B3 at E1')
    gE = gradient(pairs, walls, CE1, U, N)
    lin = sum(gE[m] * cross[m] for m in I)
    resid = PE - Phi - lin
    need(abs(resid) < F(1, 10 ** 20), 'first-order bookkeeping at E1')
    dmE1 = D_margin(pairs, CE1, UE1)
    out['E1_negative_control'] = {
        'max_frame_deviation_eta_E_float': float(etaE), 'U_minus_Phi_float': float(Ue1 - Phi),
        'Theorem_B_bound_minus_U_float': float(boundE - Ue1), 'BF_worst_float': float(bfE),
        'P_E1_minus_Phi_float': float(PE - Phi), 'g_dot_eps_float': float(lin),
        'P_minus_Phi_minus_g_eps_float': float(resid), 'U_minus_P_E1_weighted_slack_float': float(SE),
        'nondesignated_margin_at_E1_frames_float': float(dmE1)}
    print('PASS 7: E1 control: eta_E=%.3e, U-Phi*=%.4e, g.eps=%.4e, residual %.1e, Theorem-B bound - U = %.3e <= 0'
          % (float(etaE), float(Ue1 - Phi), float(lin), float(resid), float(boundE - Ue1)))

    # ---- (8) counterexample to S1
    idx = [s['index'] for s in Sx['squares']]
    need(idx == I, 'S1 squares = I')
    Lx = F(Sx['L'])
    CX = {s['index']: (F(s['x']), F(s['y'])) for s in Sx['squares']}
    UX = {s['index']: (F(s['cos']), F(s['sin'])) for s in Sx['squares']}
    need(UX[7] == rot_t(U[7], F(1, 250)), 'square 7 rotated by 2atan(1/250)')
    need(all(UX[a] == U[a] for a in I if a != 7), 'other frames reference')
    need(all(disjoint(CX[a], UX[a], CX[b], UX[b]) for a, b in combinations(I, 2)), 'S1 45 pairs disjoint')
    need(all(contained(CX[a], UX[a], Lx) for a in I), 'S1 contained')
    need(Lx < L_W, 'S1 L < 2337/500')
    dsup = max(max(abs(CX[a][0] - Cw[a][0]), abs(CX[a][1] - Cw[a][1])) for a in I)
    need(dsup <= F(1, 100), 'S1 centres within 1/100')
    Ufull = list(U)
    Cfull = list(Cw)
    for a in I:
        Ufull[a], Cfull[a] = UX[a], CX[a]
    zs = [sigma(k, Cfull, Ufull) for k in pairs]
    need(all(z == 0 for z in zs), 'S1 ten designated gaps exactly zero')
    def caps(Cd, Ud, a, b):
        d = sub(Cd[b], Cd[a])
        return [q for q in range(4) if dot(rotq(Ud[a], q), d) >= 1 and abs(dot(J(rotq(Ud[a], q)), d)) < F(1, 2)]

    def short_edges(Cd, Ud):
        return [((a, b), caps(Cd, Ud, a, b), caps(Cd, Ud, b, a)) for a, b in combinations(I, 2)
                if dot(sub(Cd[a], Cd[b]), sub(Cd[a], Cd[b])) < F(5, 4)]
    se_w = short_edges(Cw, U)
    se_x = short_edges(Cfull, Ufull)
    need(se_w == se_x and all(len(x[1]) == 1 and len(x[2]) == 1 for x in se_w),
         'S1 counterexample keeps the witness short-neighbour edges and caps on I')
    out['S1_counterexample_short_edges_and_caps'] = [[list(e), c1, c2] for e, c1, c2 in se_x]
    out['S1_counterexample'] = {'L_float': float(Lx), 'centre_sup_distance_float': float(dsup),
                                'within_1_over_200': dsup <= F(1, 200), 'designated_gaps_all_zero': True}
    print('PASS 8: S1 counterexample legal, L=%.7f, centre sup-distance %.5f, ten designated gaps 0'
          % (float(Lx), float(dsup)))

    # ---- (9) collectivity: Prop 5.4 as stated, and drop-one LP (discovery + exact verification)
    step = F(1, 500)
    for (a, b), mover in zip(CROSS, (7, 3, 4, 7, 13)):
        k = [k for k in pairs if (k['i'], k['j']) == (a, b)][0]
        n = rotq(U[k['o']], k['q'])
        sg = 1 if mover == b else -1
        C2 = list(Cw)
        C2[mover] = (Cw[mover][0] + sg * step * n[0], Cw[mover][1] + sg * step * n[1])
        need(disjoint(C2[a], U[a], C2[b], U[b]) and all(contained(C2[x], U[x], L_W) for x in I), 'Prop 5.4 %s' % ((a, b),))
    normals = {}
    for a, b in combinations(I, 2):
        ks = [k for k in pairs if (k['i'], k['j']) == (a, b)]
        normals[(a, b)] = rotq(U[ks[0]['o']], ks[0]['q']) if ks else best_gap(Cw[a], U[a], Cw[b], U[b])[1]
    lp = {}
    rhoL = F(1, 200)
    drop_sets = [()] + [((k['i'], k['j']),) for k in pairs] + [((3, 15), (7, 15)), ((4, 16), (12, 13))]
    for ds in drop_sets:
        tau, res = drop_lp(I, pairs, Cw, U, L_W, rhoL, ds, normals)
        key = 'none' if not ds else '+'.join('%d-%d' % d for d in ds)
        row = {'tau_float_discovery': tau, 'all_cross': bool(ds) and all(d in CROSS for d in ds)}
        if res is not None:
            row.update({'exact_min_pair_margin_float': float(res['min_pair_margin']),
                        'exact_dropped_pair_best_gap_float': res['dropped_pair_best_gap'],
                        'exact_min_wall_margin_float': float(res['min_wall_margin']),
                        'verified_exactly': True, 'centres': res['centres']})
        else:
            row['verified_exactly'] = False
            row['meaning'] = 'no point found with the chosen separating normals: inconclusive, not an exclusion'
        lp[key] = row
    out['drop_lp_rho_1_200_frames_exact'] = lp
    need(lp['none']['tau_float_discovery'] < 0, 'full ten-pair network infeasible in the fixed-frame box (consistency)')
    for key in ('1-7', '4-16'):
        need(lp[key]['verified_exactly'], 'component interface %s necessary (exact point)' % key)
    need(not lp['3-15+7-15']['verified_exactly'], 'recorded: dropping both A-C interfaces found no point (inconclusive)')
    feas = sorted(k for k in lp if lp[k]['verified_exactly'])
    print('PASS 9: Prop 5.4 reproduced; full ten-pair LP tau=%.3e<0 (consistent); exactly verified legal points '
          '(dropped constraints only) in the fixed-frame rho=1/200 box at 2337/500 for drops %s'
          % (lp['none']['tau_float_discovery'], feas))

    # ---- (10) own degeneracy control: openness of D(u*) is load-bearing
    ua, ub = (F(1), F(0)), (F(3, 5), F(4, 5))
    ca, cb, Lc = (F(1, 2), F(1, 2)), (F(19, 14), F(19, 14)), F(72, 35)
    cp = [{'i': 0, 'j': 1, 'o': 0, 'p': 1, 'q': 0, 'lam': F(1)}]
    cw = [{'i': 0, 'wall': 'left', 'mu': F(1)}, {'i': 1, 'wall': 'right', 'mu': F(1)}]
    okc, Mc = force_balance(cp, cw, [ua, ub], 2)
    need(okc and Mc == 1, 'control balanced')
    Phic = Lc - stress_sum(cp, cw, [ca, cb], [ua, ub], Lc)
    need(Phic == F(12, 5), 'control Phi = 12/5')
    need(disjoint(ca, ua, cb, ub) and contained(ca, ua, Lc) and contained(cb, ub, Lc), 'control legal')
    need(Lc < Phic, 'control below Phi')
    need(sigma(cp[0], [ca, cb], [ua, ub]) < 0, 'designated gap negative')
    dmc = D_margin(cp, [ca, cb], [ua, ub])
    need(dmc == 0, 'control lies on the boundary of D (a non-designated normal has gap exactly 0)')
    sep = [n for n in axes(ua) + axes(ub) if pgap(n, verts(ca, ua), verts(cb, ub)) >= 0]
    need(sep == [ub], 'the only separating side normal is (3/5,4/5) with gap 0')
    out['own_degeneracy_control'] = {'L': '72/35', 'Phi': '12/5', 'legal': True, 'D_margin': '0',
                                     'separating_normal': ['3/5', '4/5'],
                                     'meaning': 'Theorem A is false on the closure of D(u*); the strict (open) '
                                                'hypothesis is necessary and is correctly stated'}
    print('PASS 10: own contact control: legal pair at L=72/35 < Phi=12/5 on the boundary of D (gap exactly 0); '
          'closure of D would falsify Theorem A; the open D is correct')

    # ---- (10b) re-verify the author's contact example (Example 5.4) with the vertex route
    ca2, cb2, L2 = (F(1, 2), F(1, 2)), (F(17, 10), F(7, 10)), F(12, 5)
    need(disjoint(ca2, ua, cb2, ub) and contained(ca2, ua, L2) and contained(cb2, ub, L2), 'Ex 5.4 legal')
    need(L2 - stress_sum(cp, cw, [ca2, cb2], [ua, ub], L2) == F(12, 5), 'Ex 5.4 Phi = 12/5')
    need(sigma(cp[0], [ca2, cb2], [ua, ub]) == 0 and wslack('left', ca2, ua, L2) == 0
         and wslack('right', cb2, ub, L2) == 0, 'Ex 5.4 equality with contacts')
    need(D_margin(cp, [ca2, cb2], [ua, ub]) < 0, 'Ex 5.4 inside the open D')
    out['author_contact_example_reverified'] = True
    print('PASS 10b: author Example 5.4 re-verified (legal, in open D, sigma = 0, Phi = L = 12/5)')

    (HERE / 'AUDIT_CHECKS.json').write_text(json.dumps(out, indent=1, sort_keys=True, default=str) + '\n',
                                            encoding='utf-8', newline='\n')
    print('PASS: iface-adv exact controls complete')


if __name__ == '__main__':
    main()
