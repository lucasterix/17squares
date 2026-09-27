"""Wall-balanced dual bound (Lemma WB in tex) and its lever-arm loss (FLOAT illustration + numerical sanity check).
B(theta; y) = [ sum_r y_r (1/2 + h(theta_o - theta_q)) + sum_i h(theta_i) |f_i(theta)|_1 ] / S(theta),
f_i = sum_{r: o_r = i} y_r n_r - sum_{r: q_r = i} y_r n_r,  S = sum_i (f_ix^+ + f_iy^+)  (valid for every y >= 0 with S > 0).
(1) sanity: B <= L on random genuine packings with random multipliers on their valid separations (negative control:
    a violated separation row must be able to break the inequality).
(2) transit records: y0 = LP-optimal separation multipliers at the record's angles (full type); compare the slope of
    B(theta0 + t d; y0) with the slope of the exact LP value v(theta0 + t d) along random unit sign directions d.
usage: lever.py <nrec> -> runs/lever.json"""
import sys, os, json, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lpbox import Word, full_type, U, n
from nlp import normalize, lp_fixed, hfun, pair_gaps

ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le7-transit'


def wb_bound(theta, W, y):
    f = np.zeros((n, 2)); num = 0.0
    for (q, o, k), yr in zip(W, y):
        if yr <= 0:
            continue
        a = theta[q] + k * np.pi / 2
        nr = np.array([math.cos(a), math.sin(a)])
        D = theta[o] - theta[q]
        num += yr * (0.5 + 0.5 * (abs(math.cos(D)) + abs(math.sin(D))))
        f[o] += yr * nr; f[q] -= yr * nr
    h = hfun(theta)
    num += float((h * np.abs(f).sum(1)).sum())
    S = float(np.maximum(f, 0).sum())
    return num / S if S > 0 else np.inf


def valid_rows(X, W):
    x, y, t = X[:n], X[n:2 * n], X[2 * n:]
    ok = []
    for (q, o, k) in W:
        a = t[q] + k * np.pi / 2
        D = t[o] - t[q]
        g = math.cos(a) * (x[o] - x[q]) + math.sin(a) * (y[o] - y[q]) - 0.5 - 0.5 * (abs(math.cos(D)) + abs(math.sin(D)))
        ok.append(g >= -1e-12)
    return np.array(ok)


out = {}
rng = np.random.default_rng(5)
# (1) sanity on the catalogue basins + transit records (genuine packings), random multipliers on valid rows
d = np.load(ME + '/data/transit663.npz')
viol = 0; ntest = 0; negc = 0; negc_hit = 0
for k in rng.permutation(len(d['L']))[:60]:
    Xr = d['X'][k]
    X, L = normalize(np.concatenate([Xr[:, 0], Xr[:, 1], Xr[:, 2]]))
    W = [a[:3] for a in full_type(X)]
    V = valid_rows(X, W)
    Wv = [a for a, v in zip(W, V) if v]
    for _ in range(20):
        y = rng.exponential(1.0, len(Wv)) * (rng.random(len(Wv)) < 0.3)
        b = wb_bound(X[2 * n:], Wv, y)
        ntest += 1
        if b > L + 1e-9:
            viol += 1
    # negative control: an INVALID row (reversed normal of a valid near row) with a large multiplier must be able to break it
    near = [a for a, v in zip(W, V) if v]
    if near:
        q, o, kk = near[0]
        bad = [(q, o, (kk + 2) % 4)]
        b = wb_bound(X[2 * n:], bad, [1.0])
        negc += 1
        negc_hit += int(b > L + 1e-9)
out['sanity'] = dict(tests=ntest, violations=viol, negctl=negc, negctl_detected=negc_hit)
print('sanity', out['sanity'])
# (2) slopes on transit records
NR = int(sys.argv[1]) if len(sys.argv) > 1 else 20
rows = []
for k in rng.permutation(len(d['L']))[:NR]:
    Xr = d['X'][k]
    X, L = normalize(np.concatenate([Xr[:, 0], Xr[:, 1], Xr[:, 2]]))
    th = X[2 * n:]
    Wt = [a[:3] for a in full_type(X)]
    v0, ys, yw = lp_fixed(X, Wt)
    Wd = Word(Wt)
    b0 = wb_bound(th, Wt, ys)
    sl_b, sl_v = [], []
    for _ in range(8):
        dd = rng.choice([-1.0, 1.0], n)
        t = 1e-3
        sl_b.append((b0 - wb_bound(th + t * dd, Wt, ys)) / t)
        sl_v.append((v0 - Wd.value(th + t * dd)) / t)
    rows.append(dict(k=int(k), L=L, v0=v0, b0=b0, slope_fixed_dual_med=float(np.median(sl_b)), slope_fixed_dual_max=float(np.max(sl_b)),
                     slope_lp_med=float(np.median(sl_v)), slope_lp_max=float(np.max(sl_v))))
out['slopes'] = rows
sb = [r['slope_fixed_dual_max'] for r in rows]; sv = [r['slope_lp_max'] for r in rows]
out['summary'] = dict(n=len(rows), b0_minus_v0_max=float(max(abs(r['b0'] - r['v0']) for r in rows)),
                      fixed_dual_max_slope_median=float(np.median(sb)), lp_max_slope_median=float(np.median(sv)),
                      fixed_dual_max_slope_q90=float(np.quantile(sb, .9)), lp_max_slope_q90=float(np.quantile(sv, .9)))
print(out['summary'])
json.dump(out, open(ME + '/runs/lever.json', 'w'), indent=1)
