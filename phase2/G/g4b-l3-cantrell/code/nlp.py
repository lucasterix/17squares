"""Full 17-square NLPs around L3 (B004) and Cantrell (B006) (FLOAT). Own copy/adaptation of
phase2/S4/s4-burns-scout/code/burns_nlp.py (min L s.t. all vertices in [0,L]^2; each near pair separated by a
line with angle/offset variables; SLSQP).  Every endpoint is re-checked by an independent SAT overlap test; an
endpoint with L < U - 1e-9 that passes the SAT test triggers the ALERT rule.

usage: nlp.py <C|L3> <part A|B|C> [start end]
  A: one square frozen at its basin angle + delta (absolute), all else free
  C: relative rotation of one square against a reference square of its group (equality constraint)
  B: type-violation starts (all angles free), endpoints classified by L and angle pattern
"""
import sys, math, json, time
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell/code')
from wlib import load_basin, IDX_L3, IDX_C, U, DIR

ALERT = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/ALERT_CANDIDATE_BELOW_U.md'
D2R = math.pi / 180


def verts(X):
    x, y, a = X[:, 0], X[:, 1], X[:, 2]
    ca, sa = np.cos(a), np.sin(a)
    V = []
    for e1_, e2_ in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        V.append(np.stack([x + (e1_ * ca - e2_ * sa) / 2, y + (e1_ * sa + e2_ * ca) / 2], -1))
    return np.stack(V, 1)


def sat_gap(Vi, Vj):
    best = -np.inf
    for V in (Vi, Vj):
        for k in range(2):
            e = V[(k + 1) % 4] - V[k]; n = np.array([-e[1], e[0]]); n /= np.linalg.norm(n)
            pi, pj = Vi @ n, Vj @ n
            best = max(best, pj.min() - pi.max(), pi.min() - pj.max())
    return best


def check(X, L):
    V = verts(X)
    cont = min(V[..., 0].min(), V[..., 1].min(), L - V[..., 0].max(), L - V[..., 1].max())
    gmin, worst = np.inf, None
    for i in range(17):
        for j in range(i + 1, 17):
            g = sat_gap(V[i], V[j])
            if g < gmin:
                gmin, worst = g, (i, j)
    return cont, gmin, worst


def solve(X0, L0, frozen=(), maxiter=500, pairs_r=2.3, rel=()):
    V0 = verts(X0); C0 = X0[:, :2]
    pairs = [(i, j) for i in range(17) for j in range(i + 1, 17) if np.linalg.norm(C0[i] - C0[j]) < pairs_r]
    lines = []
    for (i, j) in pairs:
        best = (-np.inf, None, None)
        for V in (V0[i], V0[j]):
            for k in range(2):
                e = V[(k + 1) % 4] - V[k]; n = np.array([-e[1], e[0]]); n /= np.linalg.norm(n)
                for sgn in (1, -1):
                    nn = sgn * n; gap = (V0[j] @ nn).min() - (V0[i] @ nn).max()
                    if gap > best[0]:
                        best = (gap, nn, ((V0[j] @ nn).min() + (V0[i] @ nn).max()) / 2)
        lines.append((math.atan2(best[1][1], best[1][0]), best[2]))
    npair = len(pairs); I = np.array([p[0] for p in pairs]); J = np.array([p[1] for p in pairs])

    def unpack(z):
        return z[:51].reshape(17, 3), z[51], z[52:].reshape(npair, 2)

    def cons(z):
        X, L, ln = unpack(z)
        V = verts(X)
        c1 = np.concatenate([V.ravel(), (L - V).ravel()])
        n = np.stack([np.cos(ln[:, 0]), np.sin(ln[:, 0])], -1)
        pi = np.einsum('pkd,pd->pk', V[I], n); pj = np.einsum('pkd,pd->pk', V[J], n)
        return np.concatenate([c1, (ln[:, 1:2] - pi).ravel(), (pj - ln[:, 1:2]).ravel()])
    z0 = np.concatenate([X0.ravel(), [L0], np.array(lines).ravel()])
    bounds = [(None, None)] * len(z0)
    for q in frozen:
        bounds[3 * q + 2] = (X0[q, 2], X0[q, 2])
    cl = [dict(type='ineq', fun=cons)]
    for (q, ref, dlt) in rel:
        cl.append(dict(type='eq', fun=(lambda z, q=q, ref=ref, dlt=dlt: np.array([z[3 * q + 2] - z[3 * ref + 2] - dlt]))))
    r = minimize(lambda z: z[51], z0, jac=lambda z: np.eye(len(z))[51], bounds=bounds,
                 constraints=cl, method='SLSQP', options=dict(maxiter=maxiter, ftol=1e-14))
    X, L, ln = unpack(r.x)
    return X, L, r


