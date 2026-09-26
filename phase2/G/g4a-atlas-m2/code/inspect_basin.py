"""Inspect one catalogued basin (FLOAT): squares, walls, contacts, max-support full and translational stresses.
usage: inspect_basin.py <L-prefix e.g. 4.6789264> [index among equal levels]
"""
import sys, json, math
sys.dont_write_bytecode = True
import numpy as np
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/code')
from cclib import verts, contact_rows, build_A, e_vec, max_support, normalize, signed_tilt_deg

D = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/data/'


def load_level(pref, which=0):
    B = json.load(open(D + 'basins_all.json'))
    hits = [b for b in B if ('%.7f' % b['L']).startswith(pref)]
    b = hits[which]
    P = np.array(b['sq'], float)
    return P, b['L'], len(hits)


def describe(P, L, tol=1e-7):
    n = len(P)
    V = verts(P)
    out = []
    for i in range(n):
        w = []
        if V[i, :, 0].min() < tol: w.append('L')
        if V[i, :, 0].max() > L - tol: w.append('R')
        if V[i, :, 1].min() < tol: w.append('B')
        if V[i, :, 1].max() > L - tol: w.append('T')
        out.append((i, P[i, 0], P[i, 1], signed_tilt_deg(P[i, 2]), ''.join(w)))
    return out


if __name__ == '__main__':
    pref = sys.argv[1]
    which = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    P, L, nh = load_level(pref, which)
    n = len(P)
    print('L = %.12f  (entries at this level: %d)' % (L, nh))
    for (i, x, y, t, w) in describe(P, L):
        print('sq %2d  x=%.6f y=%.6f  tilt=%9.4f  walls=%s' % (i, x, y, t, w))
    rows = contact_rows(P, L, 1e-7)
    A = build_A(rows, n, 'full'); e = e_vec(n, 'full')
    AT = build_A(rows, n, 'trans'); eT = e_vec(n, 'trans')
    nonvv = np.array([k for k in range(len(rows)) if not rows[k]['vv']], int)
    lam, pos = max_support(A, e, cols=nonvv)
    lamT, posT = max_support(AT, eT, cols=nonvv)
    print('rows %d  (vv %d)' % (len(rows), len(rows) - len(nonvv)))
    for k, r in enumerate(rows):
        d = r['desc']
        s = ('%.5f' % lam[k]) if lam is not None else 'NA'
        sT = ('%.5f' % lamT[k]) if lamT is not None else 'NA'
        if d[0] == 'wall':
            txt = 'wall %2d vtx%d on %s' % (d[1], d[3], d[2])
        else:
            txt = 'pair vtx%d of %2d on face of %2d (normal %.3f deg)' % (d[3], d[1], d[2], math.degrees(math.atan2(r['nrm'][1], r['nrm'][0])))
        print('%3d %-48s full %s%s  trans %s%s  vv=%s' % (k, txt, s, '*' if (pos is not None and pos[k]) else ' ', sT, '*' if (posT is not None and posT[k]) else ' ', r['vv']))
    if pos is not None:
        st = sorted(set(q for k in np.where(pos)[0] for q in rows[k]['sq']))
        print('stressed squares (full):', st, len(st))
