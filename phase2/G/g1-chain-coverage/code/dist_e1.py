"""delta(P) of LOCAL-E1 (A/LOCAL_E1_ASSEMBLED.md): min over g in D4 and injective labellings of the core
C = {0,1,3,5,6,7,8,10,11,12,14,15,16} of the anchored sup-norm distance of (x, y, theta mod pi/2) from g(E1).
Labelling: nearest-centre assignment per core square (exact whenever it is injective and delta < 1/2, since centres
of disjoint unit squares are >= 1 apart); otherwise delta is reported as 9.  Same for Burns (basin 1 of
basins_all sorted by L, all 17 squares).  FLOAT.  usage: dist_e1.py -> data/dist_e1.npz"""
import sys, math
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/code')
import numpy as np
from chaincov import normalise
from load_data import basins, catalogue
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage'
U = 4.675530093604550951634
CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]


def d4_images(R, L):
    """8 images of reference configuration R (n,3) in [0,L]^2; angles mod pi/2."""
    x, y, t = R[:, 0], R[:, 1], R[:, 2]
    ims = []
    for sx, sy, sw in [(0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0), (0, 0, 1), (1, 0, 1), (0, 1, 1), (1, 1, 1)]:
        X = L - x if sx else x
        Y = L - y if sy else y
        T = t.copy()
        det = (-1) ** (sx + sy + sw)
        if sw:
            X, Y = Y, X
        T = (T if det > 0 else -T) % (math.pi / 2)
        ims.append(np.stack([X, Y, T], 1))
    return ims


def delta_batch(Xs, R, L_ref, core):
    """Xs (N,17,3) normalised packings; returns delta (N,)."""
    ims = d4_images(R[core], L_ref)
    N = len(Xs)
    best = np.full(N, 9.0)
    th = Xs[:, :, 2] % (math.pi / 2)
    for G in ims:
        dx = Xs[:, None, :, 0] - G[None, :, None, 0]         # (N, ncore, 17)
        dy = Xs[:, None, :, 1] - G[None, :, None, 1]
        dc = np.hypot(dx, dy)
        j = np.argmin(dc, axis=2)                            # nearest square for each core square
        inj = np.array([len(set(r)) == len(r) for r in j])
        ii = np.arange(N)[:, None]; kk = np.arange(len(core))[None, :]
        ddx = np.abs(dx[ii, kk, j]); ddy = np.abs(dy[ii, kk, j])
        dt = (th[ii, j] - G[None, :, 2]) % (math.pi / 2)
        dt = np.minimum(dt, math.pi / 2 - dt)
        d = np.maximum(np.maximum(ddx, ddy), dt).max(1)
        d = np.where(inj, d, 9.0)
        best = np.minimum(best, d)
    return best


def main():
    E1 = np.load(DIR + '/data/e1_float.npy')
    E1, _ = normalise(E1)
    B = sorted(basins(), key=lambda e: e['L'])
    Bu, LBu = normalise(B[1]['sq'])
    d = np.load(DIR + '/data/paths.npz')
    Xs = np.array([normalise(x)[0] for x in d['X']])
    out = dict(paths_e1=delta_batch(Xs, E1, U, CORE), paths_burns=delta_batch(Xs, Bu, LBu, list(range(17))))
    C = catalogue(); Xc = np.array([normalise(c['sq'])[0] for c in C])
    out['cat_e1'] = delta_batch(Xc, E1, U, CORE); out['cat_burns'] = delta_batch(Xc, Bu, LBu, list(range(17)))
    Bs = basins(); Xb = np.array([normalise(b['sq'])[0] for b in Bs])
    out['bas_e1'] = delta_batch(Xb, E1, U, CORE); out['bas_burns'] = delta_batch(Xb, Bu, LBu, list(range(17)))
    np.savez_compressed(DIR + '/data/dist_e1.npz', **out)
    for k, v in out.items():
        print(k, 'n', len(v), '<=0.01: %d' % (v <= 0.01).sum(), '<=0.03: %d' % (v <= 0.03).sum(), '<=0.1: %d' % (v <= 0.1).sum(), 'min %.2e' % v.min())


if __name__ == '__main__':
    main()
