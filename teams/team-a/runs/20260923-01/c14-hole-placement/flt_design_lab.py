"""HEURISTIC design helper (floats): place T3 (given tilt) to satisfy container, disjointness with
T1,T2, R3 (no area in occupied boxes) and LAB (footprints only on hole-label bands) with maximal
slack; prints a candidate that is then rationalised and verified by witness_check.py."""
import math, random, json, sys
from flt_witness_search import square, clip, area, chord, pen_depth, BANDS, V, s, d, h, gam
def lab_pen(P, holes):
    K=[k for k,l in holes]; L=[l for k,l in holes]; p=0
    for (Pl,labs) in ((P,K),([(y,x) for x,y in P],L)):
        for k,(b0,b1) in enumerate(BANDS):
            if k in labs: continue
            for i in range(61):
                x=min(max(b0+(b1-b0)*i/60,b0+1e-12),b1-1e-12)
                c=chord(Pl,x)
                if c: p+=max(0,c[1]-c[0]-gam+2e-4)
    return p
def pen(v,fixed,holes,th):
    P=square(v[0],v[1],th); p=0
    for (x,y) in P: p+=max(0,-x+1e-4)+max(0,x-V+1e-4)+max(0,-y+1e-4)+max(0,y-V+1e-4)
    for Q in fixed: p+=pen_depth(P,Q)+ (1e-4 if pen_depth(P,Q)>0 else 0)
    occ=[(k,l) for k in range(4) for l in range(4) if (k,l) not in holes]
    for (k,l) in occ:
        Qc=clip(clip(P,0,BANDS[k][0]-1e-4,True),0,BANDS[k][1]+1e-4,False)
        if len(Qc)>=3:
            R=clip(clip(Qc,1,BANDS[l][0]-1e-4,True),1,BANDS[l][1]+1e-4,False); p+=area(R)
    return p+lab_pen(P,holes)
if __name__=='__main__':
    spec=json.load(open(sys.argv[1]))
    holes=[tuple(x) for x in spec['holes']]
    fixed=[square(float(eval(q['x'])),float(eval(q['y'])),math.atan2(float(eval(q['sin'])),float(eval(q['cos'])))) for q in spec['fixed']]
    th=math.atan2(spec['t3'][1],spec['t3'][0])
    from flt_witness_search import nm
    best=(9,None); random.seed(1)
    for r in range(30):
        x0=[random.uniform(*spec['xr']),random.uniform(*spec['yr'])]
        x,val=nm(lambda v: pen(v,fixed,holes,th),x0,[0.02,0.02],400)
        if val<best[0]: best=(val,x)
    print(best)
