"""Per-direction cost in the full 17-square problem: pin ONE chart row of SB-rec at a value t (others free within
SB-rec), minimise L (SLSQP, Burns-family starts). Output min L - L_B per (row, t). FLOAT."""
import sys, json, math, time, numpy as np
from charts import slide, REF, LB, POCKET
from explore import relabel, project, ext
from nlp import solve, Chart
U=4.675530093604550951634
fam=json.load(open('../data/family.json'))
names=['burns_F2','burns_f10c4','burns_f11c3']
starts=[f for f in fam if f['name'] in names]
rel=[(f['name'],relabel(np.array(f['P']),f['L'],POCKET)[0]) for f in starts]
base=slide(0.15,math.radians(2),beta=(math.radians(-6),math.radians(3)))
out=open('../runs/rates2.jsonl','w'); t0=time.process_time()
tests=[]
for r_idx,(sq,a,cb,lo,hi) in enumerate(base.rows):
    if a[2]==1:   # angle row
        vals=[math.radians(v) for v in (-2,2)]
    else:
        slot = (hi-lo)>0.31   # slide rows have wide intervals
        vals=[] if slot else [-0.05,0.05]
    for v in vals: tests.append((r_idx,v))
done=set()
import os
if os.path.exists('../runs/rates_part1.jsonl'):
    for l in open('../runs/rates_part1.jsonl'):
        r=json.loads(l); done.add((r['row'],round(r['val'],6)))
for (r_idx,v) in tests:
    if (r_idx,round(math.degrees(v) if base.rows[r_idx][1][2]==1 else v,6)) in done: continue
    rows=list(base.rows); sq,a,cb,lo,hi=rows[r_idx]
    if a[2]==1:  # angle rows are relative to beta for block squares: pin the ABSOLUTE deviation instead via beta-free row
        rows[r_idx]=(sq,a,0.0,v,v)
    else: rows[r_idx]=(sq,a,cb,v,v)
    ch=Chart(REF,rows,base.beta); best=None
    for nm,Q in rel:
        Qp,b=project(Q,ch)
        try: r=solve(Qp,ext(Qp)+0.002,ch,beta0=b,rounds=3,maxiter=200)
        except Exception: continue
        if r['ok'] and r['chart_viol']<1e-7 and (best is None or r['L']<best[0]): best=(r['L'],nm)
    kind='ang' if a[2]==1 else ('slide' if (hi-lo)>0.31 else 'pos')
    dirn='x' if (a[0]==1 and a[1]==0) else ('y' if (a[0]==0 and a[1]==1 and a[2]==0) else ('th' if a[2]==1 else 'uv'))
    rec=dict(sq=int(sq),row=r_idx,kind=kind,dir=dirn,val=(math.degrees(v) if kind=='ang' else v),dL=(best[0]-LB) if best else None,start=best[1] if best else None)
    out.write(json.dumps(rec)+'\n'); out.flush()
print('rates done: %d tests cpu=%.0fs'%(len(tests),time.process_time()-t0))
