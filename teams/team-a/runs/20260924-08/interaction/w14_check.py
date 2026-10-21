"""w14_check.py -- own exact recomputation of the W14 bounds and the live components of X4 = {c_g >= 4} for a
constant hole set (C14X section 1-2: Fix, W1 wall insets iota, W2 chains sigma0 = 1 - d/64 along rows and
columns, longest paths), used to confirm the typing box of tp_point.py / tp_general.py.

Usage: /opt/homebrew/bin/python3 w14_check.py   -> prints components and W14 CHECK PASS
"""
from fractions import Fraction as Fr

V = Fr(11689, 2500)
S = Fr(3937, 4000)
D = V - 4 * S
IOTA = (1 - S) / 2
SIG0 = 1 - D / 64


def w14(holes):
    occ = [(k, l) for k in range(4) for l in range(4) if (k, l) not in holes]
    P = {}
    Q = {}
    for (k, l) in occ:
        P[(k, l)] = [max(k * S, IOTA), min(k * S + D, V - S - IOTA)]
        Q[(k, l)] = [max(l * S, IOTA), min(l * S + D, V - S - IOTA)]
    changed = True
    while changed:                       # Bellman-Ford on the difference constraints
        changed = False
        for (k, l) in occ:
            for (k2, l2) in occ:
                if l2 == l and k2 > k:       # same row, (k2,l) right of (k,l): p2 - p >= sigma0
                    lo = P[(k, l)][0] + SIG0
                    if lo > P[(k2, l2)][0]:
                        P[(k2, l2)][0] = lo
                        changed = True
                    hi = P[(k2, l2)][1] - SIG0
                    if hi < P[(k, l)][1]:
                        P[(k, l)][1] = hi
                        changed = True
                if k2 == k and l2 > l:       # same column: q2 - q >= sigma0
                    lo = Q[(k, l)][0] + SIG0
                    if lo > Q[(k2, l2)][0]:
                        Q[(k2, l2)][0] = lo
                        changed = True
                    hi = Q[(k2, l2)][1] - SIG0
                    if hi < Q[(k, l)][1]:
                        Q[(k, l)][1] = hi
                        changed = True
    return occ, P, Q


def components(occ, B):
    """Components of [0,V] minus X4 where X4 = {x : #cells with B^+ < x < B^- + s >= 4} (B = P or Q)."""
    ev = sorted(set([Fr(0), V] + [B[c][1] for c in occ] + [B[c][0] + S for c in occ]))
    comps = []
    cur = None
    for i in range(len(ev) - 1):
        a, b = ev[i], ev[i + 1]
        mid = (a + b) / 2
        cnt = sum(1 for c in occ if B[c][1] < mid < B[c][0] + S)
        if cnt >= 4:
            if cur is not None:
                comps.append(cur)
                cur = None
        else:
            cur = (cur[0], b) if cur is not None else (a, b)
    if cur is not None:
        comps.append(cur)
    return comps


def main():
    ok = True
    occ, P, Q = w14({(0, 1), (1, 2)})
    cx = components(occ, P)
    cy = components(occ, Q)
    print("si 12 x-components:", [(str(a), str(b)) for a, b in cx])
    print("si 12 y-components:", [(str(a), str(b)) for a, b in cy])
    ok &= (Fr(0), Fr(172481, 64000)) in cx
    ok &= (Fr(7937, 8000), Fr(147339, 40000)) in cy
    occ, P, Q = w14({(1, 1), (2, 2)})
    cx = components(occ, P)
    print("si 20 x-components:", [(str(a), str(b)) for a, b in cx])
    ok &= (Fr(7937, 8000), 2 * S + D) in cx or any(a <= Fr(7937, 8000) and b >= 2 * S + D for a, b in cx)
    print("W14 CHECK PASS" if ok else "W14 CHECK FAIL")


if __name__ == "__main__":
    main()