def run(X, L, frozen=(), rounds=4, tag='', rel=()):
    t0 = time.time()
    hist = []
    for it in range(rounds):
        X, L, r = solve(X, L, frozen, rel=rel)
        cont, gmin, worst = check(X, L)
        hist.append(dict(L=float(L), cont=float(cont), gmin=float(gmin), success=bool(r.success)))
        if gmin < -1e-9 or cont < -1e-9:
            L += 1e-4
            continue
        if it >= 1 and abs(hist[-1]['L'] - hist[-2]['L']) < 1e-11:
            break
    cont, gmin, worst = check(X, L)
    feasible = (gmin >= -1e-9 and cont >= -1e-9)
    if feasible and L < U - 1e-9:
        with open(ALERT, 'a') as fh:
            fh.write('# ALERT candidate below U from g4b-l3-cantrell (%s)\nL=%r\nX=%r\ncheck: cont=%g gmin=%g\n' %
                     (tag, float(L), X.tolist(), cont, gmin))
        print("!!! ALERT: feasible L < U - 1e-9 (%s) L=%.12f" % (tag, L), flush=True)
    return X, L, dict(hist=hist, cont=float(cont), gmin=float(gmin), worst=worst, feasible=bool(feasible),
                      secs=time.time() - t0)


def pattern(X):
    a = np.degrees(X[:, 2]) % 90
    return [round(float(v), 3) for v in a]


def classify(X):
    """angle groups (mod 90, tolerance 0.05 deg): sorted list of (angle, count)."""
    a = sorted(pattern(X))
    groups = []
    for v in a:
        v2 = 0.0 if v > 89.95 else v
        if groups and abs(groups[-1][0] - v2) < 0.05:
            groups[-1][1] += 1
        else:
            groups.append([v2, 1])
    return [(round(g[0], 2), g[1]) for g in groups]


