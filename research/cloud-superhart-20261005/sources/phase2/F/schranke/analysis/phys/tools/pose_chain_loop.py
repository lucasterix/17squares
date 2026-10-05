"""Geometrische Kartenüberdeckung, begrenzter NUMERISCHER Pilot.

SAT liefert einen ganzen Zeugen, rationale Quadratkarten schließen ein
gemeinsames Teilmuster. Der unveränderte Basisklauselsatz und das Journal
definieren jeden Zwischenstand; die Arbeits-CNF ist ausdrücklich veränderlich.
Kein globaler Geometriebeweis wird aus dem endlichen Solverstatus abgeleitet.
"""
import argparse,hashlib,json,os,pickle,resource,subprocess,time
from pathlib import Path
from fractions import Fraction as F
import numpy as np,highspy
from scipy.sparse import csc_array
from conditional_core_capacity import sha
from projection_chain import try_chain,verify_record
SOLVER='/Users/lucas/.elan/toolchains/leanprover--lean4---v4.35.0-rc3/bin/cadical'

def geometry_input(dom,selected,labels,source):
    c=[];r=[];slots=[]
    for label in labels:
        i=selected[label];b=[[F(v) for v in axis] for axis in dom['pose_outer_bounds'][i]]
        assert all(lo<=hi for lo,hi in b)
        assert dom['pose_pieces'][i]
        for part in dom['pose_pieces'][i]:
            assert all(lo<=F(part[k][0])<=F(part[k][1])<=hi for k,(lo,hi) in enumerate(b))
        c.extend(str((lo+hi)/2) for lo,hi in b);r.extend(str((hi-lo)/2) for lo,hi in b)
        slots.append(dict(label=label,pose_index=i,pose=dom['pose_classes'][i],outer_bounds=[[str(v) for v in axis] for axis in b],all_pose_pieces_enclosed=True))
    return dict(type='whole_pose_assignment_outer_geometric_chart_v1',labels=labels,center=c,radii=r,source=source,slots=slots,whole_test_node_closed=False)

