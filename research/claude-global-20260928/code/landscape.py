import pickle, numpy as np, sys
from kopt import scaled_system
from sweep import fast_boxes
L = 4.675530093604551
d = pickle.load(open('kopt_kU.pkl', 'rb'))
osys, orbs = scaled_system(L)
w = d['w']; M = float(osys.cost @ w)
print('M', M)
W = {o: float(w[o]) for o in range(len(w)) if w[o] > 0}
fs = osys.fs
b = 0.4999
h = 0.01
res = []
for thd in np.arange(0, 45.01, 1.0):
    th = np.radians(thd)
    u0, u1, v0, v1, ww = fast_boxes(fs, th, b, W)
    c, s = np.cos(th), np.sin(th)
    corners = np.array([[0, 0], [L, 0], [0, L], [L, L]])
    cu = c * corners[:, 0] + s * corners[:, 1]; cv = -s * corners[:, 0] + c * corners[:, 1]
    umin, vmin = cu.min(), cv.min()
    nu = int(np.ceil((cu.max() - umin) / h)) + 2; nv = int(np.ceil((cv.max() - vmin) / h)) + 2
    D = np.zeros((nu + 1, nv + 1))
    i0 = np.clip(np.floor((u0 - umin) / h - 0.5).astype(int) + 1, 0, nu); i1 = np.clip(np.ceil((u1 - umin) / h - 0.5).astype(int), 0, nu)
    j0 = np.clip(np.floor((v0 - vmin) / h - 0.5).astype(int) + 1, 0, nv); j1 = np.clip(np.ceil((v1 - vmin) / h - 0.5).astype(int), 0, nv)
    np.add.at(D, (i0, j0), ww); np.add.at(D, (i1, j0), -ww); np.add.at(D, (i0, j1), -ww); np.add.at(D, (i1, j1), ww)
    Q = D.cumsum(0).cumsum(1)[:nu, :nv]
    ii = np.arange(nu); jj = np.arange(nv)
    CU, CV = np.meshgrid(umin + (ii + 0.5) * h, vmin + (jj + 0.5) * h, indexing='ij')
    X = c * CU - s * CV; Y = s * CU + c * CV
    r = 0.5 * (c + s)
    legal = (X >= r) & (X <= L - r) & (Y >= r) & (Y <= L - r)
    q = Q[legal]
    res.append((thd, q.min(), np.mean(q <= 1.1), np.mean(q <= 1 + (M - 17)), np.mean(q <= 1.25), np.median(q)))
print('theta  min   frac<=1.1  frac<=1+g  frac<=1.25  median')
for r_ in res[::3]:
    print('%5.1f %6.3f %8.3f %8.3f %8.3f %7.3f' % r_)
allq = np.array([r_[2] for r_ in res]).mean()
print('avg frac<=1.1', allq, 'avg frac <= 1+g', np.array([r_[3] for r_ in res]).mean())
