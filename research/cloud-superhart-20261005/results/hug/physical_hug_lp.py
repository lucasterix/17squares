"""NUMERISCH: feste physische Wandzahlen, ungebundene Bildgewichte.  Hug-Fassung (Cloud-Lauf 06.10.2026, aus\nanalysis/phys/tools/physical_frame_lp.py): ein Hug fixiert den Rahmen, alle Mid-Boxen = gebundene Box (6/5).

Kein positionsgebundener Mid-x-Schnitt. Die D4-Bildverteilung der ganzen
Packung wird durch ein explizites Wandzahlprofil ersetzt. Zunächst nur c=4.
"""
import argparse,json,os,pickle,sys,time,itertools
from pathlib import Path
from fractions import Fraction as F
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import numpy as np
import tbnb,sysbuild,capped_lp,geomlib
from kopt import OrbitSystem
from capped_lp import CappedLP
from interval_class_lp import IntervalClassLP

T=F('4675530093604551/1000000000000000');D=F(4,5);R=F(1499,1000)
class PhysicalLP(CappedLP):
    def sweep(self,iv,box,mirror,W,thr,K=3):
        if bool(box[4])!=mirror:return []
        bx=box[:4]
        if mirror:bx=(self.L-bx[1],self.L-bx[0],bx[2],bx[3])
        class SW:pass
        sw=SW();sw.S=self.Sm if mirror else self.S;sw.L=self.L
        rows=IntervalClassLP.sweep_iv(sw,iv,bx,W,thr,K)
        return [(v,(self.L-p[0],p[1],-p[2])) for v,p in rows] if mirror else rows

def images(box):
    x0,x1,y0,y1=box;positive=[]
    for _ in range(4):
        positive.append((x0,x1,y0,y1,False));x0,x1,y0,y1=T-y1,T-y0,x0,x1
    return positive+[(T-b[1],T-b[0],b[2],b[3],True) for b in positive]

