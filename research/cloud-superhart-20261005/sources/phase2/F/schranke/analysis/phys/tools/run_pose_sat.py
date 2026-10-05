"""Lokales CaDiCaL der vorhandenen Lean-Toolchain; vollständiger Zeugencheck.
SAT/UNSAT des endlichen notwendigen Modells allein ist kein Geometriebeweis.
"""
import argparse,json,time,subprocess,resource
from pathlib import Path
import numpy as np,highspy
from scipy.sparse import csc_array
from conditional_core_capacity import sha

SOLVER='/Users/lucas/.elan/toolchains/leanprover--lean4---v4.35.0-rc3/bin/cadical'
def main():
    p=argparse.ArgumentParser();p.add_argument('report');p.add_argument('--tag',required=True);p.add_argument('--seconds',type=int,default=180);p.add_argument('--no-proof',action='store_true');a=p.parse_args();start=time.process_time();usage=resource.getrusage(resource.RUSAGE_CHILDREN);r=json.load(open(a.report));assert r['whole_test_node_closed'] is False and sha(r['cnf'])==r['cnf_sha256'];log=Path('logs',a.tag+'_solver.log');proof=Path('state',a.tag+'.lrat');args=[SOLVER,'-t',str(a.seconds),r['cnf']] if a.no_proof else [SOLVER,'-t',str(a.seconds),'--lrat','--no-binary',r['cnf'],str(proof)]
    with log.open('w') as f:
        proc=subprocess.Popen(args,stdout=f,stderr=subprocess.STDOUT);Path('data',a.tag+'_process.json').write_text(json.dumps(dict(pid=proc.pid,args=args,source_report=a.report),indent=2))
        try:code=proc.wait(timeout=a.seconds+30)
        except subprocess.TimeoutExpired:proc.terminate();code=proc.wait()
    child=resource.getrusage(resource.RUSAGE_CHILDREN);truth=np.zeros(r['variables']+1,np.int8);assigned=np.zeros_like(truth,bool);status='UNKNOWN';valid=None;selected=[];violation=None;conflicts=None
    for line in log.open():
        if line.startswith('s '):status=line.strip()[2:]
        elif line.startswith('v '):
            for token in line[2:].split():
                lit=int(token)
                if lit:assert abs(lit)<=r['variables'];truth[abs(lit)]=int(lit>0);assigned[abs(lit)]=True
    if status=='SATISFIABLE':
        assert code==10;checked=0
        for line in open(r['cnf']):
            if line[0] in ['p','c']:continue
            satisfied=False
            for token in line.split():
                lit=int(token)
                if lit==0:break
                assert assigned[abs(lit)],'unassigned witness literal'
                if bool(truth[abs(lit)])==(lit>0):satisfied=True
            assert satisfied,'CNF witness violates a clause';checked+=1
        assert checked==r['clauses'];K=r['pose_variables'];x=truth[1:K+1].astype(float);selected=np.flatnonzero(x).tolist();d=json.load(open(r['source_domains']));poses=np.asarray(d['pose_classes']);assert len(selected)==17 and np.bincount(poses[selected,0],minlength=len(d['class_counts'])).tolist()==d['class_counts'];G=np.load(r['source_graph'])['graph'];conflicts=int(np.triu(G[np.ix_(selected,selected)],1).sum());assert conflicts==0
        h=highspy.Highs();h.setOptionValue('output_flag',False);h.setOptionValue('threads',1);h.readModel(r['source_model']);lp=h.getLp();m=lp.a_matrix_;A=csc_array((m.value_,m.index_,m.start_),shape=(lp.num_row_,K));v=np.asarray(A@x).ravel();violation=max(float(np.max(np.asarray(lp.row_lower_)-v,initial=0)),float(np.max(v-np.asarray(lp.row_upper_),initial=0)),float(np.max(np.asarray(lp.col_lower_)-x,initial=0)),float(np.max(x-np.asarray(lp.col_upper_),initial=0)));valid=violation<=1e-6;np.savez_compressed(Path('state',a.tag+'_candidate.npz'),x=x,selected=np.asarray(selected,np.int32))
    if status=='UNSATISFIABLE':assert code==20
    out=dict(type='necessary_pose_sat_pilot_v1',evidence='NUMERISCH: endlicher SAT/UNSAT-Status; Geometriegraph und Ladungsquellen noch FLOAT',source_report=a.report,source_report_sha256=sha(a.report),cnf=r['cnf'],cnf_sha256=r['cnf_sha256'],solver=SOLVER,solver_version='2.1.2',status=status,return_code=code,proof=str(proof),proof_sha256=sha(proof) if proof.exists() else None,proof_bytes=proof.stat().st_size if proof.exists() else None,lrat_replayed=False,selected=selected,selected_assignment=[d['pose_classes'][i] for i in selected] if selected else [],cnf_witness_all_clauses_checked=status=='SATISFIABLE',whole_graph_conflicts=conflicts,maximum_source_model_violation=violation,source_model_numerically_feasible=valid,actual_packing=False,child_cpu=child.ru_utime+child.ru_stime-usage.ru_utime-usage.ru_stime,own_cpu=time.process_time()-start,whole_test_node_numerically_excluded=False,whole_test_node_verified_exact=False);Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps({k:v for k,v in out.items() if k not in ['selected','selected_assignment']}),flush=True)

if __name__=='__main__':main()
