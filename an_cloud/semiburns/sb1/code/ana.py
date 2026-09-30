import sys, json, math, numpy as np, collections
from charts import REF, POCKET
U=4.675530093604550951634; LB=4.67764829496513302
R=[json.loads(l) for l in open('../runs/%s.jsonl'%sys.argv[1])]
ok=[r for r in R if r['ok'] and r['viol']<1e-7]
print('n=%d ok=%d'%(len(R),len(ok)))
h=collections.Counter()
for r in ok:
    d=r['L']-LB; h['<-1e-6' if d<-1e-6 else ('~LB' if d<1e-6 else ('<1e-3' if d<1e-3 else ('<1e-2' if d<1e-2 else '>=1e-2')))]+=1
print(dict(h))
ok.sort(key=lambda r:r['L'])
for r in ok[:int(sys.argv[2]) if len(sys.argv)>2 else 5]:
    X=np.array(r['X']); da=[math.degrees((X[q,2]-REF[q,2]+math.pi/4)%(math.pi/2)-math.pi/4) for q in POCKET]
    print('L-LB=%+.3e start=%s beta=%.2f dth(pocket)=%s'%(r['L']-LB,r['start'][:25],r['beta'],' '.join('%.2f'%a for a in da)))
