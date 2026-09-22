"""Independent partial verification of the nu*(4.64) witness (my own code).

Verifies EXACTLY (rational arithmetic):
  (a) every one of the ~2096 squares of the D4 orbit family is contained in [0,L]^2;
  (b) the total mass T;
  (c) the covering depth at a large sample of points (square corners, edge-midpoints,
      random rationals), as a LOWER bound on the true maximum depth.
It does NOT verify the maximum depth over the continuum, which is what the claim needs.
"""
import json, random
from fractions import Fraction as F

SP='/private/tmp/claude-501/-Users-lucas-Documents-ChatGPT-maths/7baf73ae-8102-44e0-bdc9-082defbaaca5/scratchpad'
d=json.load(open(SP+'/r4/ceiling/cert_h464.json'))
L=F(d['L']); QD=d['QD']
print(f"L = {L} = {float(L)}, QD = {QD}, base placements = {len(d['placements'])}")

def cs(p):
    den=F(QD*QD+p*p); return (F(QD*QD-p*p)/den, F(2*p*QD)/den)

sq=[]   # (cx, cy, c, s, mass)
for (ax,ay,p,m) in d['placements']:
    ax=F(ax); ay=F(ay); m=F(m); c,s=cs(int(p))
    if int(p)==0:
        imgs=[(ax,ay,F(1),F(0)),(L-ax,ay,F(1),F(0)),(ax,L-ay,F(1),F(0)),(L-ax,L-ay,F(1),F(0)),
              (ay,ax,F(1),F(0)),(L-ay,ax,F(1),F(0)),(ay,L-ax,F(1),F(0)),(L-ay,L-ax,F(1),F(0))]
    else:
        imgs=[(ax,ay,c,s),(L-ax,ay,s,c),(ax,L-ay,s,c),(L-ax,L-ay,c,s),
              (ay,ax,s,c),(L-ay,ax,c,s),(ay,L-ax,c,s),(L-ay,L-ax,s,c)]
    seen=set()
    for im in imgs:
        if im in seen: continue
        seen.add(im); sq.append((im[0],im[1],im[2],im[3],m))
print(f"expanded squares: {len(sq)}")

# (a) exact containment
bad=0
for (cx,cy,c,s,m) in sq:
    h=(abs(c)+abs(s))/2
    if cx-h<0 or cy-h<0 or cx+h>L or cy+h>L: bad+=1
print(f"(a) squares NOT contained in [0,L]^2 : {bad}")
assert all(c*c+s*s==1 for (_,_,c,s,_) in sq), "c^2+s^2 != 1 exactly"
print("    c^2+s^2 = 1 exactly for every square: True")

# (b) total mass
T=sum(m for (_,_,_,_,m) in sq)
print(f"(b) total mass T = {T} = {float(T):.9f}   (claimed 42511929/2500000 = {float(F('42511929/2500000')):.9f})")
print(f"    matches claim: {T==F('42511929/2500000')}")

# (c) depth at a sample of points, exact
def depth(px,py):
    tot=F(0)
    for (cx,cy,c,s,m) in sq:
        dx=px-cx; dy=py-cy
        a=dx*c+dy*s; b=-dx*s+dy*c
        if -F(1,2)<a<F(1,2) and -F(1,2)<b<F(1,2): tot+=m
    return tot
pts=[]
for (cx,cy,c,s,m) in sq[:400]:
    for e1 in (F(1,2),-F(1,2)):
        for e2 in (F(1,2),-F(1,2)):
            pts.append((cx+e1*c-e2*s, cy+e1*s+e2*c))
rng=random.Random(11)
for _ in range(3000):
    pts.append((F(rng.randrange(0,10**6),10**6)*L, F(rng.randrange(0,10**6),10**6)*L))
mx=F(0); arg=None
for (px,py) in pts:
    v=depth(px,py)
    if v>mx: mx=v; arg=(px,py)
D=F('4999999/5000000')
print(f"(c) max depth over {len(pts)} sampled points = {float(mx):.9f}")
print(f"    claimed global max depth D = {float(D):.9f}")
print(f"    sample exceeds D: {mx>D}")
print(f"\n    T/D = {float(T/D):.9f}  (claim: > 17)   -> {T/D>17}")
print("\nNOT VERIFIED HERE: the maximum of the depth over the CONTINUUM.")
print("A sample gives only a lower bound on the max; the claim needs an upper bound.")
