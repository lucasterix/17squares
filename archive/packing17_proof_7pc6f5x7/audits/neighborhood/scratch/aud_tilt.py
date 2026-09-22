"""AUDIT of T5 / C5.3: rigorous interval check of eta_0 and of the safe
rational threshold, plus a hostile probe of Lemma 5.1 (the grid lemma) and of
the claimed enclosure radius."""
from flint import arb, ctx
from mpmath import mp, mpf
import itertools
from fractions import Fraction as F
mp.dps = 80

C = [4775,-190430,3501307,-39318012,300416928,-1640654808,6502333062,-18310153596,
     32970034584,-18522084588,-93528282146,350268230564,-662986732745,808819596154,
     -660388959899,358189195800,-126167814419,26662976550,-2631254953]

# ---- 1. EXACT rational sign changes isolating U (no floating point at all) --
def Pfrac(x):
    r = F(0)
    for c in C: r = r*x + c
    return r
print('=== isolating U by EXACT rational sign changes ===')
for a,b in [(F('4.6755'),F('4.6756')),
            (F('4.675530093604550951634111270483146648767'),
             F('4.675530093604550951634111270483146648768'))]:
    pa,pb = Pfrac(a), Pfrac(b)
    print('  P(%s) sign %+d ,  P(%s) sign %+d' %
          (a, (pa>0)-(pa<0), b, (pb>0)-(pb<0)))
Ulo = F('4.675530093604550951634111270483146648767')
Uhi = F('4.675530093604550951634111270483146648768')
assert (Pfrac(Ulo)>0) != (Pfrac(Uhi)>0), 'no sign change: U not isolated here'
print('  => U in [%s, %s]  (exact, by IVT + uniqueness in [4.6755,4.6756])' % (Ulo,Uhi))

# ---- 2. eta_0 by rigorous ball arithmetic from that bracket ----------------
ctx.prec = 400
Ub = arb(str(Ulo)); Ub = arb(Ub.mid(), arb('1e-39'))   # radius covers [Ulo,Uhi]
e0 = arb.pi()/4 - (arb(5)/(Ub*arb(2).sqrt())).acos()
print()
print('=== eta_0 ===')
print('  eta_0 (rad, arb ball) =', e0)
print('  eta_0 (deg, arb ball) =', e0*180/arb.pi())
print('  report claims         = 0.072054601998954902207885467756754761382455418 +/- 4.2e-46 rad')
print('  ball radius actually obtainable from a 1e-39 bracket on U : ', e0.rad())

# ---- 3. the safe rational threshold eta = 0.072 ---------------------------
print()
print('=== safe rational threshold eta = 0.072 ===')
eta = arb('0.072')
wmax = eta.cos() + eta.sin()
bound = arb(5)/wmax
print('  cos(eta)+sin(eta)  =', wmax)
print('  5/(cos+sin)        =', bound)
print('  U upper bound      =', arb(str(Uhi)))
ok = (bound - arb(str(Uhi))) > 0
print('  5/(cos eta + sin eta) > U  rigorously ?  %s' % bool(ok))
# and eta_0 itself is > 0.072 so the rational threshold is weaker (safe)
print('  eta_0 > 0.072 ?  %s' % bool((e0 - arb('0.072')) > 0))

# ---- 4. the claim 5/U = cos(eta_0)+sin(eta_0) -----------------------------
print()
w0 = e0.cos() + e0.sin()
print('  cos(eta_0)+sin(eta_0) =', w0, '   5/U =', arb(5)/Ub)

# ---- 5. HOSTILE probe of Lemma 5.1 (grid lemma), exact rational ----------
print()
print('=== hostile probe of Lemma 5.1: can k axis-parallel unit squares with')
print('=== disjoint interiors fit in [0,R]^2 with k > floor(R)^2 ? ===')
def max_pack_axis(Rnum, Rden, k):
    """exhaustive-ish: exact rational, greedy on a fine grid, many random orders"""
    import random
    random.seed(11)
    R = F(Rnum,Rden)
    best = 0
    G = 40
    cand = [F(i,G)*(R-1) for i in range(G+1)]
    for _ in range(3000):
        pts=[]
        pool=[(x,y) for x in cand for y in cand]
        random.shuffle(pool)
        for (x,y) in pool:
            if all(abs(x-a)>=1 or abs(y-b)>=1 for a,b in pts):
                pts.append((x,y))
                if len(pts)>=k: break
        best=max(best,len(pts))
        if best>=k: break
    return best
for (num,den,label) in [(4999,1000,'4.999'),(5,1,'5.0'),(399,100,'3.99'),(49,10,'4.9')]:
    R=F(num,den); fl=int(R)
    got=max_pack_axis(num,den, fl*fl+1)
    print('  R=%-6s floor(R)^2=%2d   best packing found = %2d   (lemma says <= %d) %s'
          %(label, fl*fl, got, fl*fl, 'VIOLATION!' if got>fl*fl else 'ok'))

# ---- 6. Theorem 5's unconditional specialisation --------------------------
print()
print('=== Theorem 5 unconditional: L >= 5/sqrt2 = %s (weaker than the 4.5625 baseline) ==='
      % mp.nstr(5/mp.sqrt(2),12))
