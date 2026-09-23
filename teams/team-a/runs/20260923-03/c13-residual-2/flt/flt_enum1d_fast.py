# HEURISTIC float: 1-D PW-feasible labelled 4-tuples (coordinates) for given tilts; fast DFS with
# precomputed chord vectors.  Output JSON list of tuples (labelled by the given tilt order).
import math, sys, json
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d; g=V-4
def chlen(t,u):
    c=math.cos(t); sn=math.sin(t); w=c+sn
    if abs(u)>=w/2: return 0.0
    return min(1/c,(w/2-abs(u))/(sn*c))
def enum(tilts, step, N=24):
    ph=[d+h*(i+0.5)/N for i in range(N)]
    lines=[a+k*s for a in ph for k in range(4)]
    grids=[]; vecs=[]
    for t in tilts:
        w=math.cos(t)+math.sin(t)
        gx=[w/2+i*step for i in range(int((V-w)/step)+1)]
        grids.append(gx); vecs.append([[chlen(t,L-x) for L in lines] for x in gx])
    res=[]
    def ok(S):
        for i in range(N):
            tot=0
            for k in range(4):
                v=S[4*i+k]
                if v>g: tot+=math.ceil(v-g-1e-12)
            if tot>3: return False
        return True
    def rec(j,S,xs):
        if j==len(tilts): res.append(tuple(xs)); return
        for ix,x in enumerate(grids[j]):
            v=vecs[j][ix]
            NS=[a+b for a,b in zip(S,v)]
            if ok(NS): rec(j+1,NS,xs+[x])
    rec(0,[0.0]*len(lines),[])
    return res
if __name__=='__main__':
    tilts=[math.radians(float(x)) for x in sys.argv[1].split(',')]; step=float(sys.argv[2])
    r=enum(tilts,step)
    print('count',len(r))
    json.dump(r,open(sys.argv[3],'w'))
