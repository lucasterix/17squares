"""
EXACT (fractions.Fraction) verification of a class-(k,r) square and its S(Q).
No floats enter any decision. Floats printed only 'for the eye'.
"""
from fractions import Fraction as Fr
import sys, json

L = Fr(11689,2500); s = Fr(3937,4000); d = L-4*s; g = L-4
assert d == Fr(3693,5000) and g == Fr(1689,2500)
C = [(k*s+d,(k+1)*s) for k in range(4)]          # open
Bb = [(j+g, j+1) for j in range(4)]              # open

def vertices(c, si, xc, yc):
    assert c*c+si*si == 1
    u=(c,si); v=(-si,c)
    P=[]
    for a,b in [(Fr(-1,2),Fr(-1,2)),(Fr(1,2),Fr(-1,2)),(Fr(1,2),Fr(1,2)),(Fr(-1,2),Fr(1,2))]:
        P.append((xc+a*u[0]+b*v[0], yc+a*u[1]+b*v[1]))
    return P

def clip_half(poly, other, val, sign):
    out=[]; n=len(poly)
    for i in range(n):
        A=poly[i]; B=poly[(i+1)%n]
        fa=sign*(A[other]-val); fb=sign*(B[other]-val)
        if fa>=0: out.append(A)
        if (fa<0 and fb>0) or (fa>0 and fb<0):
            tt=fa/(fa-fb)
            out.append((A[0]+tt*(B[0]-A[0]), A[1]+tt*(B[1]-A[1])))
    return out

def footprint(P, axis):
    """Exact F_axis: union over open bands (in the other coordinate) of the open
    projection of int Q ∩ band. For a convex polygon with nonempty interior meeting
    the open band, that projection is the open interval (min,max) of the closed clip."""
    other=1-axis
    cs=[p[other] for p in P]; lo0,hi0=min(cs),max(cs)
    ints=[]
    for (lo,hi) in Bb:
        if lo0<hi and hi0>lo:
            poly=clip_half(P, other, lo, +1)
            poly=clip_half(poly, other, hi, -1)
            assert poly
            xs=[p[axis] for p in poly]
            ints.append((min(xs),max(xs)))
    ints.sort()
    merged=[]
    for a,b in ints:
        if merged and a<=merged[-1][1]:   # open intervals (a1,b1),(a2,b2) with a2<=b1 overlap or touch;
            # touching open intervals (a2==b1) would NOT be connected; flag it
            if a==merged[-1][1]:
                raise ValueError("touching open intervals; connectedness must be checked separately")
            merged[-1]=(merged[-1][0], max(merged[-1][1], b))
        else: merged.append((a,b))
    return merged

def classify(c, si, xc, yc):
    P=vertices(c,si,xc,yc)
    contain = all(0<=x<=L and 0<=y<=L for x,y in P)
    Fx=footprint(P,0); Fy=footprint(P,1)
    res={'contain':contain,'Fx':Fx,'Fy':Fy}
    if len(Fx)!=1 or len(Fy)!=1:
        res['ok']=False; res['why']='footprint not a single interval'; return res
    fx=Fx[0]; fy=Fy[0]
    ks=[k for k in range(4) if fx[0]<C[k][1] and fx[1]>C[k][0]]   # open-open intersection
    rs=[r for r in range(4) if fy[0]<C[r][1] and fy[1]>C[r][0]]
    res['ks']=ks; res['rs']=rs
    if len(ks)!=1 or len(rs)!=1 or not contain:
        res['ok']=False; res['why']='not in a unique class or not contained'; return res
    k=ks[0]; r=rs[0]
    S=(max(fx[0],C[k][0])-k*s, min(fx[1],C[k][1])-k*s)
    res.update({'ok':True,'k':k,'r':r,'S':S})
    return res

def show(res):
    def f(x): return "%s (~%.9f)"%(x, float(x))
    print(" contain:",res['contain'])
    print(" F_x:", [(f(a),f(b)) for a,b in res['Fx']])
    print(" F_y:", [(f(a),f(b)) for a,b in res['Fy']])
    if res.get('ok'):
        print(" class (k,r) = (%d,%d)"%(res['k'],res['r']))
        print(" S(Q) = (%s, %s)"%(f(res['S'][0]),f(res['S'][1])))
        print(" sup S(Q) - s =", f(res['S'][1]-s), "   inf S(Q) - d =", f(res['S'][0]-d))
    else:
        print(" NOT OK:", res['why'], res.get('ks'), res.get('rs'))

if __name__=="__main__":
    c=Fr(21,29); si=Fr(20,29)
    # feasible region in (u.z, v.z): compute exact bounds from the six edge-point constraints
    u=(c,si); v=(-si,c)
    def dot(a,b): return a[0]*b[0]+a[1]*b[1]
    P1=(s,3+g); P2=(1+g,3*s)
    vlo=dot(v,P2)+Fr(1,2); vhi=dot(v,P1)-Fr(1,2)
    print("v.z_c window:", vlo, vhi, " width =", vhi-vlo, "(~%.3e)"%float(vhi-vlo))
    ulo=max(dot(u,(s,Fr(3)))+Fr(1,2), dot(u,(Fr(1),3*s))+Fr(1,2))
    uhi=dot(u,(2*s,3+g))-Fr(1,2)
    print("u.z_c window:", float(ulo), float(uhi))
    for (uz,vz,name) in [((ulo+uhi)/2,(vlo+vhi)/2,'mid'), (ulo+Fr(1,1000),(vlo+vhi)/2,'low-u'), (uhi-Fr(1,1000),(vlo+vhi)/2,'high-u')]:
        zc=(uz*u[0]+vz*v[0], uz*u[1]+vz*v[1])
        print("\n== candidate",name,": z_c =",zc, "(~%.6f, ~%.6f)"%(float(zc[0]),float(zc[1])))
        show(classify(c,si,zc[0],zc[1]))
