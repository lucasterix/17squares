# Structured stress test of Theorem 'hole': build legal 15-interval families that make
# kappa MOVE, including a simultaneous (size-2) jump, and check every claim.
L,s = 4.6756, 3937/4000
d = L-4*s
def kap(P,a):
    n=[0,0,0,0]
    for p in P:
        h=[k for k in range(4) if p < a+k*s < p+s]
        if len(h)!=1: return ("degenerate",p,a)
        n[h[0]]+=1
    if sorted(n)!=[3,4,4,4]: return ("BADPATTERN",n,a)
    return n.index(3)
def maxcov(P):
    ev=sorted([(p,1) for p in P]+[(p+s,-1) for p in P]); c=0;m=0
    for _,z in ev: c+=z;m=max(m,c)
    return m
def prof(P,N=8000):
    out=[]
    for i in range(1,N):
        a=d+(s-d)*i/N
        v=kap(P,a)
        if isinstance(v,tuple):
            if v[0]=="degenerate": continue
            return None,v
        out.append((a,v))
    return out,None
def report(name,P):
    mc=maxcov(P); pr,err=prof(P)
    if err: print(f"  {name}: ERROR {err}"); return
    v=[x[1] for x in pr]
    jumps=[(round(pr[i][0],6),v[i],v[i+1]) for i in range(len(v)-1) if v[i]!=v[i+1]]
    nd=all(v[i]<=v[i+1] for i in range(len(v)-1))
    T=[]
    for j in (1,2,3):
        c=[a for a,x in pr if x>=j]; T.append(min(c) if c else s)
    rec=[sum(1 for t in T if t<=a) for a,_ in pr]
    print(f"  {name}: maxcov={mc}  kappa {v[0]}->{v[-1]}  #jumps={len(jumps)} sizes={[j[2]-j[1] for j in jumps]}"
          f"  nondecreasing={nd}  3-threshold-encoding-exact={rec==v}  thresholds={[round(t,5) for t in T]}")

def clusters(counts):
    P=[]
    for k,c in enumerate(counts):
        for i in range(c): P.append(k*s + d*(0.05+0.90*i/max(c-1,1)))
    return P
print("L,s,d =",L,s,round(d,6),"  I=(%.5f,%.5f)"%(d,s))
# 0 jumps (all endpoints in clusters)
report("A: counts (4,4,4,3), no floater", clusters([4,4,4,3]))
# 1 jump
report("B: base (3,3,4,4) + floater in core0", clusters([3,3,4,4])+[d+0.5*(s-d)])
# 3 jumps
report("C: base (3,3,3,3) + floaters in cores 0,1,2", clusters([3,3,3,3])+[d+0.3*(s-d), s+d+0.5*(s-d), 2*s+d+0.7*(s-d)])
# simultaneous (size-2) jump: two floaters, cores 0 and 1, SAME residue
r=d+0.5*(s-d)
report("D: base (3,3,3,4) + floaters at r and r+s (equal residue)", clusters([3,3,3,4])+[r, r+s])
# endpoint value: floater residue at the very edge of I -> kappa constant on I
report("E: floater residue just below d (jump outside I)", clusters([3,3,4,4])+[d*1.0 - 1e-9 + 0.0])
