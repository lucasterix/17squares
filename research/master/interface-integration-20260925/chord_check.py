#!/usr/bin/env python3
"""Exact controls for UNIT_CHORD_FENCE; the continuum proof is analytic."""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import json

if not __debug__:
    raise RuntimeError('Assertions must remain enabled')
s, V, eps = F(3937,4000), F(11689,2500), F(1,64)
d=V-4*s; h=s-d
chord_margin=1-eps-eps**2/2-eps**3/6-s
assert chord_margin==F(451,196608000)>0
assert 1-s*(1+eps)==F(19,51200)>0
assert 0<d<s<1 and 5*s>V and 2*s>1
assert 8-(V-2)**2==F(5257279,6250000)>0
assert 2*V-4-4*s==F(7071,5000)
assert 2-F(7071,5000)**2==F(959,25000000)>0

def dot(x,y): return sum(a*b for a,b in zip(x,y))
def perp(u): return (-u[1],u[0])
def vertices(p,u):
    v=perp(u)
    return [(p[0]+a*u[0]/2+b*v[0]/2,p[1]+a*u[1]/2+b*v[1]/2)
            for a,b in product((-1,1),repeat=2)]
def separation(P,Q,axes):
    margins=[]
    for u in axes:
        a=[dot(p,u) for p in P]; b=[dot(q,u) for q in Q]
        margins.append(max(min(a)-max(b),min(b)-max(a)))
    return max(margins)

phase=(d+s)/2; p=phase+s/2; rho=F(1,10000)
assert p==F(27071,20000) and p+2*s==F(66441,20000)
rot=(F(119,169),F(120,169)); assert dot(rot,rot)==1
poses=[((x,y),rot) for x,y in product((p,p+2*s),repeat=2)]
polys=[vertices(*pose) for pose in poses]
assert all(0<=x<=V and 0<=y<=V for P in polys for x,y in P)
pair=[separation(polys[i],polys[j],[rot,perp(rot)])
      for i,j in combinations(range(4),2)]
assert min(pair)==F(3361,8450)>0
band=[]
for P in polys:
    for k,l in product(range(4),repeat=2):
        B=list(product((d+k*s,s+k*s),(d+l*s,s+l*s)))
        band.append(separation(P,B,[rot,perp(rot),(F(1),F(0)),(F(0),F(1))]))
assert len(band)==64 and min(band)==F(37627,1690000)>0

P=[(p-rho,p+rho)]*2; Q=[(p+2*s-rho,p+2*s+rho)]*2
lo=max(d,max(u for l,u in P)-F(1,2),max(u for l,u in Q)-2*s-F(1,2))
hi=min(s,min(l for l,u in P)-s+F(1,2),min(l for l,u in Q)-3*s+F(1,2))
assert lo==F(17073,20000)<phase<hi==F(2173,2500)
margin=(1-s)/2-rho; assert margin==F(311,40000)>0

R=F(59055,524288); delta=1-s; threshold=(h-delta)/2
assert threshold==F(2299,20000)>R
spread=h-2*R-delta; site=s-delta-h-2*R
assert spread==F(757441,163840000)>0
assert site==F(81522369,163840000)>0

def combined_witness(boxes, central=True):
    """Return a rational phase witnessing uniform rejection, or None."""
    bands=[]; endpoints={d,s}
    for k in range(4):
        W=[(u-k*s-F(1,2),l-k*s+F(1,2)) for l,u in boxes]
        intervals=[(max(W[i][0],W[j][0]),min(W[i][1],W[j][1]))
                   for i,j in combinations(range(4),2)]
        if central:
            intervals += [(u-k*s-d/2,l-k*s+d/2) for l,u in boxes]
        intervals=[(max(d,a),min(s,b)) for a,b in intervals if max(d,a)<min(s,b)]
        bands.append(intervals)
        for a,b in intervals: endpoints.update((a,b))
    endpoints=sorted(endpoints)
    for a,b in zip(endpoints,endpoints[1:]):
        z=(a+b)/2
        if all(any(l<z<u for l,u in intervals) for intervals in bands):
            return z
    return None

assert combined_witness(P+Q,False) is not None
assert combined_witness(P+Q,True) is not None
# This is a projected x-box control, not an assertion that the remaining
# C13 constraints or a full packing are feasible. It separates the two tests.
eta=F(1,10**6); rad=eta/10
cx=[d+s/2-eta, s+s/2+eta, d+s/2+2*s-eta, s+s/2+2*s+eta]
cb=[(x-rad,x+rad) for x in cx]
cw=combined_witness(cb)
assert cw is not None and combined_witness(cb,False) is None
assert all(abs(cx[j]-cw-j*s)+rad<d/2 for j in range(4))
# Coordinate-level control only: all four labels near one band leave others free.
assert combined_witness([(F(1),F(1))]*4) is None
out={
 'core_chord_margin':str(chord_margin),
 'V_lt_4_plus_2r_margin_squared':str(8-(V-2)**2),
 'actual_four_square_control':{'square_count':4,'L':str(V),'min_pair_SAT_margin':str(min(pair))},
 'band_box_SAT_count':len(band),'min_band_box_SAT_margin':str(min(band)),
 'uniform_x_only_cylinder':{'left_midpoint':str(p),'right_midpoint':str(p+2*s),
   'radius':str(rho),'phase_lo':str(lo),'phase_hi':str(hi),'chosen_phase':str(phase),'band_margin':str(margin)},
 'C13_135_inactive_gate':{'R':str(R),'threshold_R':str(threshold),
   'canonical_spread_margin':str(spread),'site_separation_margin':str(site)},
 'empty_central_band':{'radius':str(d/2),'strict_squared_margin':str(2-F(7071,5000)**2),
   'projected_x_box_centres':[str(x) for x in cx],'radius_of_x_intervals':str(rad),
   'combined_witness_phase':str(cw),'wide_band_only_rejects':False,
   'control_scope':'Projected x intervals only, not a feasible root of the full C13 model or a packing.'},
 'scope':'Author candidate only; exact control separates probe-only information from full line-chord information. No complete packing-class exclusion.'}
Path(__file__).with_name('CHORD_CHECKS.json').write_text(json.dumps(out,indent=2)+'\n')
print('PASS exact chord constants, 4-square control, 64 band separations and inactive-root gate')
