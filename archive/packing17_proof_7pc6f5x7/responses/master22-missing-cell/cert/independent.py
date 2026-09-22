# INDEPENDENT re-verification: exact Sutherland-Hodgman clipping + shoelace area.
# Shares NO code path with the separating-axis test in mc.py.
from fractions import Fraction as F
V=F(11689,2500); s=F(3937,4000); g=V-4*s
def comp(k): return (g+k*s, s+k*s)
def sq_verts(px,py,C,S):
    return [(px+a*C-b*S, py+a*S+b*C) for a,b in
            ((F(1,2),F(1,2)),(F(-1,2),F(1,2)),(F(-1,2),F(-1,2)),(F(1,2),F(-1,2)))]
def clip(poly, keep):           # keep(pt) >= 0 kept; boundary via linear interp
    out=[]
    n=len(poly)
    for i in range(n):
        A=poly[i]; B=poly[(i+1)%n]; fa=keep(A); fb=keep(B)
        if fa>=0: out.append(A)
        if (fa>0 and fb<0) or (fa<0 and fb>0):
            t=fa/(fa-fb); out.append((A[0]+t*(B[0]-A[0]), A[1]+t*(B[1]-A[1])))
    return out
def area(poly):
    if len(poly)<3: return F(0)
    a=F(0)
    for i in range(len(poly)):
        x1,y1=poly[i]; x2,y2=poly[(i+1)%len(poly)]
        a+=x1*y2-x2*y1
    return abs(a)/2
def inter_area(sqv, box):
    x0,x1,y0,y1=box; p=sqv[:]
    for keep in (lambda P:P[0]-x0, lambda P:x1-P[0], lambda P:P[1]-y0, lambda P:y1-P[1]):
        p=clip(p,keep)
        if not p: return F(0)
    return area(p)
C,SS=F(3,5),F(4,5)
cases={
 "WITNESS 1":[(s+g/2,s+g/2),(2*s+g/2,2*s+g/2)],
 "WITNESS 2":[(s+g/2+F(1,125),s+g/2+F(1,125)),(3*s+g/2-F(1,125),3*s+g/2-F(1,125))],
}
for name,cs in cases.items():
    print("==",name,"==")
    tot=F(0); worst=[]
    for j,(px,py) in enumerate(cs,1):
        sv=sq_verts(px,py,C,SS)
        print("   Q%d area (must be 1):"%j, area(sv))
        print("   Q%d in [0,V]^2:"%j, all(0<=x<=V and 0<=y<=V for x,y in sv))
        for k in range(4):
            for l in range(4):
                a0,a1=comp(k); b0,b1=comp(l)
                A=inter_area(sv,(a0,a1,b0,b1))
                tot+=A
                if A!=0: worst.append((j,k,l,A))
    print("   TOTAL exact area( Q1uQ2  cap  JxJ ) =",tot," nonzero cells:",worst)
    # independent disjointness: area of Q1 cap Q2 via clipping Q1 by Q2's halfplanes
    v1=sq_verts(*cs[0],C,SS); v2=sq_verts(*cs[1],C,SS)
    p=v1[:]
    for i in range(4):
        A=v2[i]; B=v2[(i+1)%4]
        ex,ey=B[0]-A[0],B[1]-A[1]
        p=clip(p, (lambda A=A,ex=ex,ey=ey: (lambda P: ex*(P[1]-A[1])-ey*(P[0]-A[0])))())
        if not p: break
    print("   exact area(Q1 cap Q2) =", area(p) if p else F(0))