if __name__ == "__main__":
    typ, part = sys.argv[1], sys.argv[2]
    idx = IDX_C if typ == 'C' else IDX_L3
    X0, L0, _ = load_basin(idx)
    t_cpu0 = time.process_time()
    out = open(DIR + '/runs/nlp_%s_%s.jsonl' % (typ, part), 'a')
    rec = lambda d: (out.write(json.dumps(d) + '\n'), out.flush())
    if part == 'base':
        X1, L1, info = run(X0.copy(), L0 + 1e-7, tag='baseline')
        print('baseline %s: L=%.12f L-L0=%+.2e feasible=%s %.1fs' % (typ, L1, L1 - L0, info['feasible'], info['secs']))
    if part == 'A':
        if typ == 'C':
            todo = [(q, dd) for q in (13, 15, 1, 3, 9) for dd in (1.0, -1.0, 3.0, -3.0)] + [(q, dd) for q in (2, 8, 11) for dd in (2.0, -2.0)]
        else:
            todo = [(q, dd) for q in (5, 0, 6, 4, 16, 11) for dd in (1.0, -1.0, 3.0, -3.0)] + [(q, 2.0) for q in (1, 2, 3, 7, 13, 14, 8, 15, 10)]
        if len(sys.argv) > 4:
            todo = todo[int(sys.argv[3]):int(sys.argv[4])]
        for (q, dd) in todo:
            X = X0.copy(); X[q, 2] += dd * D2R
            X1, L1, info = run(X, L0 + 0.02, frozen=(q,), tag='%s frozen %d %+g' % (typ, q, dd))
            d = dict(test='frozen', typ=typ, square=q, delta_deg=dd, L=float(L1), L_minus_L0=float(L1 - L0), L_minus_U=float(L1 - U),
                     feasible=info['feasible'], gmin=info['gmin'], cont=info['cont'], secs=info['secs'], groups=classify(X1))
            rec(d)
            print("%s frozen sq %2d %+5.2f deg: L=%.10f L-L0=%+.3e L-U=%+.3e feas=%s groups=%s (%.0fs)" %
                  (typ, q, dd, L1, L1 - L0, L1 - U, info['feasible'], classify(X1), info['secs']), flush=True)
    if part == 'C':
        if typ == 'C':
            todo = [(15, 13, dd) for dd in (0.5, -0.5, 1.5, -1.5)] + [(16, 14, dd) for dd in (0.5, -0.5)] + [(8, 2, dd) for dd in (1.0, -1.0)]
        else:
            todo = [(q, ref, dd) for (q, ref) in ((0, 6), (2, 3), (7, 1)) for dd in (0.5, -0.5)]
        if len(sys.argv) > 4:
            todo = todo[int(sys.argv[3]):int(sys.argv[4])]
        for (q, ref, dd) in todo:
            X = X0.copy(); X[q, 2] += dd * D2R
            X1, L1, info = run(X, L0 + 0.02, rel=((q, ref, X0[q, 2] - X0[ref, 2] + dd * D2R),), tag='%s rel %d %+g' % (typ, q, dd))
            d = dict(test='relative', typ=typ, square=q, ref=ref, delta_deg=dd, L=float(L1), L_minus_L0=float(L1 - L0), L_minus_U=float(L1 - U),
                     feasible=info['feasible'], gmin=info['gmin'], cont=info['cont'], secs=info['secs'], groups=classify(X1))
            rec(d)
            print("%s relative sq %2d (ref %d) %+5.2f deg: L=%.10f L-L0=%+.3e L-U=%+.3e feas=%s (%.0fs)" %
                  (typ, q, ref, dd, L1, L1 - L0, L1 - U, info['feasible'], info['secs']), flush=True)
    if part == 'B':
        starts = []
        if typ == 'C':
            X = X0.copy(); X[1, 2] = 25 * D2R; starts.append(('1_rot25', X))
            X = X0.copy(); X[1, 1] -= 0.25; X[1, 2] = 45 * D2R; starts.append(('1_rot45_down', X))
            X = X0.copy(); X[13, 0] -= 0.3; starts.append(('13_offwall', X))
            X = X0.copy(); X[3, 1] -= 0.3; X[3, 2] = 20 * D2R; starts.append(('3_rot20', X))
            X = X0.copy(); X[15, 2] = 0.0; starts.append(('15_axis', X))
            X = X0.copy(); X[13, 2] = 0.0; starts.append(('13_axis', X))
            X = X0.copy(); X[15, 2] = 45 * D2R; starts.append(('15_45', X))
            X = X0.copy(); X[2, 2] = 0.0; starts.append(('2_axis', X))
            X = X0.copy(); X[2, 2] = 0.0; X[7, 2] = 0.0; X[8, 2] = 0.0; starts.append(('45grp_axis', X))
            X = X0.copy(); X[13, 2] = X0[14, 2]; X[15, 2] = X0[16, 2]; starts.append(('right_mirrored', X))
            X = X0.copy(); X[9, 1] += 0.0; X[3, 0] -= 0.4; starts.append(('3_offwall', X))
            X = X0.copy(); X[11, 2] = 30 * D2R; starts.append(('11_rot30', X))
        else:
            X = X0.copy(); X[5, 2] = 0.0; starts.append(('5_axis', X))
            X = X0.copy(); X[5, 2] = X0[1, 2]; starts.append(('5_blockangle', X))
            X = X0.copy(); X[16, 2] = 25 * D2R; starts.append(('16_rot25', X))
            X = X0.copy(); X[11, 2] = 25 * D2R; starts.append(('11_rot25', X))
            X = X0.copy(); X[13, 2] = X0[1, 2]; starts.append(('13_blockangle', X))
            X = X0.copy(); X[4, 2] = 0.0; starts.append(('4_axis', X))
            X = X0.copy(); X[2, 2] = 0.0; starts.append(('2_axis', X))
            X = X0.copy(); X[3, 2] = 0.0; starts.append(('3_axis', X))
            X = X0.copy(); X[7, 2] = 0.0; starts.append(('7_axis', X))
            X = X0.copy(); X[14, 2] = X0[1, 2]; starts.append(('14_blockangle', X))
            X = X0.copy(); X[16, 0] += 0.3; starts.append(('16_offwall', X))
            X = X0.copy(); X[11, 1] += 0.3; starts.append(('11_offfloor', X))
            X = X0.copy(); X[5, 0] -= 0.15; X[5, 1] -= 0.15; X[5, 2] += 10 * D2R; starts.append(('5_shift_rot10', X))
        if len(sys.argv) > 4:
            starts = starts[int(sys.argv[3]):int(sys.argv[4])]
        for (name, X) in starts:
            X1, L1, info = run(X, L0 + 0.08, tag='%s typeviol %s' % (typ, name), rounds=5)
            d = dict(test='typeviol', typ=typ, start=name, L=float(L1), L_minus_L0=float(L1 - L0), L_minus_U=float(L1 - U),
                     feasible=info['feasible'], gmin=info['gmin'], cont=info['cont'], secs=info['secs'], groups=classify(X1), X=X1.tolist())
            rec(d)
            print("%s start %-16s: L=%.10f L-L0=%+.3e L-U=%+.3e feas=%s groups=%s (%.0fs)" %
                  (typ, name, L1, L1 - L0, L1 - U, info['feasible'], classify(X1), info['secs']), flush=True)
    print("cpu %.1f s" % (time.process_time() - t_cpu0))
