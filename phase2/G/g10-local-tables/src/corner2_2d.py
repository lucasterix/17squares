"""
CORNER2 via exact position elimination (primary code path, arb).  2-D B&B over the two angles only.

Statement CORNER2(R): two closed unit squares with disjoint interiors in the closed quadrant [0,inf)^2
satisfy max(dist(0,Q1), dist(0,Q2)) >= R.

Reduction (Lemma SUPP, human proof in tex): for angles t1, t2 in [0, pi/2) put
  S_k = { centres c : Q(c,t_k) in quadrant, dist(0,Q(c,t_k)) <= R }   (compact convex),
  O   = { Delta : |n.Delta| < H(t1-t2) for n in {u1,v1,u2,v2} }       (open octagon; SAT),
CORNER2(R) holds at (t1,t2) iff S_2 - S_1 subset O iff for all 8 signed axes m:
        h_{S_2}(m) + h_{S_1}(-m) < H(t1 - t2).
In gap coordinates c = (w/2 + a, w/2 + b), w = cos t + sin t:
  G = {(a,b) >= 0 : dist((a,b), seg) <= R},  seg = [A0, B0], A0 = (0,-cos t), B0 = (-sin t, 0),
  h_S(m) = (m_x + m_y) w/2 + h_G(m),  h_G(m) = max of
    (i)   R + max(m.A0, m.B0)            if the maximiser A0 + R m or B0 + R m can lie in the quadrant,
    (ii)  m_y * beta_plus  (m_y > 0), else 0     [edge a = 0],
    (iii) m_x * alpha_plus (m_x > 0), else 0     [edge b = 0],
  beta_plus  = R/s - c if tan t >= R else sqrt(R^2 - s^2),
  alpha_plus = R/c - s if cot t >= R else sqrt(R^2 - c^2)      (c = cos t, s = sin t).
Box test: all 8 upper bounds < lower bound of H  -> box closed.  Swap symmetry: t1 <= t2.
"""
import sys
import json
import time
import hashlib
from fractions import Fraction as F
from flint import arb, fmpq, ctx

ctx.prec = 120
T = F(355, 226)   # > pi/2


def A(lo, hi):
    lo, hi = F(lo), F(hi)
    mid = (lo + hi) / 2
    rad = (hi - lo) / 2
    m = fmpq(mid.numerator, mid.denominator)
    return arb(m, fmpq(rad.numerator, rad.denominator)) if rad else arb(m)


def amax(*xs):
    """arb enclosing max of the enclosed values (upper bound is what matters)"""
    lo = max(x.lower() for x in xs)
    hi = max(x.upper() for x in xs)
    return arb.union(arb(lo), arb(hi)) if False else _hull(lo, hi)


def _hull(lo, hi):
    lo = arb(lo); hi = arb(hi)
    mid = (lo + hi) / 2
    rad = (hi - lo) / 2
    return arb(mid.mid(), (rad + mid.rad()).upper())


def edge_plus(Rr, s, c):
    """upper enclosure of beta_plus (argument order (s,c)); alpha_plus = edge_plus(R, c, s)"""
    tn_lo_ok = None
    # case test on tan = s/c vs R using  s - R c
    d = s - Rr * c
    cands = []
    if not (d.upper() < 0):          # tan t >= R possible
        if s.lower() > 0:
            cands.append(Rr / s - c)
        else:
            cands.append(arb(10 ** 6))   # unbounded -> useless bound
    if not (d.lower() > 0):          # tan t <= R possible
        q = Rr * Rr - s * s
        if q.upper() < 0:
            pass
        else:
            ql = q.lower()
            q2 = _hull(max(ql, 0), q.upper())
            cands.append(q2.sqrt())
    return max(x.upper() for x in cands)


