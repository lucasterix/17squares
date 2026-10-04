#!/usr/bin/env python
"""adv_wall_rule.py -- container-aware two-line rules exclude the R_off witnesses (exact).

Scope test for OFFSET.tex Prop. 13(b) / Section 9 (worker dtl-offset-adv).

A CONTAINER-AWARE two-line rule of type theta for [0,L]^2 is (x = t1, chord >= h1;
y = t2, chord >= h2; point p), valid if every square c' + Q_theta CONTAINED IN [0,L]^2 that
satisfies both chord hypotheses has p in its interior. This is sound for packings in
[0,L]^2 (same argument as for the container-free rules of OFFSET Def. 1: a certified point
is interior to the certified square). By the window lemma (W) with plateau thresholds
h = 1/cos a, and containment c'_x, c'_y in [w/2, L - w/2], the admissible centres form the box
  C_eff = ([t1-p, t1+p] cap [w/2, L-w/2]) x ([t2-p, t2+p] cap [w/2, L-w/2]),
and validity <=> the four corners of p - C_eff lie in int Q_theta (convexity).

For each dtl-offset witness this script builds such a rule for the tilted square 5 (which
is within ~3e-4 of the right wall) certifying a point p in the bottom tip of square 5, and
checks that the ordinary container-free concurrent rule (x = p_x, y = p_y, both chords >= 1)
certifies the axis square 16 at the same p. Two squares certified at one point: the witness
violates point-uniqueness for (container-aware) two-line rules. Exact Fractions, stdlib.
Usage: python adv_wall_rule.py
"""
from fractions import Fraction as F
import adv_roff as A

H = F(1, 2)


def run(path, i=5, j=16):
    L, sq, _ = A.load(path)
    qi, qj = sq[i], sq[j]
    C, S = abs(qi['c']), abs(qi['s'])
    Cm, Sm = max(C, S), min(C, S)
    p_ = (Cm - Sm) / 2                      # plateau half-width (axis directions)
    w2 = (Cm + Sm) / 2                      # half of the axis projection width
    h = 1 / Cm                              # plateau chord
    right = L - w2                          # largest admissible centre abscissa
    gap = right - qi['cx']
    assert gap >= 0
    poly = A.square_poly(qi)
    apex = min(poly, key=lambda v: v[1])    # bottom vertex of square i
    depth = (qj['cy'] + H) - apex[1]        # how far the apex of i dips below the top of j
    assert depth > 0, 'apex of square %d is not below the top edge of square %d' % (i, j)
    eta = min(F(12, 1000), depth / 2)
    eps = eta / 6
    m = (apex[0] - qi['cx'], apex[1] - qi['cy'] + eta)
    p = (qi['cx'] + m[0], qi['cy'] + m[1])
    delta = gap + F(1, 100000)
    t1 = right - delta + p_
    t2 = qi['cy'] + eps - p_
    # effective centre box
    xs = (max(t1 - p_, w2), min(t1 + p_, right))
    ys = (max(t2 - p_, w2), min(t2 + p_, right))
    assert xs == (right - delta, right)
    # hypotheses hold for square i (direct exact chords, not via (W))
    lo, hi = A.lohi(poly, (1, 0), t1)
    assert hi - lo >= h, 'vertical chord'
    lo, hi = A.lohi(poly, (0, 1), t2)
    assert hi - lo >= h, 'horizontal chord'
    assert xs[0] <= qi['cx'] <= xs[1] and ys[0] <= qi['cy'] <= ys[1]
    # validity: corners of p - C_eff strictly inside Q_theta (relative to the centre)
    T = dict(cx=F(0), cy=F(0), c=qi['c'], s=qi['s'])
    corners = [(p[0] - x, p[1] - y) for x in xs for y in ys]
    assert all(A.strictly_inside(v, T) for v in corners), 'rule not valid'
    # sanity of (W) at this tilt: chord = h at |r| = p_, < h just outside
    Q0 = A.square_poly(T)
    lo, hi = A.lohi(Q0, (1, 0), p_)
    assert hi - lo == h
    lo, hi = A.lohi(Q0, (1, 0), p_ + F(1, 10 ** 6))
    assert hi - lo < h
    # p is interior to both squares; square j certified by the container-free cross rule
    assert A.strictly_inside(p, qi) and A.strictly_inside(p, qj)
    assert qj['s'] == 0
    for n, t in (((1, 0), p[0]), ((0, 1), p[1])):
        lo, hi = A.lohi(A.square_poly(qj), n, t)
        assert hi - lo >= 1
    # p lies outside int(O_i), int(Z_i), int(D_i): not certified for i by container-free rules
    pc = A.pieces(qi)
    outside = []
    for k, P in pc.items():
        hp = A.halfplanes(P)
        outside.append(any(a * p[0] + b * p[1] >= r for (a, b, r) in hp))
    print(path)
    print('  L =', L, '; square %d: gap to right wall = %s ~ %.3g; apex depth in square %d ~ %.4g'
          % (i, gap, float(gap), j, float(depth)))
    print('  rule for tilt of square %d (cos=%s, sin=%s):' % (i, qi['c'], qi['s']))
    print('    x = t1 = %s ~ %.9f, chord >= %s ~ %.6f' % (t1, float(t1), h, float(h)))
    print('    y = t2 = %s ~ %.9f, chord >= same' % (t2, float(t2)))
    print('    p = (%.9f, %.9f)  [exact rational]' % (float(p[0]), float(p[1])))
    print('  container-aware validity (4 corners strictly inside): True; square %d satisfies it: True' % i)
    print('  square %d certified at p by the cross rule x=p_x, y=p_y, chords >= 1: True' % j)
    print('  p outside int O_%d, int Z_%d, int D_%d:' % (i, i, i), all(outside))
    return True


def main():
    base = '../dtl-offset/'
    for f in ['witness_roff_tight_L467085.json', 'witness_roff_L4671.json',
              'witness_roffA_L46731.json', 'witness_roffA_L4675163.json']:
        run(base + f)
    # negative control: the same construction on the exact packing at V must fail somewhere
    try:
        run('../lp-branch/e1_rational_at_V.json')
        print('NEGATIVE CONTROL FAILED (packing accepted)')
    except AssertionError as e:
        print('negative control (e1_rational_at_V, a packing): construction rejected:', e)
    print('WALL-RULE: all four witnesses violate container-aware two-line point-uniqueness')


if __name__ == '__main__':
    main()
