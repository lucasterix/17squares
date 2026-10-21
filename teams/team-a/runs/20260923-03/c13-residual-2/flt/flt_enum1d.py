# HEURISTIC float exploration: enumerate 1-D feasible coordinate 4-tuples for fixed tilts
# (PW with RS+LP-free sums: sum_k ceil(sum_T ch(a+ks)-gamma)^+ <= 3 at N phases), by DFS over a grid.
import math, sys, json
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d; g=V-4
def chlen(t,u):
    c=math.cos(t); sn=math.sin(t); w=c+sn
    if abs(u)>=w/2: return 0.0
    return min(1/c,(w/2-abs(u))/(sn*c))
def enum(tilts, step=0.02, N=24):
    ph=[d+h*(i+0.5)/N for i in range(N)]
    lines=[[a+k*s for k in range(4)] for a in ph]
    ws=[math.cos(t)+math.sin(t) for t in tilts]
    grids=[[w/2+i*step for i in range(int((V-w)/step)+1)] for w in ws]
    res=[]
    def ok(xs):
        for L in lines:
            tot=0
            for c in L:
                sm=sum(chlen(t,c-x) for x,t in zip(xs,tilts))
                if sm>g: tot+=math.ceil(sm-g-1e-12)
            if tot>3: return False
        return True
    def rec(xs):
        j=len(xs)
        if j==4: res.append(tuple(xs)); return
        for x in grids[j]:
            if j>0 and tilts[j]==tilts[j-1] and x<xs[-1]: continue
            nx=xs+[x]
            if ok(nx): rec(nx)
    rec([])
    return res
if __name__=='__main__':
    tilts=[math.radians(float(x)) for x in sys.argv[1].split(',')]
    step=float(sys.argv[2])
    r=enum(tilts,step)
    print('count',len(r))
    # cluster summary: sorted x-centres rounded
    from collections import Counter
    C=Counter(tuple(round(x,1) for x in t) for t in r)
    for k,v in C.most_common(15): print(k,v)
    if len(sys.argv)>3: json.dump(r,open(sys.argv[3],'w'))