def hG_upper(Rr, t, mx, my):
    """upper bound of h_G(m) for G(t), m = (mx, my) arbs"""
    c, s = t.cos(), t.sin()
    ubs = []
    # (i) unconstrained stadium maximiser, if it may lie in the quadrant
    mA = -my * c           # m.A0
    mB = -mx * s           # m.B0
    possA = (not (mA.upper() < mB.lower())) and (not (mx.upper() < 0)) and (not ((Rr * my - c).upper() < 0))
    possB = (not (mB.upper() < mA.lower())) and (not ((Rr * mx - s).upper() < 0)) and (not (my.upper() < 0))
    if possA or possB:
        ubs.append((Rr + _hull(min(mA.lower(), mB.lower()), max(mA.upper(), mB.upper()))).upper())
    # (ii) edge a = 0
    if my.upper() > 0:
        bp = edge_plus(Rr, s, c)
        ubs.append((_hull(0, my.upper()) * arb(bp)).upper())
    else:
        ubs.append(arb(0).upper())
    # (iii) edge b = 0
    if mx.upper() > 0:
        ap = edge_plus(Rr, c, s)
        ubs.append((_hull(0, mx.upper()) * arb(ap)).upper())
    else:
        ubs.append(arb(0).upper())
    return max(ubs)


def box_closed(Rr, T1, T2):
    c1, s1 = T1.cos(), T1.sin()
    c2, s2 = T2.cos(), T2.sin()
    w1, w2 = c1 + s1, c2 + s2
    d = T1 - T2
    Hl = ((1 + abs(d.cos()) + abs(d.sin())) / 2).lower()
    for (nx, ny) in ((c1, s1), (-s1, c1), (c2, s2), (-s2, c2)):
        for sg in (1, -1):
            mx, my = sg * nx, sg * ny
            # h_{S2}(m) + h_{S1}(-m)
            h2 = ((mx + my) * w2 / 2).upper()
            g2 = hG_upper(Rr, T2, mx, my)
            h1 = ((-mx - my) * w1 / 2).upper()
            g1 = hG_upper(Rr, T1, -mx, -my)
            tot = arb(h2) + arb(g2) + arb(h1) + arb(g1)
            if not (tot.upper() < Hl):
                return False
    return True


def run(R, out=None, minw=F(1, 10 ** 12), log_every=10 ** 6):
    R = F(R)
    Rr = arb(fmpq(R.numerator, R.denominator))
    stack = [((F(0), T), (F(0), T))]
    recs = []
    t0 = time.time()
    cnt = {'C': 0, 'Y': 0}
    fail = None
    while stack:
        b1, b2 = stack.pop()
        if b1[0] > b2[1]:
            recs.append('Y'); cnt['Y'] += 1; continue
        if box_closed(Rr, A(*b1), A(*b2)):
            recs.append('C'); cnt['C'] += 1; continue
        w1, w2 = b1[1] - b1[0], b2[1] - b2[0]
        if max(w1, w2) < minw:
            fail = [[str(b1[0]), str(b1[1])], [str(b2[0]), str(b2[1])]]
            break
        if w1 >= w2:
            m = (b1[0] + b1[1]) / 2
            recs.append('0')
            stack.append(((m, b1[1]), b2)); stack.append(((b1[0], m), b2))
        else:
            m = (b2[0] + b2[1]) / 2
            recs.append('1')
            stack.append((b1, (m, b2[1]))); stack.append((b1, (b2[0], m)))
        if len(recs) % log_every == 0:
            print('recs', len(recs), cnt, round(time.time() - t0, 1), flush=True)
    res = {'R': str(R), 'T': str(T), 'nrecs': len(recs), 'counts': cnt, 'time': time.time() - t0,
           'complete': fail is None, 'fail_box': fail}
    if out and fail is None:
        enc = ''.join(recs)
        open(out, 'w').write(enc)
        res['tree_file'] = out
        res['tree_sha256'] = hashlib.sha256(enc.encode()).hexdigest()
    return res


if __name__ == '__main__':
    res = run(F(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else None)
    print(json.dumps(res))
