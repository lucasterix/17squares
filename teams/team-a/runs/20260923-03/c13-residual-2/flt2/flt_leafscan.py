# HEURISTIC: sample points of a certificate leaf box; report P3 max count and FOLD-HM survivors.
import sys, json, random, math
sys.path.insert(0,'.')
from flt_pinwheel import analyse
from fractions import Fraction as Fr
leaf=json.loads(sys.argv[1]); n=int(sys.argv[2]); NG=int(sys.argv[3]); random.seed(1)
deg=lambda t: 2*math.degrees(math.atan(float(Fr(t))))
best=None
for it in range(n):
    cfg=[]
    for o in leaf:
        t=random.uniform(deg(o[0]),deg(o[1])); ex=random.uniform(float(Fr(o[4])),float(Fr(o[5]))); ey=random.uniform(float(Fr(o[6])),float(Fr(o[7])))
        cfg.append([t,o[2],o[3],ex,ey])
    T,res,P,G=analyse(cfg,NG,verbose=False)
    mx=max(len(v) for v in P.values())
    print(it,'P3max',mx,'x',len(res[0]),'y',len(res[1]),flush=True)
