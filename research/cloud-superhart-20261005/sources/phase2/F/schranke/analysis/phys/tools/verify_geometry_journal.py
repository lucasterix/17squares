"""Python/JS-Lokalbeweise und exakter Replay gemischter CNF-Erweiterungen.
Basisgeometrie, Basis-Poseüberdeckung und UNSAT bleiben separate Aufgaben.
"""
import argparse,json,subprocess,time,resource
from pathlib import Path
from fractions import Fraction as F
from conditional_core_capacity import sha
from projection_chain import verify_record
from generalize_projection_chain import verify as verify_group
from verify_poly_chart import verify as verify_chart

def main():
    p=argparse.ArgumentParser();p.add_argument('loop');a=p.parse_args();start=time.process_time();u0=resource.getrusage(resource.RUSAGE_CHILDREN);r=json.load(open(a.loop));base=json.load(open(r['base_report']))
    assert r['type'] in ['geometry_chain_sat_loop_pilot_v1','geometry_group_chain_sat_loop_pilot_v1'] and r['whole_test_node_closed'] is False
    assert sha(r['base_report'])==r['base_report_sha256'] and sha(r['journal'])==r['journal_sha256'] and sha(r['working_cnf'])==r['working_cnf_sha256'] and sha(r['base_cnf'])==r['base_cnf_sha256']
    dom=json.load(open(base['source_domains']));assert sha(base['source_domains'])==base['source_domains_sha256'];raw=[[[F(v) for v in axis] for axis in b] for b in dom['pose_outer_bounds']];K=len(raw);cuts=[json.loads(line) for line in open(r['journal'])];assert len(cuts)==r['cuts'];variables=base['variables'];clauses=[];audits=[]
    for rec in cuts:
        path=Path(rec['card']);assert sha(path)==rec['card_sha256'];d=json.load(open(path));kind=d['type']
        if kind=='grouped_projection_chain_v1':
            assert d['domains_sha256']==base['source_domains_sha256'];verify_group(dom,d);script='tools/verify_projection_chain.js';expected=[];vs=[]
            for slot in d['chain']['poses']:
                variables+=1;v=variables;vs.append(v);g=d['groups'][slot]['poses'];expected.extend(f'-{i+1} {v} 0' for i in g);expected.append('-'+str(v)+' '+' '.join(str(i+1) for i in g)+' 0')
            expected.append(' '.join('-'+str(v) for v in vs)+' 0');assert rec['kind']=='grouped_projection_chain' and rec['group_variables']==vs and rec['used_groups']==d['chain']['poses'] and rec['clauses']==expected;clauses.extend(expected)
            status='PASS_EXACT_GROUPED_PROJECTION_CHAIN';py=dict(status=status,groups=len(d['chain']['poses']))
        elif kind=='rational_projection_chain_collection_v1':
            assert d['whole_test_node_closed'] is False and d['domains_sha256']==base['source_domains_sha256'] and len(d['chains'])==1
            verify_record(raw,d['chains'][0]);assert d['chains'][0]['poses']==rec['poses'];expected=' '.join('-'+str(i+1) for i in rec['poses'])+' 0';assert expected==rec['clause'];clauses.append(expected);script='tools/verify_projection_chain.js';status='PASS_EXACT_LOCAL_PROJECTION_CHAINS';py=dict(status=status,poses=len(rec['poses']))
        else:
            assert kind=='geometric_local_poly_farkas_v1';src=d['source'];assert src['pose_domains_sha256']==base['source_domains_sha256'] and sha(src['solver_log'])==src['solver_log_sha256'];selected=set()
            for line in open(src['solver_log']):
                if line.startswith('v '):selected.update(int(v)-1 for v in line[2:].split() if 0<int(v)<=K)
            selected=sorted(selected);assert len(selected)==17;ids=[selected[i] for i in d['labels']];assert sorted(ids)==rec['poses'] and len(ids)==len(set(ids))==d['n']
            for slot,i in enumerate(ids):
                actual=[[F(d['center'][3*slot+k])-F(d['radii'][3*slot+k]),F(d['center'][3*slot+k])+F(d['radii'][3*slot+k])] for k in range(3)];assert actual==raw[i]
                for part in dom['pose_pieces'][i]:assert all(lo<=F(part[k][0])<=F(part[k][1])<=hi for k,(lo,hi) in enumerate(actual))
            py=verify_chart(path);status='PASS_EXACT_CLOSED_LOCAL_CHART';assert py['status']==status and py['certificate_sha256']==rec['card_sha256'];script='tools/verify_poly_chart.js';expected=' '.join('-'+str(i+1) for i in sorted(ids))+' 0';assert expected==rec['clause'];clauses.append(expected)
        cp=subprocess.run(['/opt/homebrew/bin/node',script,str(path)],capture_output=True,text=True);assert cp.returncode==0,cp.stderr;js=json.loads(cp.stdout);assert js['status']==status and js['certificate_sha256']==rec['card_sha256'];audits.append(dict(card=str(path),sha256=rec['card_sha256'],type=kind,python=py,js=js));print('CARD '+json.dumps(dict(card=str(path),type=kind,status='PASS_EXACT_LOCAL_GEOMETRY_AND_CNF_BINDING')),flush=True)
    with open(r['base_cnf'],'rb') as source,open(r['working_cnf'],'rb') as target:
        source.readline();assert target.readline().decode().split()==['p','cnf',str(variables),str(base['clauses']+len(clauses))]
        while chunk:=source.read(8*1024*1024):assert chunk==target.read(len(chunk))
        for clause in clauses:assert target.readline().decode().strip()==clause
        assert target.read()==b''
    assert variables==r['variables'] and base['clauses']+len(clauses)==r['clauses'];u=resource.getrusage(resource.RUSAGE_CHILDREN);out=dict(status='PASS_EXACT_GEOMETRIC_CARDS_AND_FINITE_CNF_EXTENSION',loop=a.loop,loop_sha256=sha(a.loop),cards=len(audits),added_clauses=len(clauses),added_variables=variables-base['variables'],audits=audits,base_geometry_replayed=False,base_pose_cover_replayed=False,lrat_replayed=False,whole_test_node_closed=False,own_cpu=time.process_time()-start,js_child_cpu=u.ru_utime+u.ru_stime-u0.ru_utime-u0.ru_stime);Path(a.loop).with_name(Path(a.loop).stem+'_exact_journal_verify.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps({k:v for k,v in out.items() if k!='audits'}),flush=True)

if __name__=='__main__':main()
