"""Print the level-k certificate tree (C3+k grammar) of a catalogued basin, with every rule used (FLOAT)."""
import sys, os, json, math
import numpy as np
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
B2 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census'
sys.path.insert(0, os.path.join(B2, 'src')); sys.path.insert(0, HERE)
from run_census import load_items
from cclib import normalize, verts, signed_tilt_deg
import turnbudget as TB
from multichain import direction_set

def tree(P, L, B):
    V = verts(P); degs = direction_set(P); K = len(degs)
    D = np.stack([np.cos(np.radians(degs)), np.sin(np.radians(degs))], 1); D[np.abs(D) < 1e-15] = 0.0
    pr = np.einsum('ikx,dx->dik', V, D); a = pr.min(2); b = pr.max(2); w = b - a
    mfac = np.minimum(0, D[:, 0]) + np.minimum(0, D[:, 1]); wfac = np.abs(D[:, 0]) + np.abs(D[:, 1])
    negk = np.array([int(np.argmin(np.abs(((degs - (x + 180.0)) + 180.0) % 360.0 - 180.0))) for x in degs])
    mk, m1, m2, ma, mb, ok = [], [], [], [], [], []
    for k in range(K):
        for k1 in range(K):
            for k2 in range(k1 + 1, K):
                if k in (k1, k2) or k1 == negk[k2]: continue
                M = np.array([D[k1], D[k2]]).T
                if abs(np.linalg.det(M)) < 1e-9: continue
                al, be = np.linalg.solve(M, D[k])
                if al > 1e-9 and be > 1e-9:
                    mk.append(k); m1.append(k1); m2.append(k2); ma.append(al); mb.append(be)
                    ok.append(abs(float(D[k1] @ D[k2])) <= math.cos(math.radians(30.0)) + 1e-12)
    mk = np.array(mk, np.int64); m1 = np.array(m1, np.int64); m2 = np.array(m2, np.int64); ma = np.array(ma); mb = np.array(mb); ok = np.array(ok, np.bool_)
    p0, p1, ptype, parg, pb1, ns = TB._tb_solve(a, w, float(L), mfac, mk, m1, m2, ma, mb, ok, 1e-7, 200, B, 1.0, 1)
    best = (-1, None)
    for k in range(K):
        kn = negk[k]
        for b1 in range(B + 1):
            for b2 in range(B + 1 - b1):
                P0 = p0[b1, k] + w[k] + p0[b2, kn]; P1 = p1[b1, k] + p1[b2, kn]; den = wfac[k] - P1
                for i in range(len(P)):
                    if den[i] > 1e-3 and P0[i] / den[i] > best[0]: best = (P0[i] / den[i], (k, i, b1, b2))
    bd, (k0, i0, b10, b20) = best
    lines = []
    def back(lay, k, i, ind):
        t = ptype[lay, k, i]; pv = p0[lay, k, i] + p1[lay, k, i] * L
        pre = '  ' * ind + 'sq%-2d d=%7.3f pi=%.6f ' % (i, degs[k] % 360, pv)
        if t == 0: lines.append(pre + 'WALL (container base)'); return
        if t == 1:
            j = int(parg[lay, k, i]); gap = a[k, i] - b[k, j]
            lines.append(pre + 'PROP from sq%d (gap %.2e, w_j=%.6f)' % (j, gap, w[k, j])); back(lay, k, j, ind + 1); return
        if t == 4: back(lay - 1, k, i, ind); return
        q = int(parg[lay, k, i]); b1 = int(pb1[lay, k, i]); b2 = lay - b1 - (1 if t == 3 else 0)
        lines.append(pre + '%s TURN d1=%.3f d2=%.3f al=%.4f be=%.4f exterm=%.3e' % ('EXACT' if t == 3 else 'CORNER', degs[m1[q]] % 360, degs[m2[q]] % 360, ma[q], mb[q], 0.5 * (ma[q] * w[m1[q], i] + mb[q] * w[m2[q], i] - w[k, i])))
        back(b1, int(m1[q]), i, ind + 1); back(b2, int(m2[q]), i, ind + 1)
    lines.append('CLOSE at sq%d direction %.3f: bound %.9f  L %.9f slack %.2e' % (i0, degs[k0] % 360, bd, L, L - bd))
    back(b10, k0, i0, 1); back(b20, int(negk[k0]), i0, 1)
    return lines

if __name__ == '__main__':
    ids = sys.argv[1].split(','); B = int(sys.argv[2])
    for it in load_items(4.70):
        if it['id'] in ids:
            P, L, w_, h_ = normalize(np.array(it['P'], float))
            print('=====', it['id'], 'L=%.9f' % L, 'tilts', [round(signed_tilt_deg(t), 3) for t in P[:, 2]])
            for i, (x, y, t) in enumerate(P): print('   sq%-2d x=%.6f y=%.6f tilt=%8.3f' % (i, x, y, signed_tilt_deg(t)))
            for l in tree(P, L, B): print(l)
