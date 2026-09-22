from chord import *
C,S=F(3,5),F(4,5)
def chordH(sq,y):
    px,py,C,S=sq; Y=y-py
    lo=max((-F(1,2)-S*Y)/C, (C*Y-F(1,2))/S)
    hi=min(( F(1,2)-S*Y)/C, (C*Y+F(1,2))/S)
    return hi-lo if hi>lo else F(0)
def breakY(sqs):
    B=set()
    for sq in sqs:
        for x,y in verts(sq): B.add(y)
    return sorted(B)
def superlevelH(sqs,lev):
    B=breakY(sqs); pts=[B[0]-1]+B+[B[-1]+1]; out=[]
    for i in range(len(pts)-1):
        a,b=pts[i],pts[i+1]
        fa=sum(chordH(q,a) for q in sqs)-lev; fb=sum(chordH(q,b) for q in sqs)-lev
        if fa>0 and fb>0: out.append((a,b))
        elif fa>0: out.append((a,a+(b-a)*fa/(fa-fb)))
        elif fb>0: out.append((a+(b-a)*fa/(fa-fb),b))
    out.sort(); m=[]
    for iv in out:
        if m and m[-1][1]>=iv[0]: m[-1]=(m[-1][0],max(m[-1][1],iv[1]))
        else: m.append(iv)
    return m

d=F(1,125)
Q1=(s+g/2+d,   s+g/2+d,   C,S)
Q2=(3*s+g/2-d, 3*s+g/2-d, C,S)
print("=== WITNESS 2 (delta = 1/125) ===")
print("p1 =",(Q1[0],Q1[1]),"  p2 =",(Q2[0],Q2[1]))
print("verts Q1:",verts(Q1)); print("verts Q2:",verts(Q2))
print("container:",in_container(Q1),in_container(Q2)," disjoint:",sat_disjoint_sq(Q1,Q2))
print("grid hits:",grid_hits(Q1),grid_hits(Q2))
print("-- x budget --")
ok,(E,Sk,bad,ob)=Mplus_check(Q1,Q2,verbose=False)
print(" E_x:",E); 
for k in range(4): print("  S_%d"%k,Sk[k])
print(" ok:",ok,"overlaps:",bad,"ordering:",ob)
print("-- y budget --")
Ey=superlevelH([Q1,Q2],gam)
Tl=[[ (max(lo,comp(l)[0])-l*s, min(hi,comp(l)[1])-l*s) for lo,hi in Ey if min(hi,comp(l)[1])>max(lo,comp(l)[0])] for l in range(4)]
print(" E_y:",Ey)
for l in range(4): print("  T_%d"%l,Tl[l])
badY=[];obY=[]
for l in range(4):
    for ll in range(l+1,4):
        for a,b in Tl[l]:
            for c_,dd in Tl[ll]:
                if min(b,dd)>max(a,c_): badY.append((l,ll,max(a,c_),min(b,dd)))
        if Tl[l] and Tl[ll] and max(b for a,b in Tl[l])>min(a for a,b in Tl[ll]):
            obY.append((l,ll))
print(" y ok:", not badY and not obY," overlaps:",badY," ordering:",obY)
print("-- max c1+c2 anywhere (must be <= V-3 = %s on the deficient column) --"%(V-3))
mx=max(sum(chordV(q,x) for q in (Q1,Q2)) for x in [Q1[0],Q2[0]]+[v[0] for v in verts(Q1)+verts(Q2)])
print(" max_x c1+c2 =",mx,float(mx)," <= V-3:",mx<=V-3)
