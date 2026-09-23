# HEURISTIC: PW columns on pinned abscissae.  Two squares with kappa_x = d, two with kappa_x = s;
# x = kappa_x + s/2 + i s + e_x, i in {0,1,2}, |e_x| <= R(t).  Count PW-feasible combinations on a grid.
import math, sys, itertools
s=3937/4000; V=11689/2500; d=V-4*s; h=s-d; g=V-4
def chlen(t,u):
    c=math.cos(t); sn=math.sin(t); w=c+sn
    if abs(u)>=w/2: return 0.0
    return min(1/c,(w/2-abs(u))/(sn*c))
NP=48; PH=[d+h*(i+0.5)/NP for i in range(NP)]
def pw(xs,ts):
    for a in PH:
        tot=0
        for k in range(4):
            sm=sum(chlen(t,a+k*s-x) for x,t in zip(xs,ts))
            if sm>g: tot+=math.ceil(sm-g-1e-12)
        if tot>3: return False
    return True
tl=[math.radians(float(v)) for v in sys.argv[1].split(',')]; ng=int(sys.argv[2])
feas=0; ex=[]
for types in set(itertools.permutations(['d','d','s','s'])):
    for sites in itertools.product(range(3),repeat=4):
        grids=[]
        for t,ty,i in zip(tl,types,sites):
            w=math.cos(t)+math.sin(t); r=(s*w-1)/2; R=r*w
            base=(d if ty=='d' else s)+s/2+i*s
            grids.append([base-R+2*R*q/(ng-1) for q in range(ng)])
        for xs in itertools.product(*grids):
            if pw(xs,tl):
                feas+=1
                if len(ex)<5: ex.append((types,sites,[round(x,4) for x in xs]))
print('PW-col feasible pinned x-configs',feas)
for e in ex: print(e)