def used_labels(d):
    n=d['n'];fp=d['forced_pairs'];base=16*n+4*len(fp);used=set()
    assert not d['orders'] and not d['union_cuts'] and not d['context_rejections']
    def walk(k,refs):
        node=d['nodes'][k];kind=node['kind']
        if kind=='option_split':
            for child in node['children']:walk(child,refs+[node['pair']])
        elif kind=='empty_pair':used.update(node['pair'])
        elif kind=='closed':
            assert not node['steps']
            for idx,w in enumerate(node['weights']):
                if F(w)==0:continue
                if idx<16*n:used.add(idx//16)
                elif idx<base:used.update(fp[(idx-16*n)//4]['pair'])
                else:used.update(refs[(idx-base)//4])
        else:raise ValueError('not a complete elementary chart '+kind)
    walk('r',[]);return sorted(d['labels'][i] for i in used)

def main():
    p=argparse.ArgumentParser();p.add_argument('base');p.add_argument('--tag',required=True);p.add_argument('--steps',type=int,default=20);p.add_argument('--cpu-budget',type=float,default=1800);p.add_argument('--chart-budget',type=float,default=60);p.add_argument('--solver-seconds',type=int,default=60);p.add_argument('--initial-card');a=p.parse_args();start=time.process_time();usage=resource.getrusage(resource.RUSAGE_CHILDREN);base=json.load(open(a.base));assert sha(base['cnf'])==base['cnf_sha256'];assert not base['whole_test_node_closed'];dom=json.load(open(base['source_domains']));G=np.load(base['source_graph'])['graph'];K=base['pose_variables'];poses=np.asarray(dom['pose_classes']);inactive=set(base['inactive_indices']);work=Path('state',a.tag+'_working.cnf');proof=Path('state',a.tag+'_working.lrat');journal=Path('data',a.tag+'_nogoods.jsonl');journal.write_text('');cuts=[];steps=[];clauses=base['clauses'];header=None
    raw=[[[F(v) for v in axis] for axis in b] for b in dom['pose_outer_bounds']]
    with open(base['cnf'],'rb') as src,work.open('wb') as out:
        header=src.readline();out.write(header)
        while chunk:=src.read(8*1024*1024):out.write(chunk)
    h=highspy.Highs();h.setOptionValue('threads',1);h.setOptionValue('output_flag',False);h.readModel(base['source_model']);lp=h.getLp();m=lp.a_matrix_;A=csc_array((m.value_,m.index_,m.start_),shape=(lp.num_row_,K));lo=np.asarray(lp.row_lower_);hi=np.asarray(lp.row_upper_)
    def cpu():
        u=resource.getrusage(resource.RUSAGE_CHILDREN);return time.process_time()-start+u.ru_utime+u.ru_stime-usage.ru_utime-usage.ru_stime
    def add_cut(card,ids,origin):
        nonlocal clauses,header
        assert len(ids)==len(set(ids))>=2 and all(i not in inactive for i in ids)
        d=json.load(open(card));
        if d.get('type')=='rational_projection_chain_collection_v1':
            assert d['domains_sha256']==base['source_domains_sha256'] and len(d['chains'])==1 and not d['whole_test_node_closed']
            verify_record(raw,d['chains'][0]);assert d['chains'][0]['poses']==sorted(ids)
        else:assert d['chart_closed'] and d['open_leaves']==0 and not d['full_test_node_closed']
        clause=' '.join('-'+str(i+1) for i in sorted(ids))+' 0\n';newheader=('p cnf '+str(base['variables'])+' '+str(clauses+1)+'\n').encode();assert len(newheader)==len(header),'CNF header width changed; reconstruct instead'
        with work.open('r+b') as f:f.write(newheader);f.seek(0,2);f.write(clause.encode())
        header=newheader;clauses+=1;rec=dict(card=str(card),card_sha256=sha(card),poses=sorted(ids),clause=clause.strip(),origin=origin)
        cuts.append(rec)
        with journal.open('a') as f:f.write(json.dumps(rec)+'\n')
    if a.initial_card:
        d=json.load(open(a.initial_card));src=json.load(open(d['source']['parent_outer_chart'])) if 'parent_outer_chart' in d['source'] else None
        assert src is not None and src['source']['pose_domains_sha256']==base['source_domains_sha256']
        slots={r['label']:r for r in src['slots']};ids=[slots[label]['pose_index'] for label in d['labels']]
        for pos,label in enumerate(d['labels']):
            outer=slots[label]['outer_bounds'];assert [[str(F(d['center'][3*pos+k])-F(d['radii'][3*pos+k])),str(F(d['center'][3*pos+k])+F(d['radii'][3*pos+k]))] for k in range(3)]==outer
        add_cut(a.initial_card,ids,'bereits geprüfte lokale Karte')
    status='BUDGET';env=dict(os.environ,CHART_AGGREGATE='1',CHART_CPU_BUDGET=str(a.chart_budget));py=os.environ['PY'];whole_finite_unsat=False
    for step in range(a.steps):
        if cpu()>=a.cpu_budget:break
        prefix=a.tag+'_s'+str(step);log=Path('logs',prefix+'_solver.log');cmd=[SOLVER,'-t',str(a.solver_seconds),'--lrat','--no-binary',str(work),str(proof)]
        with log.open('w') as f:
            proc=subprocess.Popen(cmd,stdout=f,stderr=subprocess.STDOUT);Path('data',a.tag+'_process.json').write_text(json.dumps(dict(own_pid=proc.pid,args=cmd,step=step),indent=2));code=proc.wait()
        solver='UNKNOWN';truth=np.zeros(base['variables']+1,np.int8)
        for line in log.open():
            if line.startswith('s '):solver=line.strip()[2:]
            elif line.startswith('v '):
                for token in line[2:].split():
                    v=int(token)
                    if v:truth[abs(v)]=int(v>0)
        if solver=='UNSATISFIABLE':
            assert code==20;status='UNSAT_FINITE_MODEL';whole_finite_unsat=True;steps.append(dict(step=step,status=status,cpu=cpu()));break
        if solver!='SATISFIABLE':status=solver;steps.append(dict(step=step,status=solver,cpu=cpu()));break
        assert code==10;selected=np.flatnonzero(truth[1:K+1]).tolist();assert len(selected)==17 and not inactive.intersection(selected);assert np.bincount(poses[selected,0],minlength=len(dom['class_counts'])).tolist()==dom['class_counts'];assert np.triu(G[np.ix_(selected,selected)],1).sum()==0;assert all(not set(c['poses']).issubset(selected) for c in cuts)
        x=truth[1:K+1].astype(float);v=np.asarray(A@x);violation=max(float(np.max(lo-v,initial=0)),float(np.max(v-hi,initial=0)))
        origin=dict(pose_domains=base['source_domains'],pose_domains_sha256=base['source_domains_sha256'],base_cnf_report=a.base,base_cnf_report_sha256=sha(a.base),geometric_journal=str(journal),geometric_prior_cuts=len(cuts),solver_log=str(log),solver_log_sha256=sha(log),working_cnf_mutable=True)
        inp=Path('data',prefix+'_input.json');inp.write_text(json.dumps(geometry_input(dom,selected,list(range(17)),origin),indent=2));card=Path('data',prefix+'_chart.json')
        def generate(inp,tag):
            with Path('logs',tag+'.log').open('w') as f:code=subprocess.run([py,'tools/poly_chart.py','0','--input',str(inp),'--tag',tag,'--near-pairs','--all-pairs','--bootstrap','0','--max_nodes','500'],env=env,stdout=f,stderr=subprocess.STDOUT).returncode
            assert code==0;return json.load(open(Path('data',tag+'.json')))
        chain=try_chain(raw,selected)
        if chain is not None:
            cert=dict(type='rational_projection_chain_collection_v1',domains=base['source_domains'],domains_sha256=base['source_domains_sha256'],chains=[chain],closed_windows=1,tested_windows=1,whole_test_node_closed=False,source=origin)
            card=Path('data',prefix+'_chain.json');card.write_text(json.dumps(cert,indent=2));ids=chain['poses'];add_cut(card,ids,'rationale Projektionskette, unabhängiger JS-Replay ausstehend')
            rec=dict(step=step,selected=selected,source_float_violation=violation,chosen_card=str(card),chosen_card_sha256=sha(card),forbidden_poses=ids,projection=chain['projection'],total_cost=chain['total_cost'],chart_closed=True,closed_leaves=1,open_leaves=0,cuts=len(cuts),cpu=cpu());steps.append(rec);print('STEP '+json.dumps(rec),flush=True);continue
        d=generate(inp,prefix+'_chart');rec=dict(step=step,selected=selected,source_float_violation=violation,chart=str(card),chart_sha256=sha(card),chart_closed=d['chart_closed'],closed_leaves=d['closed_leaves'],open_leaves=d['open_leaves'],cpu=cpu())
        if not d['chart_closed']:status='OPEN_GEOMETRIC_WINDOW';steps.append(rec);print('STEP '+json.dumps(rec),flush=True);break
        labels=used_labels(d)
        if len(labels)<17:
            small=Path('data',prefix+'_core_input.json');small.write_text(json.dumps(geometry_input(dom,selected,labels,origin),indent=2));s=generate(small,prefix+'_core_chart')
            if s['chart_closed']:d=s;card=Path('data',prefix+'_core_chart.json')
            else:labels=list(range(17))
        ids=[selected[i] for i in labels];add_cut(card,ids,'rational intern geschlossene Karte, unabhängiger Replay ausstehend');rec.update(chosen_card=str(card),chosen_card_sha256=sha(card),forbidden_poses=ids,cuts=len(cuts),cpu=cpu());steps.append(rec);print('STEP '+json.dumps(rec),flush=True)
    result=dict(type='geometry_chain_sat_loop_pilot_v1',evidence='NUMERISCH; lokale rationale Erzeugung, unabhängige Karten-/Gesamtreplays ausstehend',base_report=a.base,base_report_sha256=sha(a.base),base_cnf=base['cnf'],base_cnf_sha256=base['cnf_sha256'],journal=str(journal),journal_sha256=sha(journal),working_cnf=str(work),working_cnf_sha256=sha(work),variables=base['variables'],clauses=clauses,cuts=len(cuts),steps=steps,status=status,finite_model_numerically_unsat=whole_finite_unsat,lrat=str(proof),lrat_sha256=sha(proof) if proof.exists() else None,lrat_replayed=False,whole_test_node_closed=False,whole_test_node_verified_exact=False,cpu=cpu())
    Path('data',a.tag+'.json').write_text(json.dumps(result,indent=2));print('RESULT '+json.dumps({k:v for k,v in result.items() if k!='steps'}),flush=True)

if __name__=='__main__':main()
