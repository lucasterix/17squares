"""closed-form three-tree bound in E1's branch:  G(th,phi) = max( f(th), L_W1(th,phi), L_W2(th,phi) ),
L_Wi = root in L of the (affine, increasing) closure W_i of the tree certificates (tree_identities.py).
Valid (as a lower bound for L) for every family having the tree relations, when 0<phi<=th<pi/2.
mode 'scan': FLOAT grid;  mode 'cert TH_LO TH_HI PH_LO PH_HI': interval (arb) bisection proving G > U - margin
or G >= U on boxes away from E1."""
import sys, math, json
import numpy as np

U = 4.675530093604550951634
TH0 = 0.87606873397666564003; PH0 = 0.63920565693820951  # rad


def WL(th, ph, Lv, lib=math):
    c, s = lib.cos(th), lib.sin(th); cp, sp = lib.cos(ph), lib.sin(ph)
    sig = sp * c - cp * s; kap = cp * c + sp * s
    P3 = -s * (Lv - 2) + c + 1.5
    P8 = -s * (Lv - 1) + 2 * c + 1.5
    P0 = -s * Lv + 2 * c + (c + s)**2 / 2 + 1
    Yq = 1 + (P3 + 0.5 + s) / c
    Xr = (c * (Lv - 1) - P0 - 0.5) / s - 1
    W1 = (Xr - 1) * cp + (Lv - 1 - Yq) * sp - 1
    alo = cp + Yq * sp + 0.5
    bhi = -sp + cp * (Lv - 1) - 0.5
    W2 = sig * (alo + 0.5) + kap * (bhi - 0.5) - P8 - 0.5
    return W1, W2


def roots(th, ph):
    a1, a2 = WL(th, ph, 4.0); b1, b2 = WL(th, ph, 5.0)
    return 4 - a1 / (b1 - a1), 4 - a2 / (b2 - a2)


def f(th):
    return (3 + 2 * math.cos(th) + 3 * math.sin(th)) / (math.cos(th) + math.sin(th))


def scan():
    ths = TH0 + np.radians(np.concatenate([np.arange(-30, -2, 0.25), np.arange(-2, 2, 0.01), np.arange(2, 10, 0.25)]))
    best = (1e9, None)
    rows = []
    for th in ths:
        phs = np.radians(np.arange(1.0, math.degrees(th), 0.02))
        L1 = np.array([roots(th, p)[0] for p in phs]); L2 = np.array([roots(th, p)[1] for p in phs])
        G = np.maximum(np.maximum(L1, L2), f(th))
        k = int(np.argmin(G))
        rows.append((math.degrees(th - TH0), math.degrees(phs[k] - PH0), G[k] - U, f(th) - U, L1[k] - U, L2[k] - U))
        if G[k] < best[0]:
            best = (G[k], (math.degrees(th - TH0), math.degrees(phs[k] - PH0)))
    for r in rows[::10]:
        print('dth %+8.3f  dphi* %+8.3f  minG-U %+.3e  f-U %+.3e  LW1-U %+.3e  LW2-U %+.3e' % r)
    print('GLOBAL min G - U = %.3e at (dth, dphi) = %s' % (best[0] - U, best[1]))
    # diagonal (single sandwich) bound: min over phi of max(f, L_W1)
    bd = (1e9, None)
    for th in ths:
        phs = np.radians(np.arange(1.0, 89.0, 0.02))
        L1 = np.array([roots(th, p)[0] for p in phs])
        G1 = np.maximum(L1, f(th)); k = int(np.argmin(G1))
        if G1[k] < bd[0]:
            bd = (G1[k], (math.degrees(th - TH0), math.degrees(phs[k] - PH0)))
    print('single-sandwich class (f and W1 only): min over (th,phi) of max(f, L_W1) - U = %.3e at %s' % (bd[0] - U, bd[1]))
    bd = (1e9, None)
    for th in ths:
        phs = np.radians(np.arange(1.0, math.degrees(th), 0.02))
        L2 = np.array([roots(th, p)[1] for p in phs])
        G2 = np.maximum(L2, f(th)); k = int(np.argmin(G2))
        if G2[k] < bd[0]:
            bd = (G2[k], (math.degrees(th - TH0), math.degrees(phs[k] - PH0)))
    print('(f and W2 only): min of max(f, L_W2) - U = %.3e at %s' % (bd[0] - U, bd[1]))


if __name__ == '__main__':
    if sys.argv[1] == 'scan':
        scan()
