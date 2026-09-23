"""HEURISTIC sanity check (floats, not evidence): random (tilt, centre) samples never have
area(T cap G_per) below the certified step function M(t) of bga_consequences.json."""
import json, math, random
from flt_mu_periodic import garea, square
s=3937/4000
E=[(float(eval(a)) if '/' not in a else float(__import__('fractions').Fraction(a)), float(__import__('fractions').Fraction(b)), float(__import__('fractions').Fraction(m))) for a,b,m in json.load(open('bga_consequences.json'))['elementary']]
def M(deg):
    return max([m for a,b,m in E if a<=deg<=b] or [0.0])
random.seed(12345); worst=9; n=0
for _ in range(60000):
    deg=random.uniform(0,30); t=math.radians(deg)*random.choice((1,-1))
    cx=random.uniform(0,s); cy=random.uniform(0,s)
    a=garea(square(cx,cy,t)); n+=1
    worst=min(worst,a-M(abs(deg)))
print('samples',n,'min(area - M) =',worst, 'SANITY', 'OK' if worst>=-1e-12 else 'VIOLATION')
