"""mychain.py -- INDEPENDENT implementation of the layered-chain bound B_psi(P)
(chain_lemma_v2.tex, Definition 4.1 / Theorem 4.2), written for the adversarial
review rv-chain-forcing.  Deliberately different code path from b1's chainlib.py:

  * support functions from the FOUR VERTICES of each square (no omega formula),
  * link value in the form  min( d.(z_i - z_j), (w_j + w_i)/2 )  (no min(0,g) term),
  * potentials by Bellman-Ford value iteration over the admitted DAG (no sorting),
  * works with float OR with exact Fractions (angles given by a rational parameter
    t = tan(phi/2): cos = (1-t^2)/(1+t^2), sin = 2t/(1+t^2)).

A square is a tuple (x, y, cphi, sphi): centre and (cos phi, sin phi).
The direction u_psi is given as (c, s) = (cos psi, sin psi), psi in [0, pi/2] so c,s >= 0.
"""
from fractions import Fraction

def rat_cs(t):
    """cos, sin of the angle phi with tan(phi/2) = t (t rational -> exact)."""
    t2 = t * t
    return (1 - t2) / (1 + t2), 2 * t / (1 + t2)

def vertices(sq):
    x, y, c, s = sq
    # u = (c, s), v = (-s, c); vertices z + (e1 u + e2 v)/2
    out = []
    for e1 in (1, -1):
        for e2 in (1, -1):
            out.append((x + (e1 * c - e2 * s) / 2, y + (e1 * s + e2 * c) / 2))
    return out

def hi(sq, d):
    return max(d[0] * vx + d[1] * vy for (vx, vy) in vertices(sq))

def lo(sq, d):
    return min(d[0] * vx + d[1] * vy for (vx, vy) in vertices(sq))

def width(sq, d):
    return hi(sq, d) - lo(sq, d)

def contained(sq, L):
    vs = vertices(sq)
    return all(0 <= vx <= L and 0 <= vy <= L for (vx, vy) in vs)

def _potentials(P, d, init, tau, reverse, correct=True):
    """Bellman-Ford longest path.  forward: pot[i] <= d.z_i ; reverse: pot[i] <= (top - d.z_i).
    Admitted pair (j,i) [forward]: lo_i - hi_j >= -tau  (j is d-below i).
    Link value: min( d.(z_i - z_j), (w_i + w_j)/2 )  == (w_i+w_j)/2 + min(0, gap).
    With correct=False the link value is (w_i+w_j)/2 regardless (NEGATIVE CONTROL, invalid)."""
    n = len(P)
    proj = [d[0] * sq[0] + d[1] * sq[1] for sq in P]
    H = [hi(sq, d) for sq in P]
    Lo = [lo(sq, d) for sq in P]
    W = [H[i] - Lo[i] for i in range(n)]
    links = []
    for j in range(n):
        for i in range(n):
            if i == j:
                continue
            if not reverse:
                gap = Lo[i] - H[j]          # j below i
                dz = proj[i] - proj[j]
            else:
                gap = Lo[j] - H[i]          # i below j  (measured from the top)
                dz = proj[j] - proj[i]
            if gap >= -tau:
                lam = (W[i] + W[j]) / 2 if not correct else min(dz, (W[i] + W[j]) / 2)
                links.append((j, i, lam))
    pot = list(init)
    for _round in range(n + 1):
        changed = False
        for (j, i, lam) in links:
            cand = pot[j] + lam
            if cand > pot[i]:
                pot[i] = cand
                changed = True
        if not changed:
            break
    else:
        raise RuntimeError("potentials did not converge: admitted graph has a cycle (tau >= 1?)")
    return pot

def chain_bound(P, L, c, s, tau=0, correct=True, bent=True):
    """returns (B, maxi) with B = max_i (p_i + p'_i) -- a lower bound on L*(c+s) (Theorem 4.2).
    bent=False replaces the bent initial term by the (weaker) container-only term (control)."""
    n = len(P)
    e1 = (1, 0); e2 = (0, 1); u = (c, s)
    halfx = [width(sq, e1) / 2 for sq in P]
    halfy = [width(sq, e2) / 2 for sq in P]
    a = _potentials(P, e1, halfx, tau, False, correct)
    b = _potentials(P, e2, halfy, tau, False, correct)
    a2 = _potentials(P, e1, halfx, tau, True, correct)
    b2 = _potentials(P, e2, halfy, tau, True, correct)
    halfu = [width(sq, u) / 2 for sq in P]
    if bent:
        init_lo = [max(c * a[i] + s * b[i], halfu[i]) for i in range(n)]
        init_hi = [max(c * a2[i] + s * b2[i], halfu[i]) for i in range(n)]
    else:
        init_lo = list(halfu); init_hi = list(halfu)
    p = _potentials(P, u, init_lo, tau, False, correct)
    p2 = _potentials(P, u, init_hi, tau, True, correct)
    tot = [p[i] + p2[i] for i in range(n)]
    m = max(range(n), key=lambda i: tot[i])
    return tot[m], m

def reflect(P, L):
    """global reflection x -> L - x, phi -> -phi (sin -> -sin)."""
    return [(L - x, y, c, -s) for (x, y, c, s) in P]
