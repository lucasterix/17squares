# HEURISTIC float exploration: join 1-D feasible x-tuples and y-tuples (equal tilts), all permutations
# and signs; keep interior-disjoint configurations; then test the 2-D coupled CSP (R2M-minus) on a grid.
import math, sys, json, itertools
sys.path.insert(0,'.')
from r2m_float import Eval, overlap
V=11689/2500
t=math.radians(float(sys.argv[1])); X=json.load(open(sys.argv[2])); N=int(sys.argv[3]) if len(sys.argv)>3 else 10
E=Eval(N)
cnt=0; disj=0; sat=0; examples=[]
for xs in X:
    for ys in X:
        for perm in set(itertools.permutations(range(4))):
            for sg in itertools.product((-1,1),repeat=4):
                T=[(xs[i],ys[perm[i]],sg[i]*t) for i in range(4)]
                cnt+=1
                if overlap(T)>1e-12: continue
                disj+=1
                if E.score(T)>0: continue
                ok,sol=E.csp(T)
                if ok:
                    sat+=1
                    if len(examples)<5: examples.append(T)
print('combos',cnt,'disjoint',disj,'csp-feasible',sat)
for T in examples: print([(round(a,3),round(b,3),round(math.degrees(c),2)) for a,b,c in T])
