"""xa_w14.py -- auditor's own exact recomputation of the accepted C14-FOUND data for a CONSTANT hole set H:
Fix ranges, W1 wall insets, W2 row/column chains (sigma0 = 1 - d/64) in the closed form of C14X s.1
(prefix maxima / suffix minima over the present columns of a row), the guaranteed coverage count c_g,
the closed components of [0,V] minus X4 = {c_g >= 4}, and the typing box of a T square of a given
f = w - gamma (w^2 - 1) in a given (component, sub-label) cell (C14X B1-B3).  Own code, Fractions only.

Usage: /opt/homebrew/bin/python3 xa_w14.py  -> prints components for si 12 and si 20 and XA W14 PASS
"""
from fractions import Fraction as Fr

from xa_geom import V, S, D, IOTA, SIG0, GAM


def occupied(H):
    return [(k, l) for k in range(4) for l in range(4) if (k, l) not in H]


def w14_bounds(H):
    """Return dicts P[(k,l)] = (P-, P+) and Q[(k,l)] = (Q-, Q+) (core lower-left corner bounds)."""
    occ = occupied(H)
    lo = lambda k: max(k * S, IOTA)
    hi = lambda k: min(k * S + D, V - S - IOTA)
    P, Q = {}, {}
    for l in range(4):
        cols = sorted(k for (k, ll) in occ if ll == l)
        for j, kj in enumerate(cols):
            pm = max(lo(cols[i]) + (j - i) * SIG0 for i in range(0, j + 1))
            pp = min(hi(cols[i]) - (i - j) * SIG0 for i in range(j, len(cols)))
            P[(kj, l)] = (pm, pp)
    for k in range(4):
        rows = sorted(l for (kk, l) in occ if kk == k)
        for j, lj in enumerate(rows):
            qm = max(lo(rows[i]) + (j - i) * SIG0 for i in range(0, j + 1))
            qp = min(hi(rows[i]) - (i - j) * SIG0 for i in range(j, len(rows)))
            Q[(k, lj)] = (qm, qp)
    for c in occ:
        assert P[c][0] <= P[c][1] and Q[c][0] <= Q[c][1], ("empty W14 range", c)
    return occ, P, Q


def comps(occ, B, live_only=True):
    """Closed components of [0,V] minus X4, X4 = {x : #{c : B+ < x < B- + s} >= 4}; each with the list of
    bands C_k it meets.  By default only LIVE components (length >= sqrt2 - gamma), indexed in order, as in
    the C14X verifier's structure lists (a dead component cannot hold a fat interval, typing lemma)."""
    pts = sorted(set([Fr(0), V] + [B[c][1] for c in occ] + [B[c][0] + S for c in occ]))
    pts = [p for p in pts if 0 <= p <= V]
    # classify open elementary intervals by their midpoint; X4 is open and a union of such intervals
    good = []
    for a, b in zip(pts, pts[1:]):
        mid = (a + b) / 2
        cnt = sum(1 for c in occ if B[c][1] < mid < B[c][0] + S)
        good.append(cnt < 4)
    out = []
    i = 0
    n = len(good)
    while i < n:
        if not good[i]:
            i += 1
            continue
        j = i
        while j + 1 < n and good[j + 1]:
            j += 1
        out.append((pts[i], pts[j + 1]))
        i = j + 1
    res = []
    for (a, b) in out:
        bands = [k for k in range(4) if a < (k + 1) * S and k * S + D < b]
        dead = (b - a + GAM) ** 2 < 2          # length < sqrt2 - gamma: no fat interval fits
        if live_only and dead:
            continue
        res.append((a, b, bands))
    return res


def typing_box(H, f, xcell, ycell):
    """Box of centres allowed by B2/B3 (B1 omitted: it is implied here and dropping it only enlarges
    the box).  xcell = (component index, label) with label a band index string or 'B' or '*'."""
    occ, P, Q = w14_bounds(H)
    out = []
    for (B, (ci, lab)) in ((P, xcell), (Q, ycell)):
        a, b, bands = comps(occ, B)[ci]
        L, R = None, None
        if a > 0:
            L = a + f / 2
        if b < V:
            R = b - f / 2
        if lab != '*':
            assert len(bands) == 2 and bands[1] == bands[0] + 1
            g = (bands[0] + 1) * S
            if lab == str(bands[0]):
                R = min(R, g + D - f / 2) if R is not None else g + D - f / 2
            elif lab == str(bands[1]):
                L = max(L, g + f / 2) if L is not None else g + f / 2
            else:
                raise ValueError(lab)
        out.append((L, R))
    return out


def main():
    ok = True
    for name, H in (("si12", {(0, 1), (1, 2)}), ("si20", {(1, 1), (2, 2)})):
        occ, P, Q = w14_bounds(H)
        cx, cy = comps(occ, P), comps(occ, Q)
        print(name, "x-components:", [(str(a), str(b), bb) for a, b, bb in cx])
        print(name, "y-components:", [(str(a), str(b), bb) for a, b, bb in cy])
        if name == "si12":
            ok &= (cx[0][0], cx[0][1]) == (0, Fr(172481, 64000)) and cx[0][2] == [0, 1]
            ok &= (cy[0][0], cy[0][1]) == (Fr(7937, 8000), Fr(147339, 40000)) and cy[0][2] == [1, 2]
        else:
            ok &= (cx[0][0], cx[0][1]) == (Fr(7937, 8000), Fr(147339, 40000)) and cx[0][2] == [1, 2]
            ok &= (cy[0][0], cy[0][1]) == (Fr(7937, 8000), Fr(147339, 40000)) and cy[0][2] == [1, 2]
    print("XA W14 PASS" if ok else "XA W14 FAIL")


if __name__ == "__main__":
    main()
