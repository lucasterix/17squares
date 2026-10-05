"""NUMERISCH: verifiziertes Teilmuster in der ganzen Posezuordnung einsetzen."""
import os,sys,json,hashlib,time,argparse
from pathlib import Path
from fractions import Fraction as F
import numpy as np,highspy
from scipy.sparse import csr_array,vstack
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
from pose_resource_pilot import build_rows
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('pattern');p.add_argument('--tag',required=True);p.add_argument('--rounds',type=int,default=15);p.add_argument('--mip-seconds',type=float,default=30);a=p.parse_args();start=time.process_time()
    pat=json.load(open(a.pattern));assert pat['type']=='charge_pose_pattern_exclusion_v1'
    for kind in ['python','js']:
        rep=json.load(open(str(Path(a.pattern).with_name(Path(a.pattern).stem+'_'+kind+'_verify.json'))));assert rep['status']=='PASS_EXACT_POSE_CHARGE_PATTERN_EXCLUSION' and rep['sha256']==sha(a.pattern)
    dom=json.load(open('data/charge_grid_0_fixed_hug_domains.json'));grid=json.load(open('data/charge_grid_0_exact_full.json'));old=json.load(open('data/charge_grid_0_fixed_hug.json'));npz=np.load('state/charge_grid_0_fixed_hug_root_lp.npz');graph=np.load('state/charge_grid_0_fixed_hug_graph.npz')['graph'];K=len(dom['pose_classes']);lookup={tuple(v):i for i,v in enumerate(dom['pose_classes'])}
    import pickle
    original=pickle.load(open('state/f10_c3_r.2.4.3_I0.pkl','rb'))
    assert pat['classes']==original['classes'] and pat['grid']==grid['grid'] and pat['angle_bounds']==grid['angle_bounds'] and pat['T']==grid['T'],'pattern/model binding'
    raw=csr_array((npz['values'],npz['columns'],npz['row_starts']),shape=(len(npz['row_lower']),K));ncl=old['cliques'];first=len(npz['row_lower'])-ncl-len(old['group_cuts']);rows=build_rows(grid,dom);ii=[];jj=[];vv=[];extraub=[];fixed=[]
    for row in rows:
        j=len(extraub);ii.extend([j]*len(row['indices']));jj.extend(row['indices']);vv.extend([float(F(x)) for x in row['values']]);extraub.append(float(F(row['upper'])))
    for slot in pat['slots']:
        fixed.extend(lookup[tuple(v)] for v in slot['pose_options'] if tuple(v) in lookup)
    assert len(set(fixed))==len(fixed);j=len(extraub);ii.extend([j]*len(fixed));jj.extend(fixed);vv.extend([1.]*len(fixed));extraub.append(pat['cut_upper']);extra=csr_array((vv,(ii,jj)),shape=(len(extraub),K));A=vstack([raw[:first],extra],format='csr');lb=np.r_[npz['row_lower'][:first],np.full(len(extraub),-highspy.kHighsInf)];ub=np.r_[npz['row_upper'][:first],extraub]
    h=highspy.Highs();h.setOptionValue('output_flag',False);h.setOptionValue('threads',1);h.setOptionValue('solver','ipm');h.setOptionValue('run_crossover','off');h.addVars(K,np.zeros(K),np.ones(K));h.changeColsCost(K,np.arange(K,dtype=np.int32),npz['objective']);h.addRows(len(lb),lb,ub,len(A.data),A.indptr[:-1].astype(np.int32),A.indices.astype(np.int32),A.data);added=set();history=[];infeasible=False
    for iteration in range(a.rounds):
        h.setOptionValue('time_limit',h.getRunTime()+45);h.run();st=h.getModelStatus();sol=h.getSolution();x=np.asarray(sol.col_value);row=dict(iteration=iteration,status=h.modelStatusToString(st),objective=h.getObjectiveValue(),rows=h.getNumRow(),cpu=time.process_time()-start);history.append(row)
        if st==highspy.HighsModelStatus.kInfeasible:infeasible=True;print('LP '+json.dumps(row),flush=True);break
        if st!=highspy.HighsModelStatus.kOptimal:print('LP '+json.dumps(row),flush=True);break
        violation=np.asarray(raw[first:first+ncl]@x).ravel()-1;eligible=[int(j) for j in np.argsort(-violation) if violation[j]>1e-6 and int(j) not in added][:100];row.update(missing_clique_violation=float(max(violation,default=0)),new_cliques=len(eligible));print('LP '+json.dumps(row),flush=True)
        if not eligible:break
        block=raw[[first+j for j in eligible]];h.addRows(len(eligible),np.full(len(eligible),-highspy.kHighsInf),np.ones(len(eligible)),len(block.data),block.indptr[:-1].astype(np.int32),block.indices.astype(np.int32),block.data);added.update(eligible)
    neighbours=json.load(open('data/charge_grid_0_resource_neighbours.json'))['neighbours'];forbidden=[r for r in neighbours if len(set(r['selected_variable_indices'])&set(fixed))>pat['cut_upper']];allowed=[r for r in neighbours if len(set(r['selected_variable_indices'])&set(fixed))<=pat['cut_upper']];mip=dict(status='not_run')
    if not infeasible and allowed:
        # Vollständig geprüfter Float-Graphnachbar als Anfangslösung. Dies ist
        # nur eine diskrete Relaxationsbelegung, keine tatsächliche Packung.
        ids=allowed[0]['selected_variable_indices'];warm=np.zeros(K);warm[ids]=1;assert not np.any(graph[np.ix_(ids,ids)])
        h.changeColsIntegrality(K,np.arange(K,dtype=np.int32),np.full(K,highspy.HighsVarType.kInteger));h.changeColsCost(K,np.arange(K,dtype=np.int32),np.zeros(K));h.setOptionValue('solver','choose');h.setOptionValue('run_crossover','on');h.setOptionValue('time_limit',h.getRunTime()+a.mip_seconds)
        seed=highspy.HighsSolution();seed.col_value=warm.tolist();seed.value_valid=True;h.setSolution(seed);h.run();ms=h.getModelStatus();sx=np.asarray(h.getSolution().col_value);selected=np.flatnonzero(sx>.5).tolist();mip=dict(status=h.modelStatusToString(ms),nodes=h.getInfo().mip_node_count,selected=selected,selected_pose_assignment=[dom['pose_classes'][i] for i in selected],actual_packing=False,all_graph_pair_conflicts=int(np.triu(graph[np.ix_(selected,selected)],1).sum()) if selected else None,cpu=time.process_time()-start)
    out=dict(type='verified_pattern_common_pose_pilot_v1',evidence='NUMERISCH',pattern_sha256=sha(a.pattern),fixed_slot_count=pat['fixed_slot_count'],registered_pose_variables=len(fixed),upper=pat['cut_upper'],lp_history=history,added_cliques=len(added),known_neighbours_forbidden=len(forbidden),known_neighbours_remaining=len(allowed),mip=mip,cpu=time.process_time()-start,whole_test_node_numerically_excluded=infeasible,whole_test_node_verified_exact=False);Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps(out),flush=True)
if __name__=='__main__':main()
