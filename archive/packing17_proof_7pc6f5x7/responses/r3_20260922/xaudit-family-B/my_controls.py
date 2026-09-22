"""Own non-vacuity controls (R5): with the 24 rectangles removed the exact test must FAIL at (18,18) deg in cell (1,1)
and at (0,45) deg in cell (0,0); with them it must pass. Also: with Lemma-2 quadrants removed, does an interior cell fail
at the coarse level (the family-B claim that Lemma 2 is NECESSARY)?"""
import math
from fractions import Fraction as F
import myreplay as M
def ubox(deg,h):
    u=F(math.tan(math.radians(deg)/2)).limit_denominator(10**5); return (u-h,u+h)
orig=M.rects
h=F(1,200000)
for label,disable in (("rects DISABLED",True),("rects ENABLED",False)):
    M.rects=(lambda k,r: []) if disable else orig
    for (k,r,t1,t2) in ((1,1,18.0,18.0),(0,0,0.0,45.0),(0,1,1.0,-44.0),(0,1,-41.85,1.12)):
        ok,st,m=M.test_leaf(k,r,ubox(t1,h),ubox(t2,h))
        print(f"{label}: cell ({k},{r}) angles ({t1},{t2}): excluded={ok} status={st} margin={None if m is None else float(m):}")
M.rects=orig
# Lemma-2 necessity: run cell (1,1) coarse box [-1/16,0]x[-1/16,0] etc. with quadrants disabled
import types
def Region_noquad(k,r,uc,eps,wmin,wmax,fmin):
    R=M.Region(k,r,uc,eps,wmin,wmax,fmin)
    R.polys=[P for P in R.polys if not any(abs(p[0])>=M.V+5 or abs(p[1])>=M.V+5 for p in P)]  # drop the BIG-clipped quadrant rectangles
    R.cands=None; return R
saved=M.Region; M.Region=Region_noquad
for box in ((F(-1,16),F(0)),(F(3,8),M.UMAX),(F(-1,4),F(-3,16))):
    ok,st,m=M.test_leaf(1,1,box,box)
    print(f"quadrants DISABLED cell (1,1) box {box}x{box}: excluded={ok} status={st} margin={None if m is None else float(m)}")
# fine box near 45 deg without quadrants
u45=F(41421,100000); hh=F(1,100000)
ok,st,m=M.test_leaf(1,1,(u45-hh,u45+hh),(u45-hh,u45+hh)); print(f"quadrants DISABLED cell (1,1) tiny box at 45deg: excluded={ok} status={st} margin={None if m is None else float(m)}")
ok,st,m=M.test_leaf(1,1,(F(0),hh),(u45-hh,u45+hh)); print(f"quadrants DISABLED cell (1,1) tiny box at (0,45)deg: excluded={ok} status={st} margin={None if m is None else float(m)}")
M.Region=saved
