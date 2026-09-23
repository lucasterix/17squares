"""Auditor's own controls (exact Fractions unless stated).  Does not import producer code.
 (1) E1 at L=U (archive/legacy_workspace/candidate_data.json, 60-digit decimals read as exact
     rationals; the polygons are the rational approximations, so this part is a numerical control).
 (2) Team B's exact rational E1 at L=V (git show 49d4f23:...e1_rational_at_V.json): exact container,
     exact pairwise interior-disjointness (separating axis), N = #tilts <= 1/64, every near-axis core
     meets G in exactly h^2, and BGA: sum_{tilted} area(T cap G) <= (16-N) h^2.
 (3) Symmetry invariances used by every certificate: for random rational centres and Pythagorean
     orientations, area(T cap G_per) is exactly invariant under z -> z+(s,0), z -> rho z =(d-y,x),
     and (mirror) (z, (c,sn)) -> ((d-x,y), (c,-sn)).
usage: python3 xa_controls.py   (expects to run from its own directory; git at the path below)"""
import json, subprocess, random
from fractions import Fraction as Fr
import xa_kernel as K

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
ROOT = '../../../../..'

def sq_poly(x, y, c, s):
    return [(x + u * c - v * s, y + u * s + v * c) for u, v in
            ((Fr(1, 2), Fr(1, 2)), (Fr(-1, 2), Fr(1, 2)), (Fr(-1, 2), Fr(-1, 2)), (Fr(1, 2), Fr(-1, 2)))]

def separated(P, Q):
    for A in (P, Q):
        n = len(A)
        for i in range(n):
            (ax, ay), (bx, by) = A[i], A[(i + 1) % n]
            nx, ny = by - ay, ax - bx
            p = [nx * x + ny * y for x, y in P]; q = [nx * x + ny * y for x, y in Q]
            if max(p) <= min(q) or max(q) <= min(p):
                return True
    return False

# tan(1/64) upper bound via own trig
(_, s64h), (c64l, _) = K._sin_cos(Fr(1, 64))
TAN164_HI = s64h / c64l
(s64l, _), (_, c64h) = K._sin_cos(Fr(1, 64))
TAN164_LO = s64l / c64h

def utan(c, s):
    a, b = abs(c), abs(s)
    return min(a, b) / max(a, b)

def bga_check(sqs, L, label, exact=True):
    P = [sq_poly(*q) for q in sqs]
    cont = all(0 <= x <= L and 0 <= y <= L for Pl in P for x, y in Pl)
    disj = all(separated(P[i], P[j]) for i in range(len(P)) for j in range(i + 1, len(P)))
    near = []; tilted = []
    for q, Pl in zip(sqs, P):
        t = utan(q[2], q[3])
        if t < TAN164_LO: near.append((q, Pl))
        elif t > TAN164_HI: tilted.append((q, Pl))
        else: raise RuntimeError('tilt too close to 1/64')
    N = len(near)
    core_ok = True
    for q, Pl in near:
        x, y = q[0], q[1]
        core = [(x - K.S / 2, y - K.S / 2), (x + K.S / 2, y - K.S / 2), (x + K.S / 2, y + K.S / 2), (x - K.S / 2, y + K.S / 2)]
        a = sum(K.box_areas(core).values(), Fr(0))
        core_ok &= (a == K.H2) and all(0 <= px <= L and 0 <= py <= L for px, py in core)
    tot = sum((sum(K.box_areas(Pl).values(), Fr(0)) for q, Pl in tilted), Fr(0))
    cap = (16 - N) * K.H2
    print(f'{label}: container {cont} disjoint {disj} N={N} tilted={len(tilted)} cores_meet_G_in_h2 {core_ok} '
          f'sum_area={float(tot):.6f} cap=(16-N)h^2={float(cap):.6f} BGA_holds {tot <= cap}')
    return cont and disj and core_ok and tot <= cap

def main():
    ok = True
    d = json.load(open(ROOT + '/archive/legacy_workspace/candidate_data.json'))
    sq1 = [(Fr(q['x']), Fr(q['y']), Fr(q['cos']), Fr(q['sin'])) for q in d['squares']]
    Lu = Fr(d['L'])
    # decimals are not exactly unit vectors: numerical control only (container/disjointness not asserted)
    P = [sq_poly(*q) for q in sq1]
    near = [q for q in sq1 if utan(q[2], q[3]) < TAN164_LO]
    tot = sum((sum(K.box_areas(sq_poly(*q)).values(), Fr(0)) for q in sq1 if utan(q[2], q[3]) > TAN164_HI), Fr(0))
    N = len(near)
    print(f'E1@U (decimal rationals, numerical): N={N} sum_area={float(tot):.6f} cap={float((16 - N) * K.H2):.6f} '
          f'holds {tot <= (16 - N) * K.H2}; tilts(deg) of tilted squares:',
          sorted(round(float(__import__("math").degrees(__import__("math").atan(float(utan(q[2], q[3]))))), 2) for q in sq1 if utan(q[2], q[3]) > TAN164_HI))
    ok &= tot <= (16 - N) * K.H2
    txt = subprocess.run([GIT, 'show', '49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'],
                         capture_output=True, text=True, check=True).stdout
    e = json.loads(txt)
    sq2 = [(Fr(q['x']), Fr(q['y']), Fr(q['cos']), Fr(q['sin'])) for q in e['squares']]
    assert all(q[2] ** 2 + q[3] ** 2 == 1 for q in sq2) and len(sq2) == 17
    ok &= bga_check(sq2, Fr(e['L']), 'TeamB E1@V (exact)')
    # (3) symmetry invariances
    rnd = random.Random(20260923)
    bad = 0
    for it in range(60):
        u = Fr(rnd.randint(0, 400), 1000)
        c, sn = (1 - u * u) / (1 + u * u), 2 * u / (1 + u * u)
        x = Fr(rnd.randint(-3000, 6000), 1000); y = Fr(rnd.randint(-3000, 6000), 1000)
        a0 = sum(K.box_areas(sq_poly(x, y, c, sn)).values(), Fr(0))
        a1 = sum(K.box_areas(sq_poly(x + K.S, y, c, sn)).values(), Fr(0))
        a2 = sum(K.box_areas(sq_poly(K.D - y, x, c, sn)).values(), Fr(0))
        a3 = sum(K.box_areas(sq_poly(K.D - x, y, c, -sn)).values(), Fr(0))
        a4 = sum(K.box_areas(sq_poly(x, y + K.S, c, sn)).values(), Fr(0))
        bad += not (a0 == a1 == a2 == a3 == a4)
    print('symmetry invariance (translation, rho, mirror) exact on 60 random cells: failures =', bad)
    ok &= bad == 0
    print('XA_CONTROLS', 'PASS' if ok else 'FAIL')

if __name__ == '__main__':
    main()
