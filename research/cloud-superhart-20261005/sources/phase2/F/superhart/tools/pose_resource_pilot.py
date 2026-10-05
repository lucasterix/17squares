"""NUMERISCH: neue analytische Zeilen und gemeinsame Belegungsnachbarn.

Rechnet auf dem eigenen zwischengespeicherten Posemodell. Keine neue
Graphenumeration; dünnes LP mit bepreisten Cliquenzeilen.
"""
import os,sys,json,time,argparse,math
from pathlib import Path
from fractions import Fraction as F
from math import comb
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import numpy as np,highspy
from scipy.sparse import csr_array,vstack
from fixed_hug_assignment import T,SITE

def lower(lo,hi,D):
    co=[F(5),5-10*D,F(20),-5-10*D,F(5)]
    sh=[sum((co[k]*comb(k,j)*lo**(k-j)*(hi-lo)**j for k in range(j,5)),F(0)) for j in range(5)]
    be=[sum((sh[j]*F(comb(i,j),comb(4,j)) for j in range(i+1)),F(0)) for i in range(5)]
    return min(be)/(10*(1-lo**4))-F(1,10**12)

def build_rows(cover,domains):
    rows=[];classes=cover['classes'];boxes=[[[F(x) for x in a] for a in b] for b in domains['pose_outer_bounds']];pos=domains['pose_classes']
    non=[i for i,p in enumerate(pos) if not classes[p[0]]['name'].startswith(('corner','hug'))]
    for D in [F(24,25),F(6,5),F(5,4)]:
        for wall in range(4):
            ids=[];val=[]
            for i in non:
                b=boxes[i];depth=[b[1][1],T-b[0][0],T-b[1][0],b[0][1]][wall]
                if depth>D:continue
                ids.append(i)
                if D==F(24,25):val.append(F(1))
                else:
                    a,z=b[2];lo=min(abs(a),abs(z)) if a*z>0 else F(0);hi=max(abs(a),abs(z));q=lower(lo,hi,D);assert q>0;val.append(2*q)
            rows.append(dict(kind='count_capacity_2' if D==F(24,25) else 'inner_potential_budget',D=str(D),wall=wall,indices=ids,values=list(map(str,val)),upper='2' if D==F(24,25) else str(T-2*SITE)))
    return rows

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--tag',default='charge_grid_0_resource');ap.add_argument('--rounds',type=int,default=10);ap.add_argument('--seconds',type=float,default=45);ap.add_argument('--neighbours-only',action='store_true');a=ap.parse_args();start=time.process_time()
    domain=json.load(open(S/'data/charge_grid_0_fixed_hug_domains.json'));cover=json.load(open(S/'data/charge_grid_0_exact_full.json'));report=json.load(open(S/'data/charge_grid_0_fixed_hug.json'));g=np.load(S/'state/charge_grid_0_fixed_hug_graph.npz');original=np.load(S/'state/charge_grid_0_fixed_hug_root_lp.npz')
    K=len(domain['pose_classes']);G=g['graph'];pos=np.asarray(domain['pose_classes']);cost=original['objective'];oldlb=original['row_lower'];oldub=original['row_upper'];A=csr_array((original['values'],original['columns'],original['row_starts']),shape=(len(oldlb),K));Acsc=A.tocsc()
    rr=build_rows(cover,domain);Path('data',a.tag+'_analytic_rows.json').write_text(json.dumps(dict(type='nonanchor_wall_pose_rows_v1',cover_sha256=domain['source_sha256'],constant_certificate='data/wall_inner_capacity.json',rows=rr),indent=2))
    ii=[];jj=[];vv=[]
    for r,row in enumerate(rr):
        ii.extend([r]*len(row['indices']));jj.extend(row['indices']);vv.extend([float(F(x)) for x in row['values']])
    Rmat=csr_array((vv,(ii,jj)),shape=(len(rr),K));rhs=np.array([float(F(row['upper'])) for row in rr]);Q=report['group_cuts'][0]
    # Vollständige Ein-Koordinaten-Nachbarn: jede Position / jedes Winkelband
    # derselben Klasse, konfliktfrei mit sämtlichen übrigen sechzehn Posen.
    rootvalue=np.asarray(A[:,Q].sum(axis=1)).ravel();rootresource=np.asarray(Rmat[:,Q].sum(axis=1)).ravel();nb=[];perlabel=[]
    for label,old in enumerate(Q):
        remain=Q[:label]+Q[label+1:];blocked=np.any(G[np.asarray(remain)],axis=0);candidates=np.nonzero((pos[:,0]==pos[old,0])&(~blocked)&(np.arange(K)!=old))[0]
        base=rootvalue-Acsc[:,old].toarray().ravel();baseR=rootresource-Rmat[:,old].toarray().ravel();accepted=[]
        for new in candidates:
            val=base+Acsc[:,int(new)].toarray().ravel();resource=baseR+Rmat[:,int(new)].toarray().ravel()
            if np.all(val>=oldlb-1e-7) and np.all(val<=oldub+1e-7) and np.all(resource<=rhs+1e-8):
                ids=list(Q);ids[label]=int(new);accepted.append(int(new));nb.append(dict(changed_label=label,old_variable=old,new_variable=int(new),selected_variable_indices=ids,selected_assignment=pos[ids].tolist(),analytic_row_slacks=(rhs-resource).tolist(),is_actual_packing=False))
        perlabel.append(dict(label=label,class_name=cover['classes'][pos[old,0]]['name'],pair_compatible_candidates=len(candidates),all_rows_compatible_neighbours=len(accepted)))
    neighbours=dict(type='fixed_hug_complete_one_coordinate_neighbourhood_v1',evidence='NUMERISCH',per_label=perlabel,neighbours=nb,count=len(nb),whole_test_node_closed=False,cpu=time.process_time()-start)
    Path('data',a.tag+'_neighbours.json').write_text(json.dumps(neighbours,indent=2));print('NEIGHBOURS '+json.dumps({k:v for k,v in neighbours.items() if k!='neighbours'}),flush=True)
    if a.neighbours_only:return
    # Keep all class, tile and group rows. Replace the initial 4000 dense
    # graph cliques by actual violated-row separation.
    ncl=report['cliques'];group_count=len(report['group_cuts']);first=len(oldlb)-ncl-group_count
    keep=list(range(first))+list(range(len(oldlb)-group_count,len(oldlb)));thin=A[keep];lb=np.r_[oldlb[keep],np.full(len(rr),-highspy.kHighsInf)];ub=np.r_[oldub[keep],rhs];thin=vstack([thin,Rmat],format='csr')
    h=highspy.Highs();h.setOptionValue('output_flag',False);h.setOptionValue('threads',1);h.setOptionValue('solver','ipm');h.setOptionValue('run_crossover','off');h.addVars(K,np.zeros(K),np.ones(K));h.changeColsCost(K,np.arange(K,dtype=np.int32),cost)
    h.addRows(len(lb),lb,ub,len(thin.data),thin.indptr[:-1].astype(np.int32),thin.indices.astype(np.int32),thin.data)
    added=set();history=[];status='budget'
    for iteration in range(a.rounds):
        h.setOptionValue('time_limit',h.getRunTime()+a.seconds);h.run();st=h.modelStatusToString(h.getModelStatus());sol=h.getSolution();info=h.getInfo();x=np.asarray(sol.col_value)
        entry=dict(iteration=iteration,status=st,objective=float(info.objective_function_value),rows=h.getNumRow(),cpu=time.process_time()-start);history.append(entry)
        if h.getModelStatus()==highspy.HighsModelStatus.kInfeasible:status='NUMERICAL_INFEASIBLE_RELAXATION';print('LP '+json.dumps(entry),flush=True);break
        if h.getModelStatus()!=highspy.HighsModelStatus.kOptimal:status=st;print('LP '+json.dumps(entry),flush=True);break
        violation=np.asarray(A[first:first+ncl]@x).ravel()-1.;eligible=[i for i in np.argsort(-violation) if violation[i]>1e-6 and int(i) not in added][:100]
        entry['largest_missing_clique_violation']=float(max(violation,default=0));entry['new_cliques']=len(eligible);print('LP '+json.dumps(entry),flush=True)
        if not eligible:status='OPEN_COMMON_FRACTIONAL_ASSIGNMENT';break
        block=A[[first+int(i) for i in eligible]];h.addRows(len(eligible),np.full(len(eligible),-highspy.kHighsInf),np.ones(len(eligible)),len(block.data),block.indptr[:-1].astype(np.int32),block.indices.astype(np.int32),block.data);added.update(map(int,eligible))
    final=dict(type='analytic_resource_active_pose_lp_pilot_v1',evidence='NUMERISCH',status=status,history=history,neighbours=len(nb),analytic_rows=len(rr),added_graph_cliques=len(added),cpu=time.process_time()-start,whole_test_node_numerically_infeasible=status=='NUMERICAL_INFEASIBLE_RELAXATION',whole_test_node_verified_exact=False)
    Path('data',a.tag+'.json').write_text(json.dumps(final,indent=2));np.savez_compressed(Path('state',a.tag+'_lp_solution.npz'),x=x,row_dual=np.asarray(sol.row_dual),column_dual=np.asarray(sol.col_dual));print('RESULT '+json.dumps(final),flush=True)

if __name__=='__main__':main()