def main():
    # Cloud-Lauf 06.10.2026 (HUG_PHYSISCHES_BLATT_BEWEIS.md): genau ein Hug (n=1), genau eine Eckklasse 'corner*' (n=3),
    # Mid-Klassen 'mid*' alle mit der gebundenen Box [6/5,T-6/5]x[0,D]; Wandzahlen je Mid-Klasse (Wände B,R,T,L) als JSON.
    ap=argparse.ArgumentParser();ap.add_argument('state');ap.add_argument('--counts',required=True,help='JSON {mid-Klasse: [B,R,T,L]}');ap.add_argument('--tag',required=True);ap.add_argument('--maxit',type=int,default=15);ap.add_argument('--budget',type=float,default=900);ap.add_argument('--all-base',action='store_true');ap.add_argument('--untie-limit',type=int,default=-1);ap.add_argument('--warm-state');a=ap.parse_args();a.wall_points=None;start=time.process_time();st=pickle.load(open(a.state,'rb'))
    cls=st['classes'];corners=[c for c in cls if c['name'].startswith('corner')];hugs=[c for c in cls if c['name'].startswith('hug')];mids=[c for c in cls if c['name'].startswith('mid')]
    assert len(corners)==1 and corners[0]['n']==3 and len(hugs)==1 and hugs[0]['n']==1 and hugs[0]['name'] in ('hugL','hugR')
    W6=F(6,5);assert all([F(v) for v in m['box']]==[W6,T-W6,F(0),D] for m in mids)
    counts=json.loads(a.counts);assert sorted(counts)==sorted(m['name'] for m in mids)
    missing_corner=0 if hugs[0]['name']=='hugL' else 1
    cap=[2,2,2,2];cap[3 if missing_corner==0 else 1]=3      # Wand neben der leeren Ecke (nicht die Hug-Wand): Kapazität 3
    tot=[sum(counts[m['name']][k] for m in mids) for k in range(4)]
    for m in mids:assert len(counts[m['name']])==4 and sum(counts[m['name']])==m['n'] and min(counts[m['name']])>=0
    assert all(t<=c for t,c in zip(tot,cap)),(tot,cap)
    tbnb.init_worker(str(S/'data'/('tbnb_'+st['meta']['fam'])))
    sourceclasses=[]
    for ci,c in enumerate(cls):
        if c['name'].startswith('int'):
            sourceclasses.append(dict(name=c['name'],n=c['n'],pieces=images(list(map(F,c['box']))),ivs=tbnb.fclass(c,st['width'])['intervals'],parent=ci))
    cornerboxes=[[0,D,0,D],[T-D,T,0,D],[T-D,T,T-D,T],[0,D,T-D,T]];cci=cls.index(corners[0]);civs=tbnb.fclass(corners[0],st['width'])['intervals']
    for k,box in enumerate(cornerboxes):
        if k!=missing_corner:sourceclasses.append(dict(name='corner'+str(k),n=1,pieces=[tuple(box)+(mirror,) for mirror in [False,True]],ivs=civs,parent=cci))
    hug=hugs[0];sourceclasses.append(dict(name=hug['name'],n=1,pieces=[tuple(map(F,hug['box']))+(False,)],ivs=tbnb.fclass(hug,st['width'])['intervals'],parent=cls.index(hug)))
    wallboxes=[[W6,T-W6,0,D],[T-D,T,W6,T-W6],[W6,T-W6,T-D,T],[0,D,W6,T-W6]]
    for m in mids:
        mi=cls.index(m);mivs=tbnb.fclass(m,st['width'])['intervals']
        for k,(n,box) in enumerate(zip(counts[m['name']],wallboxes)):
            if n:sourceclasses.append(dict(name=m['name']+'.w'+str(k),n=n,pieces=[tuple(box)+(mirror,) for mirror in [False,True]],ivs=mivs,parent=mi))
    sourceclasses.sort(key=lambda c:(c['name'].startswith('corner'),-c['n']));classes=[dict(name=c['name'],n=c['n'],boxes=[tuple(float(v) for v in b[:4])+(b[4],ci) for b in c['pieces']],mirrors=(False,True),ivs=c['ivs']) for ci,c in enumerate(sourceclasses)]
    ivs=civs
    pts=list(st['cg_orbits'])+list(st.get('new_points',[]));base,_,_=sysbuild.build_system(tbnb.G['S'],pts,st['rules']);ws=st['vertex']['w'];orbits=[];parents=[]
    active=[oi for oi,ob in enumerate(base.orbits) if ws[oi]>1e-9 or (a.all_base and oi<st['nbase'])]
    untied=set(active if a.untie_limit<0 else sorted(active,key=lambda oi:ws[oi]*base.cost[oi],reverse=True)[:a.untie_limit])
    for oi,ob in enumerate(base.orbits):
        if ws[oi]<=1e-9 and not(a.all_base and oi<st['nbase']):continue
        if oi not in untied:orbits.append(ob);parents.append([oi,-1])
        else:
            for j,im in enumerate(ob['images']):orbits.append(dict(kind=ob['kind'],images=[im],k=ob['k'],coeffs=ob['coeffs'],masks=ob['masks'],budget=ob['budget']));parents.append([oi,j])
    system=OrbitSystem(base.xy,orbits);xy=base.xy.copy();xy[:,0]=float(T)-xy[:,0];mirrored=OrbitSystem(xy,orbits)
    if a.wall_points:
        from wall_point_lp import WallPointLP
        pointdata=json.loads(Path(a.wall_points).read_text());lp=WallPointLP(system,mirrored,float(T),classes,ivs,pointdata['points']);parents.extend([[-1,k] for k in range(len(pointdata['points']))])
    else:lp=PhysicalLP(system,mirrored,float(T),classes,ivs)
    lp.h.setOptionValue('presolve','choose');mu=np.asarray(st['vertex']['mu']);seen=set();batch=[]
    if os.environ.get('PHYSICAL_LARGE_CAP','0')=='1':lp.relax(factor=10.)
    def contains(cl,p):
        return any(bool(p[2]<0)==b[4] and b[0]-1e-12<=p[0]<=b[1]+1e-12 and b[2]-1e-12<=p[1]<=b[3]+1e-12 for b in cl['boxes'])
    for ri,(_,p0,b0) in enumerate(st['placements']):
        if ri>=len(mu) or mu[ri]<=1e-6*max(1.,float(mu.max())):continue
        for transform,sg in geomlib.D4:
            x,y=transform(p0[0],p0[1]);p=(x,y,sg*p0[2])
            for j,cl in enumerate(classes):
                if not contains(cl,p):continue
                iv=min(cl['ivs'],key=lambda iv:abs(iv['theta']-abs(p[2])));pp=(x,y,(1 if p[2]>=0 else -1)*iv['theta']);key=(j,*[round(float(x),12) for x in pp])
                if key not in seen:seen.add(key);batch.append((j,pp,iv['b']))
    rng=np.random.default_rng(922)
    if a.warm_state:
        warm=pickle.load(open(a.warm_state,'rb'));lookup={cl['name']:i for i,cl in enumerate(classes)}
        for ci,p,b in warm['placements']:
            j=lookup.get(warm['classes'][ci]['name'])
            if j is not None and contains(classes[j],p):
                key=(j,*[round(float(x),12) for x in p])
                if key not in seen:seen.add(key);batch.append((j,p,b))
    for j,cl in enumerate(classes):
        for box in cl['boxes']:
            for _ in range(35):
                iv=cl['ivs'][rng.integers(len(cl['ivs']))];r=iv['rf'];x0,x1,y0,y1=max(r,box[0]),min(float(T)-r,box[1]),max(r,box[2]),min(float(T)-r,box[3])
                if x0<=x1 and y0<=y1:batch.append((j,(rng.uniform(x0,x1),rng.uniform(y0,y1),(-1 if box[4] else 1)*iv['theta']),iv['b']))
    lp.add_rows(batch);need=classes[0]['n'];capped_lp.FAST_SEP=False;capped_lp.EARLY_OPEN_ENABLED=True;os.environ['EARLY_OPEN']=os.environ.get('PHYS_EARLY_OPEN','0.001');os.environ['EARLY_OPEN_IT']='3'
    print('SETUP '+json.dumps(dict(columns=lp.K,warm_rows=len(batch),classes=[(c['name'],c['n']) for c in classes],need=need,cpu=time.process_time()-start)),flush=True)
    # Quellgewichte liefern eine zulässige symmetrische Startbasis. Bei festen
    # Gewichten presolviert HiGHS auf wenige freie Klassenminima. Danach werden
    # die Bildgewichte freigegeben; die mathematische Zielmenge bleibt dieselbe.
    normal_ci=sourceclasses[0]['parent'];normal=float(st['vertex']['G'][st['order'].index(normal_ci)])
    seed=np.asarray([ws[oi]/normal if oi>=0 else 0. for oi,j in parents],dtype=float)
    idx=np.arange(lp.K,dtype=np.int32)
    if float(seed.max())<lp.wmax and float(lp.S.cost@seed)<lp.cap:      # Startbasis nur Hilfe (Cloud 06.10.: sonst ohne)
        lp.h.changeColsBounds(lp.K,idx,seed,seed);lp._dirty=True
        seed_obj=lp.solve()
    else:
        seed_obj=None;lp.status='seed_out_of_bounds'
    if lp.status!='Optimal':
        print('FIXED_SEED_SKIPPED '+json.dumps(dict(status=lp.status)),flush=True)  # F/schranke 05.10.: Startbasis nur Hilfe; ohne sie weiter
    print('FIXED_SEED '+json.dumps(dict(M=seed_obj,cpu=time.process_time()-start)),flush=True)
    lp.h.changeColsBounds(lp.K,idx,np.zeros(lp.K),np.full(lp.K,lp.wmax));lp._dirty=True;lp.h.setOptionValue('presolve','off')
    if os.environ.get('PHYSICAL_PRIMAL','0')=='1':
        lp.h.setOptionValue('simplex_strategy',4)
        lp.h.setOptionValue('dual_simplex_cost_perturbation_multiplier',1.0);lp._nopert=False
    try:status,M,info=capped_lp.run_capped(lp,need,maxit=a.maxit,strides=(32,8,1),eps_split=None,t_budget=a.budget,verbose=True,every=1,cap_rows=1800,stall_it=5,purge_min=100000000)
    except capped_lp.LPTimeout as exc:status='LP_TIMEOUT';M=lp._last_obj;info=dict(error=str(exc),value_is_current_optimum=False)
    sol=lp.h.getSolution();lam=abs(float(sol.row_dual[0]));at=np.nonzero(lp.w>=lp.wmax*(1-1e-3))[0];bound_dual=float(np.abs(np.asarray(sol.col_dual)[at]).max()) if len(at) else 0.
    out=dict(type='physical_frame_lp_pilot_v1',evidence='NUMERISCH',source=a.state,counts=counts,wall_capacity=cap,hug=hugs[0]['name'],missing_physical_corner=missing_corner,status=status,M=float(M),need=need,sampled_lower_gap=float(M-need) if status!='LP_TIMEOUT' else None,cap=lp.cap,wmax=lp.wmax,cap_dual=lam,max_active_weight_bound_dual=bound_dual,binding=bool(lp.binding()),untie_limit=a.untie_limit,wall_points=a.wall_points,classes=[dict(name=c['name'],n=c['n'],pieces=[[str(v) if not isinstance(v,bool) else v for v in p] for p in c['pieces']]) for c in sourceclasses],columns=lp.K,rows=lp.nrows,cpu=time.process_time()-start,info=info,whole_test_node_closed=False)
    assert all(c.isalnum() or c in '_-' for c in a.tag)
    pickle.dump(dict(report=out,classes=classes,sourceclasses=sourceclasses,parents=parents,placements=lp.placements,vertex=dict(w=lp.w,G=lp.G,mu=lp.mu,M=M),source=a.state),open(S/'state'/(a.tag+'.pkl'),'wb'));(S/'data'/(a.tag+'.json')).write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps({k:v for k,v in out.items() if k!='classes'}),flush=True)
if __name__=='__main__':main()
