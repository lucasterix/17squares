import numpy as np
def cross2(a,b): return a[0]*b[1]-a[1]*b[0]
exec(open('tests.py').read().split("FAIL = []")[0].split("from core import *")[1].replace("rng = np.random.default_rng(20260920)",""))
from core import *
print("self overlap (expect 1.0):", poly_area(clip(sq_poly([0,0],0), sq_poly([0,0],0))))
print("half offset (expect 0.5):", poly_area(clip(sq_poly([0.5,0],0), sq_poly([0,0],0))))
print("disjoint  (expect 0.0):", poly_area(clip(sq_poly([2,0],0), sq_poly([0,0],0))))
print("diamond-in-square (expect 2*(sqrt2-1)=%.6f):"%(2*(np.sqrt(2)-1)), poly_area(clip(sq_poly([0,0],np.pi/4), sq_poly([0,0],0))))
print("MC cross-check of that value:")
r=np.random.default_rng(1); pts=r.uniform(-.75,.75,(4000000,2))
def inside(p,a,th):
    c,s=np.cos(th),np.sin(th); q=(p-np.array(a))@np.array([[c,s],[-s,c]]).T
    return (np.abs(q)<=0.5).all(axis=1)
m=inside(pts,[0,0],np.pi/4)&inside(pts,[0,0],0.0)
print("   MC =", m.mean()*1.5*1.5)
