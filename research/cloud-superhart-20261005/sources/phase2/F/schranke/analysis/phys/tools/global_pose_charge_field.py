"""NUMERISCH: vollständige Posebepreisung, individuelle D4-Ladungsfaltung.

Geometrische Variablen bleiben unverändert. Nur die D4-invariante
Einzelladung identischer Kachelorbits wird gemeinsam berechnet. Die
Intervallkette wird vollständig durchlaufen; Ergebnisse werden gestreamt.
"""
import argparse,hashlib,json,os,pickle,sys,time
from fractions import Fraction as F
from pathlib import Path
import numpy as np
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import tbnb,sysbuild
from kopt import OrbitSystem
from tied_lp import TiedCappedLP
from interval_lp import make_intervals
from class_pose_cover import T,H

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--weights-state',required=True)
    ap.add_argument('--class-minima',required=True);ap.add_argument('--tag',required=True)
    ap.add_argument('--domains',default='data/charge_grid_0_fixed_hug_domains.json')
    ap.add_argument('--domain-pieces',action='store_true');a=ap.parse_args();start=time.process_time()
    opt=pickle.load(open(a.weights_state,'rb'));st=pickle.load(open(opt['source'],'rb'))
    report=json.load(open(a.class_minima));assert report['weights_state']==a.weights_state
    gamma=report['original_class_minima'];assert len(gamma)==len(st['classes']) and all(g is not None for g in gamma)
    d=json.load(open(a.domains));grid=json.load(open('data/charge_grid_0_exact_full.json'));N=grid['grid'];angles=[[F(x) for x in ab] for ab in grid['angle_bounds']]
    assert d['class_counts']==[c['n'] for c in st['classes']]
    for i in range(9):assert [-angles[i][1],-angles[i][0]]==angles[17-i]
    tbnb.init_worker(str(S/'data'/('tbnb_'+st['meta']['fam'])))
    base,_,_=sysbuild.build_system(tbnb.G['S'],st['cg_orbits']+st.get('new_points',[]),st['rules'])
    nz=np.flatnonzero(opt['vertex']['w']>0);system=OrbitSystem(base.xy,[base.orbits[int(opt['active'][i])] for i in nz])
    w=opt['vertex']['w'][nz];W={i:float(v) for i,v in enumerate(w)};cost=float(system.cost@w)
    assert abs(cost-report['cost'])<1e-7
    chain=make_intervals(0,H,F(st['width']))
    for iv in chain:iv['tb']=iv['b']
    helper=TiedCappedLP(system,tbnb.LF,[dict(n=1,name='mesh',box=[0.,float(T),0.,float(T)],intervals=chain)])
    keys=[];boxes=[];spans=[];mapping=[];lookup={}
    for pv,parts in zip(d['pose_classes'],d['pose_pieces']):
        ci,ab,x,y=pv;indices=[]
        if not a.domain_pieces:parts=[[[T*x/N,T*(x+1)/N],[T*y/N,T*(y+1)/N],angles[ab]]]
        for piece in parts:
            (x0,x1),(y0,y1),(lo,hi)=[[F(v) for v in axis] for axis in piece]
            assert lo>=0 or hi<=0,'piece must not mix positive and negative tilt'
            if lo<0:x0,x1=T-x1,T-x0;lo,hi=-hi,-lo
            orbit=[(x0,x1,y0,y1),(T-x1,T-x0,T-y1,T-y0),(T-y1,T-y0,x0,x1),(y0,y1,T-x1,T-x0)]
            bbox=min(orbit);key=(lo,hi)+bbox
            if key not in lookup:
                lookup[key]=len(keys);keys.append(key);spans.append((lo,hi));boxes.append(tuple(map(float,bbox)))
            indices.append(lookup[key])
        mapping.append(indices)
    jobs=[]
    for iv in chain:
        ids=[i for i,(lo,hi) in enumerate(spans) if iv['a']<=hi and lo<=iv['tb']]
        jobs.append(ids)
    minima=np.full(len(keys),np.inf)
    print('SETUP '+json.dumps(dict(physical_pose_variables=len(mapping),independent_charge_orbits=len(keys),
      interval_sweeps=sum(map(len,jobs)),nonzero_weights=len(nz),cpu=time.process_time()-start)),flush=True)
    for k,(iv,ids) in enumerate(zip(chain,jobs)):
        for i in ids:
            for value,_ in helper.sweep(iv,boxes[i],False,W,1e300,1):
                if value<minima[i]:minima[i]=float(value)
        if k%100==0:print('INTERVAL '+json.dumps(dict(interval=k,cpu=time.process_time()-start)),flush=True)
    records=[];empty=[]
    for pv,keyindices in zip(d['pose_classes'],mapping):
        value=min((minima[i] for i in keyindices),default=np.inf)
        if not np.isfinite(value):empty.append(pv)
        else:records.append(dict(pose=pv,minimum=float(value),charge_orbits=keyindices))
    out=dict(type='full_domain_piece_pose_charge_field_numerical_v1' if a.domain_pieces else 'full_raw_pose_charge_field_numerical_v1',evidence='NUMERISCH',weights_state=a.weights_state,
       original_classes=st['classes'],original_class_profile=[c['n'] for c in st['classes']],
       original_class_minima=gamma,cost=cost,pose_minima=records,empty_pose_variables=empty,
       T=str(T),grid=N,angle_bounds=grid['angle_bounds'],domains=a.domains,domains_sha256=hashlib.sha256(Path(a.domains).read_bytes()).hexdigest(),domain_pieces=a.domain_pieces,
       charge_orbits=[dict(key=list(map(str,key)),minimum=None if not np.isfinite(minima[i]) else float(minima[i])) for i,key in enumerate(keys)],
       original_variables=len(mapping),unique_charge_evaluations=len(keys),cpu=time.process_time()-start,
       whole_test_node_closed=False)
    Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2))
    print('RESULT '+json.dumps({k:v for k,v in out.items() if k not in ['pose_minima','charge_orbits','original_classes','angle_bounds']}),flush=True)

if __name__=='__main__':main()
