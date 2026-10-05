"""Bewiesene Schwellen-Zählfolgen vorhandener ganzzahliger Ladungsschranken."""
import json,argparse,time
from pathlib import Path
from pose_sat_encode import Encoder
from conditional_core_capacity import sha

def sequential(e,ids,k):
    assert type(k) is int and k>=0 and len(ids)==len(set(ids))
    if k>=len(ids):return
    if k==0:
        for x in ids:e.clause(-x)
        return
    prev=[]
    for i,x in enumerate(ids):
        row=[e.new() for _ in range(min(i+1,k))]
        e.clause(-x,row[0])
        for j,v in enumerate(prev):e.clause(-v,row[j])
        for j in range(1,len(row)):e.clause(-x,-prev[j-1],row[j])
        if len(prev)==k:e.clause(-x,-prev[k-1])
        prev=row

def main():
    p=argparse.ArgumentParser();p.add_argument('base');p.add_argument('--tag',required=True);p.add_argument('--max-count',type=int,default=4);a=p.parse_args();start=time.process_time();b=json.load(open(a.base));assert sha(b['cnf'])==b['cnf_sha256'] and b['whole_test_node_closed'] is False;body=Path('state',a.tag+'_extension.body');e=Encoder(body,b['variables']);certs=[]
    for r in b['grouped_charge_rows']:
        B=r['integer_limit'];assert type(B) is int and B>=0;seen=set()
        for k in range(1,a.max_count+1):
            d=B//(k+1)+1;cap=B//d;ids=sorted(i+1 for g in r['groups'] if g['weight']>=d for i in g['indices']);key=tuple(ids),cap
            if len(ids)<=cap or key in seen:continue
            seen.add(key);before=e.variables;clauses=e.clauses;sequential(e,ids,cap);certs.append(dict(source_row=r['source_row'],source_sign=r['sign'],integer_budget=B,threshold=d,capacity=cap,literals=ids,first_new_variable=before+1,new_variables=e.variables-before,new_clauses=e.clauses-clauses))
    e.f.close();path=Path('state',a.tag+'.cnf')
    with open(b['cnf'],'rb') as src,path.open('wb') as out:
        src.readline();out.write((f'p cnf {e.variables} {b["clauses"]+e.clauses}\n').encode())
        while chunk:=src.read(8*1024*1024):out.write(chunk)
        with body.open('rb') as f:
            while chunk:=f.read(8*1024*1024):out.write(chunk)
    result=dict(b,type='necessary_pose_charge_threshold_extension_v1',threshold_base=a.base,threshold_base_sha256=sha(a.base),thresholds=certs,threshold_body=str(body),threshold_body_sha256=sha(body),cnf=str(path),cnf_sha256=sha(path),variables=e.variables,clauses=b['clauses']+e.clauses,extension_cpu=time.process_time()-start,whole_test_node_closed=False);Path('data',a.tag+'.json').write_text(json.dumps(result,indent=2));print('RESULT '+json.dumps({k:result[k] for k in ['cnf','cnf_sha256','variables','clauses','extension_cpu']}|dict(thresholds=len(certs),new_variables=e.variables-b['variables'],new_clauses=e.clauses)))

if __name__=='__main__':main()
