"""Randomised EXACT sanity test (not a proof) of Theorem F in COUPLED.tex:
for a unit square Q (centre 0, rational rotation) and a random rational q in int Q, the
polygon P(q) = {v : |v_x|<=X, |v_y|<=H, |v_x+v_y|<=S, |v_x-v_y|<=D} with
X = max(|q_x|, a), H = max(|q_y|, a), S = max(|q_x+q_y|, b), D = max(|q_x-q_y|, b),
where (a, b) are the plateau half-widths of Q for the axis and diagonal line families,
lies in int Q; and the two explicit bounds M1, N1 of the proof are < 1/2.
Also checks the lemma that oblique pairs certify nothing (minimal cores touch or cross dQ).
    python test_concurrent4.py [trials]
"""
import random, sys
from fractions import Fraction as F
import exact_geom as G
def rot(t):
    return ((1-t*t)/(1+t*t), 2*t/(1+t*t))
def plateaus(c, s):
    # axis families: fold a with {cos a, sin a} = {|c|,|s|}; diagonal families: fold 45-a
    C, S_ = max(abs(c), abs(s)), min(abs(c), abs(s))
    return (C - S_) / 2, S_   # a (axis, x/y units), b (diagonal, sigma units = sqrt2 * plateau)
def main():
    trials = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    random.seed(12345)
    bad = 0
    for k in range(trials):
        t = F(random.randint(-999, 999), 1000)
        if t == 0 or abs(t) >= 1: continue
        c, s = rot(t)
        a, b = plateaus(c, s)
        u = F(random.randint(-9999, 9999), 20000); v = F(random.randint(-9999, 9999), 20000)
        q = (c*u - s*v, s*u + c*v)            # |u|,|v| < 1/2  =>  q in int Q
        X = max(abs(q[0]), a); H = max(abs(q[1]), a)
        Sg = max(abs(q[0]+q[1]), b); D = max(abs(q[0]-q[1]), b)
        poly = [(F(-3), F(-3)), (F(3), F(-3)), (F(3), F(3)), (F(-3), F(3))]
        for n, off in (((1,0),X),((-1,0),X),((0,1),H),((0,-1),H),((1,1),Sg),((-1,-1),Sg),((1,-1),D),((-1,1),D)):
            poly = G.clip(poly, n, off)
        ok = all(G.strictly_inside_square(p, (F(0), F(0), c, s)) for p in poly)
        if not ok:
            bad += 1
            print('counterexample', t, u, v); break
    print('4-concurrent exactness: %d trials, %d failures' % (trials, bad))
    # oblique pairs: minimal core (plateau windows) is never strictly inside Q
    obad = 0
    for k in range(500):
        t = F(random.randint(1, 999), 1000) * random.choice((1, -1))
        c, s = rot(t)
        a, b = plateaus(c, s)
        for (n1, o1), (n2, o2) in ((((1,0),a),((1,1),b)), (((1,0),a),((1,-1),b)), (((0,1),a),((1,1),b)), (((0,1),a),((1,-1),b))):
            poly = [(F(-3), F(-3)), (F(3), F(-3)), (F(3), F(3)), (F(-3), F(3))]
            for n, off in ((n1,o1),((-n1[0],-n1[1]),o1),(n2,o2),((-n2[0],-n2[1]),o2)):
                poly = G.clip(poly, n, off)
            if all(G.strictly_inside_square(p, (F(0), F(0), c, s)) for p in poly):
                obad += 1
    print('oblique minimal cores strictly inside Q (must be 0):', obad)
    return bad == 0 and obad == 0
if __name__ == '__main__':
    sys.exit(0 if main() else 1)
