import math
from fregion import *
print("margins near the corner t1->1/64, t2->45deg (floats, eye only); cells (0,0),(0,1),(1,0),(1,1)")
for (k,r) in ((0,0),(0,1),(1,0),(1,1)):
    for t1d in (0.0, 0.5, math.degrees(1/64), 1.0, 1.5, 2.0, 3.0):
        row=[]
        for t2d in (45.0, 44.5, 44.0, 43.0, 42.0, 40.0):
            best=1e9
            for s1 in (1,-1):
                for s2 in (1,-1):
                    th1=s1*math.radians(t1d); th2=s2*math.radians(t2d)
                    V1,_=region_vertices(th1,k,r); V2,_=region_vertices(th2,k,r)
                    if not V1 or not V2: m=9
                    else: m,_=sat_margin(th1,th2,V1,V2)
                    best=min(best,m)
            row.append(f"{best:8.5f}")
        print(f"cell {k}{r} t1={t1d:6.3f}: "+" ".join(row))
