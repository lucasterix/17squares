import sys, time, json
import numpy as np
sys.dont_write_bytecode = True
import search as S
delta = float(sys.argv[1]); umin = float(sys.argv[2]); maxl = int(sys.argv[3])
rlo, rhi = S.root(delta, float(sys.argv[4]), float(sys.argv[5])); span = rhi - rlo
A = np.zeros((1, 9), np.int64); B = np.full((1, 9), 1 << S.KMAX, np.int64)
nleaf = 0; codes = {}
while len(A) and nleaf + len(A) < maxl:
    take = min(200000, len(A)); a, b = A[-take:], B[-take:]; A, B = A[:-take], B[:-take]
    lo = rlo + a * (span / (1 << S.KMAX)); hi = rlo + b * (span / (1 << S.KMAX))
    code = S.classify(lo, hi, delta, umin)
    dec = code > 0; nleaf += dec.sum()
    for k, v in zip(*np.unique(code[dec], return_counts=True)): codes[int(k)] = codes.get(int(k), 0) + int(v)
    ua, ub = a[~dec], b[~dec]
    if len(ua):
        wid = (hi - lo)[~dec] * S.WEIGHTS; dim = np.argmax(wid, 1); ii = np.arange(len(ua))
        mid = (ua[ii, dim] + ub[ii, dim]) // 2
        a1, b1 = ua.copy(), ub.copy(); b1[ii, dim] = mid; a2, b2 = ua.copy(), ub.copy(); a2[ii, dim] = mid
        A = np.vstack([A, a1, a2]); B = np.vstack([B, b1, b2])
print("leaves", nleaf, codes, "queue", len(A))
lo = rlo + A * (span / (1 << S.KMAX)); hi = rlo + B * (span / (1 << S.KMAX))
w = hi - lo
print("median widths per dim", np.round(np.median(w, 0), 5))
print("min widths", np.round(w.min(0), 6))
cen = (lo + hi) / 2; rad = w / 2
c8 = S.E1[8] + cen[:, 0:3]; r8 = rad[:, 0:3]; c16 = S.E1[16] + cen[:, 3:6]; r16 = rad[:, 3:6]; cQ = cen[:, 6:9]; rQ = rad[:, 6:9]
hl, fa, ba, pa = S.quantities(c8, r8, c16, r16, cQ, rQ)
print("h_lo quantiles", np.round(np.quantile(hl, [0, .1, .5, .9, 1]), 4))
print("phi_abs quantiles deg", np.round(np.degrees(np.quantile(pa, [0, .1, .5, .9, 1])), 2))
print("beta_abs quantiles", np.round(np.quantile(ba, [0, .1, .5, .9, 1]), 4))
phic = np.degrees(cQ[:, 2] - c8[:, 2])
print("phi centre hist", np.histogram(phic, bins=[-50, -20, -10, -5, -2, 0, 2, 5, 10, 20, 50])[0])
uB = S.UB; nB = np.array([uB[1], -uB[0]])
u = (cQ[:, :2] - S.E1[8, :2]) @ uB; n = (cQ[:, :2] - S.E1[8, :2]) @ nB
print("u quantiles", np.round(np.quantile(u, [0, .1, .5, .9, 1]), 4), "n quantiles", np.round(np.quantile(n, [0, .1, .5, .9, 1]), 4))
np.savez_compressed("../data/queue_dump.npz", lo=lo, hi=hi)
