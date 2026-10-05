"""NUMERISCH: kostengünstigeres Gewicht bei erhaltenem primärem LP-Wert.

Danach vollständige Winkel-/Stückminima. Ein physisches Profil ist noch
kein ganzer Testknoten; G2 benötigt einen gesonderten exakten Export.
"""
import os,sys,pickle,json,time,argparse
from pathlib import Path
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import numpy as np,highspy,tbnb,sysbuild
from kopt import OrbitSystem
from physical_frame_lp import PhysicalLP,T
from wall_point_lp import WallPointLP
def main():
    ap=argparse.ArgumentParser();ap.add_argument('state');ap.add_argument('--tag',required=True);ap.add_argument('--slack',type=float,default=.002);ap.add_argument('--all-columns',action='store_true');a=ap.parse_args();start=time.process_time();st=pickle.load(open(a.state,'rb'));src=pickle.load(open(st['source'],'rb'));tbnb.init_worker(str(S/'data'/('tbnb_'+src['meta']['fam'])));base,_,_=sysbuild.build_system(tbnb.G['S'],list(src['cg_orbits'])+list(src.get('new_points',[])),src['rules']);orbits=[]
    for oi,j in st['parents']:
        if oi<0:continue
        ob=base.orbits[oi].copy()
        if j>=0:ob['images']=[ob['images'][j]]
        orbits.append(ob)
    system=OrbitSystem(base.xy,orbits);xy=base.xy.copy();xy[:,0]=float(T)-xy[:,0];mirrored=OrbitSystem(xy,orbits);classes=st['classes'];ivs=classes[0]['ivs'];points=st['report'].get('wall_points')
    lp=WallPointLP(system,mirrored,float(T),classes,ivs,json.loads(Path(points).read_text())['points']) if points else PhysicalLP(system,mirrored,float(T),classes,ivs)
    factor=st['report'].get('cap',120)/lp.cap
    if factor!=1:lp.relax(factor)
    # Ein Budgetstopp kann noch unoptimierte Schnitte angehängt haben. Die
    # letzte Dualvektorlänge bindet genau die im gespeicherten Optimum gelösten
    # Zeilen. Der vollständige geometrische Minimatest bleibt davon unabhängig.
    nsolved=min(len(st['vertex']['mu']),len(st['placements']));P=st['placements'][:nsolved];lp.add_rows(P);target=float(st['vertex']['M'])+a.slack
    obj=np.r_[lp.S.cost,[0.]+[-cl['n'] for cl in classes[1:]]];idx=np.nonzero(obj)[0].astype(np.int32);lp.h.addRow(-highspy.kHighsInf,target,len(idx),idx,obj[idx]);lp.h.changeColsCost(len(classes),np.arange(lp.K,lp.K+len(classes),dtype=np.int32),np.zeros(len(classes)))
    w=np.asarray(st['vertex']['w'],float);assert len(w)==lp.K;seed=w*(1+1e-5);ids=np.arange(lp.K,dtype=np.int32);lp.h.changeColsBounds(lp.K,ids,seed,seed);lp.h.setOptionValue('presolve','choose');lp._dirty=True
    print('SETUP '+json.dumps(dict(columns=lp.K,positive_weights=int((w>0).sum()),solved_rows=nsolved,omitted_unsolved_tail=len(st['placements'])-nsolved,primary_target=target)),flush=True)
    lp.solve()
    if lp.status!='Optimal':raise RuntimeError('saved weight is not feasible on claimed solved rows')
    hi=np.full(lp.K,lp.wmax)
    if not a.all_columns:hi[w==0]=0.
    lp.h.changeColsBounds(lp.K,ids,np.zeros(lp.K),hi);lp._dirty=True;lp.h.setOptionValue('presolve','choose');cost=lp.solve();assert lp.status=='Optimal'
    primary=float(lp.S.cost@lp.w-sum(cl['n']*g for cl,g in zip(classes[1:],lp.G[1:])));assert primary<=target+1e-5
    print('MIN_COST '+json.dumps(dict(cost=float(cost),primary_value=primary,cpu=time.process_time()-start)),flush=True)
    ok,surplus,mins=lp.true_check();out=dict(type='physical_min_cost_weight_check_v1',evidence='NUMERISCH',source=a.state,primary_target=target,primary_value=primary,cost=float(cost),check_relative_surplus_bound=float(surplus),minimum_report_kind='full_minima' if ok else 'possibly_coarse_upper_bounds',minima=list(map(float,mins)),numerically_excluded_profile=bool(ok),whole_test_node_closed=False,verified_exact=False,cpu=time.process_time()-start,columns=lp.K,positive_weights=int((lp.w>0).sum()),solved_rows=nsolved,restricted_to_positive_source_columns=not a.all_columns)
    saved=dict(st);saved['vertex']=dict(w=lp.w,G=lp.G,M=primary,mu=None,dual_type='secondary_not_for_primary_pricing');saved['lex_report']=out;pickle.dump(saved,open(S/'state'/(a.tag+'.pkl'),'wb'));(S/'data'/(a.tag+'.json')).write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps(out),flush=True)
if __name__=='__main__':main()
