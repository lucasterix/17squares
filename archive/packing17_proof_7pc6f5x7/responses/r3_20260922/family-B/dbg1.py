import math
from fregion import *
th1=math.radians(-43.875); th2=math.radians(1.125)
for (k,r) in ((0,1),(1,1),(2,1),(1,0),(1,2)):
    V1,i1=region_vertices(th1,k,r); V2,i2=region_vertices(th2,k,r)
    print("cell",k,r,"sq1 box",i1,"nverts",len(V1),"sq2 box",i2,"nverts",len(V2))
    if V1 and V2:
        print("  sq1 hull-ish: x in",min(p[0] for p in V1),max(p[0] for p in V1),"y in",min(p[1] for p in V1),max(p[1] for p in V1))
        print("  sq2 hull-ish: x in",min(p[0] for p in V2),max(p[0] for p in V2),"y in",min(p[1] for p in V2),max(p[1] for p in V2))
        print("  margin",sat_margin(th1,th2,V1,V2))
