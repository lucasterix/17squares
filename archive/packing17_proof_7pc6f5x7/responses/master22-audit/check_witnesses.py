import sympy as sp
from sympy import Rational as R, sqrt, nsimplify
S2=sqrt(2); H=S2/2

def fire_set(u,ks,d,s,gam):
    """{a in I : c_u(a+ks) > gam}  as an exact interval (or None)."""
    hg=(S2-gam)/2
    lo=sp.Max(d, u-hg-ks); hi=sp.Min(s, u+hg-ks)
    return None if sp.simplify(hi-lo)<=0 else (sp.simplify(lo),sp.simplify(hi))

def both_pos_sum(u1,u2):
    """sum on the overlap of the two supports (constant) ; None if supports disjoint"""
    lo=sp.Max(u1,u2)-H; hi=sp.Min(u1,u2)+H
    if sp.simplify(hi-lo)<=0: return None
    return sp.simplify(2*S2-2*abs(u2-u1))

def budget_ok(u1,u2,d,s,gam,verbose=False):
    """exact: sum_k ceil(c1+c2-gam)_+ <= 1 for every a in I"""
    # (i) no probe may reach 1+gam
    mx=sp.Max(S2, both_pos_sum(u1,u2) if both_pos_sum(u1,u2) is not None else S2)
    cond_i = sp.simplify(mx-(1+gam))<=0
    # (ii) the four per-probe firing sets must be pairwise disjoint.
    #     {c1+c2>gam} contains {c1>gam} u {c2>gam} and, if the overlap sum>gam, the overlap.
    pieces=[]
    hg=(S2-gam)/2
    for u in (u1,u2): pieces.append((u-hg,u+hg))
    bps=both_pos_sum(u1,u2)
    if bps is not None and sp.simplify(bps-gam)>0:
        pieces.append((sp.Max(u1,u2)-H, sp.Min(u1,u2)+H))
    sets=[]
    for k in range(4):
        cur=[]
        for (lo,hi) in pieces:
            a,b=sp.Max(d,lo-k*s), sp.Min(s,hi-k*s)
            if sp.simplify(b-a)>0: cur.append((a,b))
        sets.append(cur)
    disj=True; wit=None
    for k in range(4):
        for m in range(k+1,4):
            for (a1,b1) in sets[k]:
                for (a2,b2) in sets[m]:
                    lo=sp.Max(a1,a2); hi=sp.Min(b1,b2)
                    if sp.simplify(hi-lo)>0: disj=False; wit=(k,m,lo,hi)
    if verbose: print("    max-probe<=1+gam:",cond_i," probe firing sets pairwise disjoint:",disj,wit)
    return bool(cond_i and disj)

def check(name,L,s,u1,v1,u2,v2,a,b,idx):
    d=L-4*s; gam=L-4
    print(f"\n### {name}   L={L}  s={s}  d={sp.nsimplify(d)}  gamma={gam}")
    print("  I = (%s , %s) = (%.6f, %.6f)"%(d,s,float(d),float(s)))
    ok=True
    for (U,V,t) in ((u1,v1,1),(u2,v2,2)):
        c=[sp.simplify(U-H)>=0, sp.simplify(U+H-L)<=0, sp.simplify(V-H)>=0, sp.simplify(V+H-L)<=0]
        print(f"  sq{t} centre ({U},{V}) in container:",all(bool(z) for z in c))
        ok &= all(bool(z) for z in c)
    du,dv=sp.simplify(u2-u1), sp.simplify(v2-v1)
    sep = sp.simplify(abs(du+dv)-S2)>=0 or sp.simplify(abs(du-dv)-S2)>=0
    print("  separation |du+dv|>=sqrt2 or |du-dv|>=sqrt2 :",bool(sep), " du=",du," dv=",dv,
          " |du+dv|=",sp.nsimplify(abs(du+dv)),"=%.6f"%float(abs(du+dv)))
    ok &= bool(sep)
    bx=budget_ok(u1,u2,d,s,gam,verbose=True); print("  VERTICAL-chord budget (all a in I):",bx)
    by=budget_ok(v1,v2,d,s,gam,verbose=True); print("  HORIZONTAL-chord budget (all b in I):",by)
    ok &= bx and by
    print("  phase a=%s b=%s in I: "%(a,b), bool(d<a<s and d<b<s))
    for (k,l,t) in idx:
        U,V=(u1,v1) if t==1 else (u2,v2)
        off=sp.simplify(abs(a+k*s-U)+abs(b+l*s-V))
        good=sp.simplify(off-H)<0
        print(f"   P_({k},{l}) = ({sp.nsimplify(a+k*s)},{sp.nsimplify(b+l*s)}) interior to sq{t}: ", bool(good),
              " |dx|+|dy| =",off,"= %.6f  < 1/sqrt2 = %.6f"%(float(off),float(H)))
        ok &= bool(good)
    print("  distinct grid indices:", len(set((k,l) for k,l,_ in idx))>=2)
    print("  ==> VALID SEPARATING WITNESS:",ok and len(set((k,l) for k,l,_ in idx))>=2)
    return ok

