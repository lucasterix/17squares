"""NUMERISCH: endliche gekoppelte Auswahl im bekannten Burns-Fenster.

Jede feste Kapazität-eins-Gruppe liefert genau eine Pose. Ihre eigene
vollständige Bandladung wird bepreist; die sieben freien Restquadrate
erhalten die ursprünglichen Klassenminima. Float-Paarkonflikte bleiben
hier ausdrücklich numerisch. Kein Ergebnis ist ein ganzer Testknoten.
"""
import argparse, json, os, pickle, sys, time
from fractions import Fraction as F
from pathlib import Path
import numpy as np
import highspy
from scipy.sparse import csr_array

S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import tbnb,sysbuild,capped_lp
from kopt import OrbitSystem
from tied_lp import TiedCappedLP
from interval_lp import make_intervals
from class_pose_cover import T,H
from export_pose_charge_group import band_pieces

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--tag',required=True)
    ap.add_argument('--mip-seconds',type=float,default=60)
    ap.add_argument('--weights-state',default='state/charge_grid_0_allneighbours_union.pkl')
    ap.add_argument('--reuse-free-minima',action='store_true')
    a=ap.parse_args();start=time.process_time()
    st=pickle.load(open('state/f10_c3_r.2.4.3_I0.pkl','rb'))
    opt=pickle.load(open(a.weights_state,'rb'))
    guide=json.load(open('data/charge_grid_0_allneighbours_guide.json'))
    grid=json.load(open('data/charge_grid_0_exact_full.json'))
    free=[1,6,7,8,9,15,16];fixed=[i for i in range(17) if i not in free]
    tbnb.init_worker(str(S/'data'/('tbnb_'+st['meta']['fam'])))
    base,_,_=sysbuild.build_system(tbnb.G['S'],st['cg_orbits']+st.get('new_points',[]),st['rules'])
    nz=np.flatnonzero(opt['vertex']['w']>0)
    system=OrbitSystem(base.xy,[base.orbits[int(opt['active'][i])] for i in nz])
    w=opt['vertex']['w'][nz];W={i:float(v) for i,v in enumerate(w)}
    classes=[tbnb.fclass(c,st['width']) for c in st['classes']]
    lp=TiedCappedLP(system,tbnb.LF,classes)
    if a.reuse_free_minima:
        report=json.load(open(Path('data',Path(a.weights_state).stem+'.json')))
        vals=report['optimized']['minima'];bylabel=dict(zip(opt['order'],vals));gamma=[None]*len(classes)
        for l in free:
            ci=guide['selected_assignment'][l][0]
            source=next(s for s in opt['source_slots'] if s['label']==l)
            assert source['full_source_class'] and source['source_class']==ci
            if gamma[ci] is not None:assert abs(gamma[ci]-bylabel[l])<1e-8
            gamma[ci]=bylabel[l]
    else:gamma=[float(lp._class_min(cl,W,1)) for cl in classes]
    rest=sum(gamma[guide['selected_assignment'][i][0]] for i in free)
    cost=float(system.cost@w);threshold=cost-rest
    chain=make_intervals(F(0),H,F(st['width']))
    # Preserve the angular upper endpoint before the LP overwrites 'b'.
    for iv in chain:iv['tb']=iv['b']
    helper=TiedCappedLP(system,tbnb.LF,[dict(n=1,name='mesh',box=[0.,float(T),0.,float(T)],intervals=chain)])
    records=[];specs=[];owners=[]
    for label in fixed:
        for pose in guide['slot_choices'][label]:
            owner=len(records);records.append(dict(label=label,pose=pose))
            for box,lo,hi in band_pieces(st['classes'][pose[0]],[pose],grid['grid'],grid['angle_bounds']):
                ivs=[iv for iv in chain if iv['a']<=hi and lo<=iv['tb']]
                assert ivs
                specs.append((tuple(map(float,box)),ivs,1e300,1));owners.append(owner)
    outs=capped_lp._grouped_sweeps(helper,specs,W)
    minima=np.full(len(records),np.inf)
    for owner,out in zip(owners,outs):
        minima[owner]=min(minima[owner],capped_lp._min_of(out))
    assert np.all(np.isfinite(minima))
    for r,v in zip(records,minima):r['minimum']=float(v)
    print('PRICED '+json.dumps(dict(poses=len(records),pieces=len(specs),cost=cost,
          rest_minimum=rest,fixed_budget=threshold,cpu=time.process_time()-start)),flush=True)
    dom=json.load(open('data/charge_grid_0_fixed_hug_domains.json'))
    assert dom['class_counts']==[c['n'] for c in st['classes']]
    lookup={tuple(v):i for i,v in enumerate(dom['pose_classes'])}
    indices=[lookup[tuple(r['pose'])] for r in records]
    graph=np.load('state/charge_grid_0_fixed_hug_graph.npz')['graph']
    local=graph[np.ix_(indices,indices)]
    labels=np.asarray([r['label'] for r in records]);K=len(records)
    ii=[];jj=[];vv=[];lb=[];ub=[]
    def row(ids,low,high,values=None):
        i=len(lb);lb.append(low);ub.append(high);ii.extend([i]*len(ids));jj.extend(ids)
        vv.extend([1.]*len(ids) if values is None else values)
    for label in fixed:row(np.flatnonzero(labels==label).tolist(),1.,1.)
    edgei,edgej=np.nonzero(np.triu(local,1)&(labels[:,None]!=labels[None,:]))
    for i,j in zip(edgei,edgej):row([int(i),int(j)],-highspy.kHighsInf,1.)
    # Numeric-only pool cuts are labelled as such until every component
    # independently passes its rational checks.
    poolcuts=[]
    for changed in fixed:
        ids=[i for i,r in enumerate(records) if r['label']==changed or
             r['pose']==guide['selected_assignment'][r['label']]]
        row(ids,-highspy.kHighsInf,9.);poolcuts.append(ids)
    mat=csr_array((vv,(ii,jj)),shape=(len(lb),K))
    h=highspy.Highs();h.setOptionValue('output_flag',False);h.setOptionValue('threads',1)
    h.setOptionValue('solver','simplex');h.addVars(K,np.zeros(K),np.ones(K))
    h.changeColsCost(K,np.arange(K,dtype=np.int32),minima)
    h.addRows(len(lb),np.asarray(lb),np.asarray(ub),len(mat.data),mat.indptr[:-1].astype(np.int32),mat.indices.astype(np.int32),mat.data)
    h.setOptionValue('time_limit',30.);h.run();status=h.getModelStatus()
    lpout=dict(status=h.modelStatusToString(status),minimum=h.getObjectiveValue(),
               surplus=h.getObjectiveValue()-threshold)
    if status==highspy.HighsModelStatus.kOptimal:
        x=np.asarray(h.getSolution().col_value)
        lpout.update(positive_columns=int(np.count_nonzero(x>1e-8)),
                     row_dual=h.getSolution().row_dual,
                     column_dual=h.getSolution().col_dual)
    print('LP '+json.dumps({k:v for k,v in lpout.items() if not k.endswith('dual')}),flush=True)
    mip=dict(status='not_run')
    if status==highspy.HighsModelStatus.kOptimal and lpout['surplus']<=cost*1e-5 and a.mip_seconds>0:
        h.changeColsIntegrality(K,np.arange(K,dtype=np.int32),np.full(K,highspy.HighsVarType.kInteger))
        h.setOptionValue('solver','choose');h.setOptionValue('time_limit',h.getRunTime()+a.mip_seconds)
        h.run();ms=h.getModelStatus();sx=np.asarray(h.getSolution().col_value)
        chosen=np.flatnonzero(sx>.5).tolist()
        mip=dict(status=h.modelStatusToString(ms),minimum=h.getObjectiveValue(),
                 lower_bound=h.getInfo().mip_dual_bound,nodes=h.getInfo().mip_node_count,
                 chosen=chosen,chosen_poses=[records[i] for i in chosen],
                 surplus=h.getObjectiveValue()-threshold,actual_packing=False)
    out=dict(type='finite_local_pose_choice_charge_pilot_v1',evidence='NUMERISCH',
             weights_state=a.weights_state,free_labels=free,fixed_labels=fixed,
             original_class_minima=gamma,cost=cost,rest_minimum=rest,
             fixed_budget=threshold,pose_minima=records,lp=lpout,mip=mip,
             pair_conflicts=len(edgei),conditional_pool_cuts='NUMERISCH',
             cpu=time.process_time()-start,whole_test_node_closed=False)
    Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2))
    np.savez_compressed(Path('state',a.tag+'_lp.npz'),row_lower=lb,row_upper=ub,
                        row_starts=mat.indptr,columns=mat.indices,values=mat.data,
                        objective=minima,global_pose_indices=indices)
    print('RESULT '+json.dumps({k:v for k,v in out.items() if k not in ['pose_minima','lp']}),flush=True)

if __name__=='__main__':main()
