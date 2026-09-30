"""multistart min-L over a chart ball. usage: explore.py TAG CHARTSPEC NRAND SEED [NHOP]"""
import sys, json, math, time, numpy as np
from chart import chart_dist, d4, wrap90, WORD
from charts import *
from nlp import solve, check, N
U=4.675530093604550951634; T=4.675530093604551
fam=json.load(open('../data/family.json'))
import os
if os.environ.get('SB1_ATLAS','1')=='1': fam=fam+json.load(open('../data/atlas_all.json'))
def relabel(P,L,core):
    v,g,m=chart_dist(P,L,REF,core,0.1,math.radians(2)); Pg=d4(P,L,g)
    Q=np.zeros((N,3)); used=set()
    for i,c in enumerate(core): Q[c]=Pg[m[i]]; used.add(int(m[i]))
    rest=[j for j in range(N) if j not in used]; free=[c for c in range(N) if c not in core]
    for c,j in zip(free,rest): Q[c]=Pg[j]
    return Q,v
def project(Q,chart):
    Q=Q.copy(); ref=chart.ref
    by={}
    for (sq,a,cb,lo,hi) in chart.rows: by.setdefault(sq,[]).append((a,cb,lo,hi))
    # beta: mean block angle deviation
    bl=[sq for sq,rs in by.items() for (a,cb,lo,hi) in rs if a[2]==1 and cb!=0]
    for sq in by: Q[sq,2]=ref[sq,2]+wrap90(Q[sq,2]-ref[sq,2])
    beta=float(np.clip(np.mean([Q[s,2]-ref[s,2] for s in bl]) if bl else 0.0,*chart.beta))
    for sq,rs in by.items():
        d=Q[sq]-ref[sq]
        for (a,cb,lo,hi) in rs:
            t=a@d+cb*beta; tc=min(max(t,lo),hi)
            if tc!=t: d=d+a*(tc-t)/(a@a)
        Q[sq]=ref[sq]+d
    return Q,beta
def spec2chart(s):
    kind,rp,ra,b0,b1=s.split(',')[:5]; rp=float(rp); ra=math.radians(float(ra)); beta=(math.radians(float(b0)),math.radians(float(b1)))
    if kind=='piso': return iso(POCKET,rp,ra,BLOCKP,beta),POCKET
    if kind=='wiso': return iso(WORD,rp,ra,BLOCKW,beta),WORD
    if kind=='pslide': return slide(rp,ra,beta),POCKET
    if kind=='wslide': return slide(rp,ra,beta,core=WORD),WORD
    raise ValueError(kind)
def ext(X):
    from nlp import verts
    vx,vy,_,_=verts(X); return max(vx.max(),vy.max(),-vx.min(),-vy.min())
if __name__=='__main__':
    tag,spec,nrand,seed=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); nhop=int(sys.argv[5]) if len(sys.argv)>5 else 0
    chart,core=spec2chart(spec); rng=np.random.default_rng(seed)
    out=open('../runs/%s.jsonl'%tag,'w'); t0=time.time(); best=None
    starts=[]
    for f in fam:
        Q,v=relabel(np.array(f['P']),f['L'],core); starts.append((f['name'],Q,f['L']))
    base=[s for s in starts]
    for k in range(nrand):
        nm,Q,L=base[rng.integers(len(base))]; Q=Q.copy()
        Q[:,:2]+=rng.normal(0,0.03,(N,2)); Q[:,2]+=rng.normal(0,math.radians(1.5),N)
        starts.append(('rand%d<%s'%(k,nm[:20]),Q,L+0.02))
    res=[]
    for nm,Q,L in starts:
        Qp,b=project(Q,chart)
        try: r=solve(Qp,max(L,ext(Qp))+0.002,chart,beta0=b)
        except Exception as e: continue
        rec=dict(start=nm,L=r['L'],dL=r['L']-U,ok=bool(r['ok']),viol=float(r['chart_viol']),beta=math.degrees(r['beta']),
                 cont=float(r['cont']),worst=float(r['worst']),X=r['X'].tolist())
        out.write(json.dumps(rec)+'\n'); res.append(rec)
        if rec['ok'] and rec['viol']<1e-7 and (best is None or rec['L']<best['L']): best=rec
    # basin hopping from the best few
    good=sorted([r for r in res if r['ok'] and r['viol']<1e-7],key=lambda r:r['L'])[:5]
    for h in range(nhop):
        cur=good[h%len(good)] if good else None
        if cur is None: break
        Q=np.array(cur['X']); Q[:,:2]+=rng.normal(0,0.05,(N,2)); Q[:,2]+=rng.normal(0,math.radians(3),N)
        Qp,b=project(Q,chart)
        try: r=solve(Qp,ext(Qp)+0.002,chart,beta0=b)
        except Exception: continue
        rec=dict(start='hop%d'%h,L=r['L'],dL=r['L']-U,ok=bool(r['ok']),viol=float(r['chart_viol']),beta=math.degrees(r['beta']),cont=float(r['cont']),worst=float(r['worst']),X=r['X'].tolist())
        out.write(json.dumps(rec)+'\n')
        if rec['ok'] and rec['viol']<1e-7:
            if best is None or rec['L']<best['L']: best=rec
            if rec['L']<good[h%len(good)]['L']: good[h%len(good)]=rec
    nok=sum(1 for r in res if r['ok'] and r['viol']<1e-7)
    print('%s %s: n=%d ok=%d  minL-U=%.6e (start %s, beta %.3f deg)  cpu %.0fs'%(tag,spec,len(res),nok,best['L']-U if best else float('nan'),best['start'] if best else '-',best['beta'] if best else 0,time.process_time()))
    if best and best['L']<U-1e-9: print('!!! BELOW U')