# 1. the master's own witness, exactly
check("master's witness (L=467/100, s=1)", R(467,100), R(1), R(69,50),R(69,50), R(229,100),R(229,100),
      R(17,25), R(99,100), [(1,0,1),(2,1,2)])

# 2. NEW: a witness at the parameters the Remark itself proposes (L0, s=3937/4000)
check("audit witness at Remark parameters", R(11689,2500), R(3937,4000),
      R(71,100), R(57,50), R(129,100), R(67,20), R(3,4), R(3,4), [(0,0,1),(0,1,1)])


# ---- 3. exact five-square witness against Proposition 'budget' ----
import sympy as sp
from sympy import Rational as R
# exact witness that Prop 'budget's inner step fails at an edge-line
L=R(11689,2500); s=R(3937,4000); d=L-4*s; gam=L-4
xc=R(9,5); a=xc-s
print("\nEdge-line witness for Prop 'budget':  L=%s s=%s d=%s gamma=%s"%(L,s,d,gam))
print("  a = 9/5 - s =",a,"= %.6f  in I=(%.6f,%.6f): "%(float(a),float(d),float(s)), d<a<s)
print("  probe k=1 sits at x = a+s =",xc)
print("  A axis-parallel centre (13/10,2) spans x in [0.8,1.8], B centre (23/10,2) spans x in [1.8,2.8]")
print("  interiors separated by the line x=9/5  -> admissible;  c_A(9/5)=c_B(9/5)=1, sum=2")
print("  three selected axis-parallel squares at (9/5,1),(9/5,3),(9/5,4): cores contain x=9/5 since |9/5-9/5|=0 < s/2")
print("  true occupied vertical length at x=9/5 is 3*1 + 1 = 4 <= L = %.4f  (consistent)"%float(L))
print("  but sum_j c_j = 2  >  L - n_k = %s = %.4f   <-- the inner step of Prop budget FAILS"%(L-3,float(L-3)))
print("  ceiling term = ceil(2-gamma) = %d  > r"%int(sp.ceiling(2-gam)))
# container / disjointness checks for the 5-square gadget
sqs=[("A",R(13,10),R(2)),("B",R(23,10),R(2)),("S1",R(9,5),R(1)),("S2",R(9,5),R(3)),("S3",R(9,5),R(4))]
ok=True
for n,x,y in sqs:
    c=(x-R(1,2)>=0) and (x+R(1,2)<=L) and (y-R(1,2)>=0) and (y+R(1,2)<=L)
    ok&=c
    print("   %-3s centre (%s,%s) in container: %s"%(n,x,y,c))
for i in range(len(sqs)):
    for j in range(i+1,len(sqs)):
        n1,x1,y1=sqs[i]; n2,x2,y2=sqs[j]
        disj = abs(x1-x2)>=1 or abs(y1-y2)>=1
        ok&=disj
        if not disj: print("   OVERLAP",n1,n2)
print("   all five pairwise-disjoint and inside the container:",ok)
