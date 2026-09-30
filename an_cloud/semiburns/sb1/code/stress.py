"""Random stress test of a chart ball: uniform random core poses in the chart box (random beta in I_beta), free squares
placed at random in their family slots (random angles), then SLSQP min L. usage: stress.py TAG rp ra b0 b1 n seed"""
import sys, json, math, time, numpy as np
from charts import slide, REF
from explore import project, ext
from nlp import solve, N
U=4.675530093604550951634
SLOTS={0:((3.157,3.185),(4.000,4.184)),1:((2.410,2.567),(1.440,1.651)),2:((1.310,1.377),(3.273,3.317)),5:((3.175,3.185),(0.500,0.509)),
       6:((3.958,4.185),(2.829,3.184)),7:((0.500,0.707),(2.380,2.550)),8:((4.169,4.185),(3.857,4.184)),12:((1.731,2.065),(0.500,0.802)),15:((0.500,0.521),(4.112,4.185))}
tag,rp,ra,b0,b1,n,seed=sys.argv[1],float(sys.argv[2]),math.radians(float(sys.argv[3])),math.radians(float(sys.argv[4])),math.radians(float(sys.argv[5])),int(sys.argv[6]),int(sys.argv[7])
chart=slide(rp,ra,beta=(b0,b1)); rng=np.random.default_rng(seed)
out=open('../runs/%s.jsonl'%tag,'a'); best=None; t0=time.process_time(); nok=0
for k in range(n):
    beta=rng.uniform(b0,b1); Q=REF.copy()
    for (sq,a,cb,lo,hi) in chart.rows:
        pass
    # core: random point of the chart box (rows are per-square orthonormal pairs + angle)
    by={}
    for (sq,a,cb,lo,hi) in chart.rows: by.setdefault(sq,[]).append((a,cb,lo,hi))
    for sq,rows in by.items():
        d=np.zeros(3)
        for (a,cb,lo,hi) in rows:
            t=rng.uniform(lo,hi)
            if a[2]==1: d[2]=t-cb*beta
            else: d[:2]+=a[:2]*t      # orthonormal position rows
        Q[sq]=REF[sq]+d
    for q,(xr,yr) in SLOTS.items():
        Q[q,0]=rng.uniform(*xr); Q[q,1]=rng.uniform(*yr); Q[q,2]=REF[q,2]+rng.normal(0,math.radians(5))
    Qp,b=project(Q,chart)
    try: r=solve(Qp,ext(Qp)+0.002,chart,beta0=beta,rounds=3,maxiter=200)
    except Exception: continue
    rec=dict(k=k,L=r['L'],ok=bool(r['ok']),viol=float(r['chart_viol']),beta=math.degrees(r['beta']),X=r['X'].tolist())
    out.write(json.dumps(rec)+'\n')
    if rec['ok'] and rec['viol']<1e-7:
        nok+=1
        if best is None or rec['L']<best['L']: best=rec
out.flush()
import collections
print('%s rp=%.3f ra=%.2f beta=[%.1f,%.1f] n=%d ok=%d minL-U=%.4e (k=%s beta %.2f) cpu=%.0fs'%(tag,rp,math.degrees(ra),math.degrees(b0),math.degrees(b1),n,nok,(best['L']-U) if best else float('nan'),best['k'] if best else '-',best['beta'] if best else 0,time.process_time()-t0),flush=True)
