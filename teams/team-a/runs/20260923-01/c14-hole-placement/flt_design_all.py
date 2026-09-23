"""HEURISTIC design (floats) of level-A+L configurations for a constant pattern: container,
disjointness, R3 (with a 2e-4 safety margin), LAB (chords <= gamma - 2e-4 on non-hole band lines,
band ends included), tilts: all three > 1.3 deg, t_max > 8.1 deg.  Candidates are verified exactly
by witness_check.py; floats are never evidence.  usage: python3 flt_design_all.py k1 l1 k2 l2 restarts"""
import math, random, sys, json
from flt_witness_search import square, clip, area, chord, pen_depth, BANDS, V, s, d, h, gam, nm
def pen(v, holes):
    sq=[square(v[3*i],v[3*i+1],v[3*i+2]) for i in range(3)]; p=0
    for P in sq:
        for (x,y) in P: p+=max(0,-x+2e-4)+max(0,x-V+2e-4)+max(0,-y+2e-4)+max(0,y-V+2e-4)
    for i in range(3):
        for j in range(i+1,3): p+=pen_depth(sq[i],sq[j])+(2e-4 if pen_depth(sq[i],sq[j])>0 else 0)
    occ=[(k,l) for k in range(4) for l in range(4) if (k,l) not in holes]
    K=[k for k,l in holes]; L=[l for k,l in holes]
    for P in sq:
        for (k,l) in occ:
            Q=clip(clip(P,0,BANDS[k][0]-2e-4,True),0,BANDS[k][1]+2e-4,False)
            if len(Q)>=3:
                R=clip(clip(Q,1,BANDS[l][0]-2e-4,True),1,BANDS[l][1]+2e-4,False); p+=area(R)*5
        for (Pl,labs) in ((P,K),([(y,x) for x,y in P],L)):
            for k,(b0,b1) in enumerate(BANDS):
                if k in labs: continue
                for i in range(31):
                    x=min(max(b0+(b1-b0)*i/30,b0+1e-12),b1-1e-12); c=chord(Pl,x)
                    if c: p+=max(0,c[1]-c[0]-gam+2e-4)
    tl=sorted(abs(math.degrees((v[3*i+2]+math.pi/4)%(math.pi/2)-math.pi/4)) for i in range(3))
    p+=0.05*(max(0,1.3-tl[0])+max(0,8.1-tl[2]))
    return p
if __name__=='__main__':
    k1,l1,k2,l2,R=map(int,sys.argv[1:6]); holes=[(k1,l1),(k2,l2)]; random.seed(7)
    K=[k for k,l in holes]; L=[l for k,l in holes]
    seeds=[(k*s+d+h/2,l*s+d+h/2) for (k,l) in holes]
    for g in (1,2,3):
        for gg in (1,2,3):
            if (g-1 in K or g in K) and (gg-1 in L or gg in L): seeds.append((g*s+d/2,gg*s+d/2))
    for (k,l) in holes:
        seeds.append((min(max(k*s+d+h/2,0.6),V-0.6), min(max(l*s+d+h/2,0.6),V-0.6)))
    best=(9,None)
    for r in range(R):
        v=[]
        for i in range(3):
            cx,cy=random.choice(seeds); v+=[cx+random.uniform(-.25,.25),cy+random.uniform(-.25,.25),math.radians(random.uniform(2,45))]
        x,val=nm(lambda z: pen(z,holes),v,[0.08,0.08,0.1]*3,900)
        x,val=nm(lambda z: pen(z,holes),x,[0.01,0.01,0.02]*3,600)
        if val<best[0]: best=(val,x)
        if best[0]<1e-12: break
    print(json.dumps(dict(holes=holes,pen=best[0],x=best[1])))
