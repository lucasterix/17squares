"""Controls for Lemma WB (FLOAT).  For 30 transit records: y = LP-optimal separation multipliers of the full type at the
record's angles (so B(theta; y) equals the LP value, <= L).  Positive control: B <= L for the record.  Negative control:
shrink all centres by 0.99 about the container centre (angles unchanged -> active separations violated, the lemma's
hypothesis fails); B is unchanged (it depends on the angles only) and must EXCEED the shrunken side L'.
-> runs/lever_negctl.json"""
import sys, os, json, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lpbox import full_type, U, n
from nlp import normalize, lp_fixed, hfun, min_gap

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
    num += float((hfun(theta) * np.abs(f).sum(1)).sum())
    S = float(np.maximum(f, 0).sum())
    return num / S if S > 0 else np.inf


d = np.load(ME + '/data/transit663.npz')
rng = np.random.default_rng(11)
pos_ok = neg_hit = 0; rows = []
for k in rng.permutation(len(d['L']))[:30]:
    Xr = d['X'][k]
    X, L = normalize(np.concatenate([Xr[:, 0], Xr[:, 1], Xr[:, 2]]))
    W = [a[:3] for a in full_type(X)]
    v, ys, yw = lp_fixed(X, W)
    B = wb_bound(X[2 * n:], W, ys)
    pos_ok += int(B <= L + 1e-9)
    Y = X.copy(); c = L / 2
    Y[:n] = c + 0.99 * (X[:n] - c); Y[n:2 * n] = c + 0.99 * (X[n:2 * n] - c)
    Y2, L2 = normalize(Y)
    neg_hit += int(B > L2 + 1e-9)
    rows.append(dict(k=int(k), L=L, B=B, lp=v, L_shrunk=L2, overlap_shrunk=min_gap(Y2)))
out = dict(n=30, positive_B_le_L=pos_ok, negative_B_gt_Lshrunk=neg_hit, rows=rows)
json.dump(out, open(ME + '/runs/lever_negctl.json', 'w'), indent=1)
print(dict(n=30, positive_B_le_L=pos_ok, negative_detected=neg_hit, max_B_minus_lp=max(abs(r['B'] - r['lp']) for r in rows)))
