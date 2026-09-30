"""beta-profile of min L over the pocket-slide chart ball with collective block rotation fixed at beta.
usage: profile.py TAG rp ra_deg beta_list_deg [core=pocket|word] [nhop]"""
import sys, json, math, time, numpy as np
from charts import slide, POCKET, REF, LB
from chart import WORD
from explore import relabel, project, ext
from nlp import solve, N
U=4.675530093604550951634
fam=json.load(open('../data/family.json')); atl=json.load(open('../data/atlas_all.json'))
def curated():
    S=[f for f in fam if f['name'] in ('burns_F2','burns_f10c4','burns_f11c3')]
    ab=[f for f in fam if f['name'].startswith('atlas_')]
    S+=ab[:6]+[f for f in ab if f['name'] in ('atlas_0ee5120e35e16eb7','atlas_29874675d1617206','atlas_0281aa3a4b82b77a')]
    S+=[f for f in fam if f['name'].startswith('band')][::2]
    for pre in ('cen10','cen11'):
        S+=sorted([f for f in fam if f['name'].startswith(pre)],key=lambda f:f['L'])[:8]
    S+=[f for f in fam if f['name'].startswith('mirror')]
    seen={}
    for a in sorted(atl,key=lambda a:a['L']):
        k=round(a['L'],6)
        if a['L']<4.6901 and abs(a['L']-LB)>1e-6 and seen.get(k,0)<1:
            S.append(a); seen[k]=seen.get(k,0)+1
    return S
def curated_small():
    S=curated(); keep=[]; seen={}
    for f in S:
        nm=f['name']; k=nm.split(':')[0] if ':' in nm else nm.split('_')[0]
        lim={'burns':3,'atlas':5,'band10':3,'band11':3,'cen10':3,'cen11':3,'mirror':1}.get(k,1)
        if nm.startswith('atl4'):
            L=f['L']
            if not (L<4.6765 or 4.678<L<4.6792 or abs(L-4.68169)<1e-4 or abs(L-4.683014)<1e-4 or abs(L-4.683028)<1e-5 or abs(L-4.683507)<1e-5 or abs(L-4.683831)<1e-5 or abs(L-4.686381)<1e-5 or abs(L-4.68809)<1e-5): continue
            k=('atl%.4f'%L)
            lim=2 if L<4.6765 else 1
        if seen.get(k,0)<lim: keep.append(f); seen[k]=seen.get(k,0)+1
    return keep
if __name__=='__main__':
    tag=sys.argv[1]; rp=float(sys.argv[2]); ra=math.radians(float(sys.argv[3])); betas=[tuple(float(x) for x in b.split(':')) if ':' in b else (float(b),float(b)) for b in sys.argv[4].split(',')]
    core=WORD if (len(sys.argv)>5 and sys.argv[5]=='word') else POCKET; nhop=int(sys.argv[6]) if len(sys.argv)>6 else 8
    import os
    starts=curated_small() if os.environ.get('SB1_SMALL')=='1' else curated(); rng=np.random.default_rng(7)
    rel=[(f['name'],)+relabel(np.array(f['P']),f['L'],core)[:1]+(f['L'],) for f in starts]
    if os.environ.get('SB1_ALLG')=='1':
        from chart import chart_dist, d4
        for f in [a for a in atl if a['L']<4.6789][:12]:
            for g in range(8):
                P=np.array(f['P']); v,gg,m=chart_dist(P,f['L'],REF,core,0.1,math.radians(2),gs=[g]); Pg=d4(P,f['L'],g)
                from gauge import gauge as _gauge, pocket_spec as _ps
                _l,_g,_m,_b,_pv,_av=_gauge(P,f['L'],_ps(beta=(math.radians(-45),math.radians(45))),0.1,math.radians(1),gs=[g])
                if _av>5.0 or _pv*0.1>0.7: continue
                Q=np.zeros((N,3)); used=set()
                for i,c in enumerate(core): Q[c]=Pg[m[i]]; used.add(int(m[i]))
                for c,j in zip([c for c in range(N) if c not in core],[j for j in range(N) if j not in used]): Q[c]=Pg[j]
                rel.append(('%s_g%d'%(f['name'][:14],g),Q,f['L']))
    out=open('../runs/%s.jsonl'%tag,'a'); summ=open('../runs/%s.summary'%tag,'a')
    for bdeg in betas:
        b0,b1=math.radians(bdeg[0]),math.radians(bdeg[1]); b=0.5*(b0+b1); chart=slide(rp,ra,beta=(b0,b1),core=core)
        t0=time.process_time(); res=[]
        for nm,Q,L in rel:
            Qp,_=project(Q,chart)
            ts=time.process_time()
            try: r=solve(Qp,ext(Qp)+0.002,chart,beta0=b,rounds=3,maxiter=200)
            except Exception as e: continue
            rec=dict(beta=list(bdeg),rp=rp,ra=math.degrees(ra),start=nm,L=r['L'],ok=bool(r['ok']),viol=float(r['chart_viol']),t=time.process_time()-ts,X=r['X'].tolist())
            out.write(json.dumps(rec)+'\n'); res.append(rec)
        good=sorted([r for r in res if r['ok'] and r['viol']<1e-7],key=lambda r:r['L'])
        for h in range(nhop):
            if not good: break
            cur=good[h%min(3,len(good))]; Q=np.array(cur['X']); Q[:,:2]+=rng.normal(0,0.04,(N,2)); Q[:,2]+=rng.normal(0,math.radians(2),N)
            Qp,_=project(Q,chart); ts=time.process_time()
            try: r=solve(Qp,ext(Qp)+0.002,chart,beta0=b,rounds=3,maxiter=200)
            except Exception: continue
            rec=dict(beta=list(bdeg),rp=rp,ra=math.degrees(ra),start='hop<'+cur['start'][:20],L=r['L'],ok=bool(r['ok']),viol=float(r['chart_viol']),t=time.process_time()-ts,X=r['X'].tolist())
            out.write(json.dumps(rec)+'\n'); res.append(rec)
            if rec['ok'] and rec['viol']<1e-7: good=sorted(good+[rec],key=lambda r:r['L'])
        out.flush()
        g=good[0] if good else None
        line='beta=%s rp=%.3f ra=%.2f n=%d ok=%d minL-U=%s start=%s  cpu=%.0fs'%(('%+.2f'%bdeg[0]) if bdeg[0]==bdeg[1] else ('[%+.2f,%+.2f]'%bdeg),rp,math.degrees(ra),len(res),len(good),('%.4e'%(g['L']-U)) if g else 'nan',g['start'][:30] if g else '-',time.process_time()-t0)
        summ.write(line+'\n'); summ.flush(); print(line,flush=True)
        if g and g['L']<U-1e-9: summ.write('!!! BELOW U\n'); summ.flush()
