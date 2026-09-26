"""FLOAT validation of the arch theorem (not part of the proof): random points of the domain
(tau_R <= tau_L in [35,39], seven deviations uniform in [-0.1,0.1] deg, plus all 2^7 deviation corners at 40 random
tilt pairs); G_A = min over the 16 branches of the float relaxed LP; reports min(G_A) - U.  Also samples the full-contact
word LP of wlib (independent LP code, exact cells) at the same points as a cross-check of the relaxed LP."""
import sys, math, random, json, itertools
sys.path.insert(0, '.')
import os
os.environ.setdefault('G4B_W', '1/10')
import geom, flp
sys.path.insert(1, '..')
from closed import C_WORD, C_ARCH, sub, c_angles
U = 4.675530093604550951634
D = math.pi / 180
random.seed(17)
DEV = ('r15', 'r16', 'd9', 'd3', 'd1', 'd4', 'd10')


def GA(tR, tL, dev):
    p = dict(a=(90 - tR) * D, b=tL * D, **{k: dev[k] * D for k in DEV})
    return min(flp.lp_at('arch', geom.branch_of_index('arch', i), p)['value'] for i in range(16))


def Gw(tR, tL, dev):
    ang = c_angles(tR, tL, dev={15: dev['r15'], 16: dev['r16'], 9: dev['d9'], 3: dev['d3'], 1: dev['d1'], 4: dev['d4'], 10: dev['d10']})
    return C_WORD.G(ang, drop=sub(C_WORD, C_ARCH))


mn, arg, mxd = 9, None, 0
n = 0
for _ in range(1500):
    tR = random.uniform(35, 39); tL = random.uniform(tR, 39)
    dev = {k: random.uniform(-0.1, 0.1) for k in DEV}
    g = GA(tR, tL, dev); n += 1
    if g < mn:
        mn, arg = g, (tR, tL, dev)
    if n % 10 == 0:
        mxd = max(mxd, abs(g - Gw(tR, tL, dev)))
for _ in range(40):
    tR = random.uniform(35, 39); tL = random.uniform(tR, 39)
    for bits in itertools.product((-1, 1), repeat=7):
        dev = {k: 0.1 * b for k, b in zip(DEV, bits)}
        g = GA(tR, tL, dev); n += 1
        if g < mn:
            mn, arg = g, (tR, tL, dev)
print('FLOAT validation: %d points, min G_A = %.9f (min - U = %.3e) at tau=(%.3f, %.3f) dev=%s; max |relaxed - exact-cell LP| '
      'over %d points = %.2e' % (n, mn, mn - U, arg[0], arg[1], {k: round(v, 3) for k, v in arg[2].items()}, 150, mxd))
# wide tilt range (FLOAT evidence for an extension of the theorem; not certified)
mn2, arg2, n2 = 9, None, 0
for _ in range(1500):
    tR = random.uniform(10, 80); tL = random.uniform(10, 80)
    dev = {k: random.uniform(-0.1, 0.1) for k in DEV}
    g = GA(tR, tL, dev); n2 += 1
    if g < mn2:
        mn2, arg2 = g, (tR, tL, dev)
for _ in range(20):
    tR = random.uniform(28, 38); tL = random.uniform(28, 38)
    for bits in itertools.product((-1, 1), repeat=7):
        dev = {k: 0.1 * b for k, b in zip(DEV, bits)}
        g = GA(tR, tL, dev); n2 += 1
        if g < mn2:
            mn2, arg2 = g, (tR, tL, dev)
print('FLOAT wide range tilts [10,80]^2 (+ corners near the H_C minimiser): %d points, min G_A = %.9f (min - U = %.3e) at '
      'tau=(%.3f, %.3f)' % (n2, mn2, mn2 - U, arg2[0], arg2[1]))
json.dump(dict(n=n, min=mn, min_minus_U=mn - U, arg=arg, max_relax_diff=mxd, wide=dict(n=n2, min=mn2, arg=arg2)),
          open('../../runs/validate_arch.json', 'w'), indent=1)
