"""Independent tree coverage and exact leaf replay. Imports only our reviewed kernel."""
from pathlib import Path
from fractions import Fraction as Q
import json,hashlib,time,copy,importlib.util,resource
P=Path(__file__).resolve().parent;V=P.parent
resource.setrlimit(resource.RLIMIT_CPU,(210,215))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(v,msg):
    if not v:raise ValueError(msg)
kpath=V/'arc-merge/independent_check.py'
# Bind the independent kernel to the prior independent receipt before loading.
prior=json.loads((V/'arc-merge/INDEPENDENT_CHECK.json').read_text())
need(sha(kpath)==prior['sources'][str(kpath)],'independent kernel changed')
spec=importlib.util.spec_from_file_location('external_fraction_kernel',kpath);kernel=importlib.util.module_from_spec(spec);spec.loader.exec_module(kernel)

def tree(case,data,replay=True):
    begin=time.process_time();need(data['id']==case['id'] and Q(data['L'])==Q(case['L']),'root identity')
    nodes=data['nodes'];need(type(nodes)==list and nodes,'node list');ids=[n['id'] for n in nodes]
    need(all(type(k)==int for k in ids) and len(set(ids))==len(ids),'node ids');byid={n['id']:n for n in nodes}
    roots=[n for n in nodes if n['parent'] is None];need(len(roots)==1 and roots[0]['id']==0,'single root')
    need(roots[0]['members']==case['members'],'root exact domain mismatch')
    seen=set();todo=[0];empties=[];opens=[];splitcount=0
    openstates={'OPEN_BUDGET','OPEN_POINT_ANGLES','FLOAT_PACKING_CANDIDATE','CERT_REJECTED'}
    while todo:
        ident=todo.pop();need(ident in byid and ident not in seen,'missing/shared/cyclic node');seen.add(ident);n=byid[ident]
        # Validates every registered domain, including unprocessed open leaves.
        kernel.Exact({'L':case['L'],'members':n['members']},True)
        if n['status']=='SPLIT':
            splitcount+=1;need(type(n.get('children'))==list and len(n['children'])==2 and n['children'][0]!=n['children'][1],'binary children')
            k=n['square_index'];need(type(k)==int and 0<=k<len(n['members']),'split index');a,b=map(Q,n['members'][k][2]);mid=Q(n['mid'])
            need(a<mid<b and mid==(a+b)/2,'exact midpoint')
            for child_id,iv in zip(n['children'],[(a,mid),(mid,b)]):
                need(type(child_id)==int and child_id in byid,'child missing');ch=byid[child_id];need(ch['parent']==ident,'parent pointer')
                expected=copy.deepcopy(n['members']);expected[k][2]=list(map(str,iv));need(ch['members']==expected,'child is not exact half with other fields unchanged')
                todo.append(child_id)
        else:
            need(not n.get('children'),'leaf has children')
            if n['status']=='EMPTY':need('proof' in n,'missing proof');empties.append(n)
            else:need(n['status'] in openstates,'unknown leaf status');opens.append(n)
    need(seen==set(byid),'unreachable nodes')
    need(len(nodes)==data['total_nodes'] and len(empties)==data['empty_leaves'] and len(opens)==data['open_leaves'],'reported counts mismatch')
    closed=not opens;need(type(data['closed'])==bool and data['closed']==closed,'false root closure')
    processed=sum('oracle_status' in n for n in nodes);need(processed==data['processed'],'processed count mismatch')
    coveragecpu=time.process_time()-begin;proofstart=time.process_time();stats={k:0 for k in ['B','L','E','X','pruned']};margins=[]
    if replay:
        for n in empties:
            ck=kernel.Exact({'L':case['L'],'members':n['members']},True);ck.check(n['proof'])
            for k,v in ck.stats.items():stats[k]+=v
            if ck.margins:margins.append(min(ck.margins))
    return {'id':case['id'],'closed':closed,'total_nodes':len(nodes),'split_nodes':splitcount,'empty_leaves':len(empties),'open_leaves':len(opens),'float_candidates':sum(n['status']=='FLOAT_PACKING_CANDIDATE' for n in opens),'coverage_cpu_s':coveragecpu,'proof_cpu_s':time.process_time()-proofstart,'total_cpu_s':time.process_time()-begin,'proof_stats':stats,'min_margin':str(min(margins)) if margins else None}

def run():
    start=time.process_time();f=json.loads((P/'FREEZE.json').read_text())
    for path,digest in f['sources'].items():need(sha(Path(path))==digest,'frozen source changed '+path)
    original=json.loads((V/'joint-geometry/FAMILY.json').read_text());need(sha(V/'joint-geometry/FAMILY.json')==prior['sources'][str(V/'joint-geometry/FAMILY.json')],'original33 binding')
    oldclosed=set(prior['closed']['merged']);expected=[c for c in original if c['id'] not in oldclosed];need(f['cases']==expected and len(expected)==11,'wrong continuation family')
    production=json.loads((P/'PRODUCTION.json').read_text());need([r['id'] for r in production['results']]==[c['id'] for c in expected],'production family')
    results=[];data={}
    for case in expected:
        d=json.loads((P/(case['id']+'.json')).read_text());data[case['id']]=d;r=tree(case,d);results.append(r);print(json.dumps(r),flush=True)
    need(sum(r['closed'] for r in results)==production['complete_original_boxes_closed'],'global count mismatch')
    controls={}
    case=expected[0];d=data[case['id']]
    def reject(name,obj):
        try:tree(case,obj,False)
        except (ValueError,KeyError,TypeError,IndexError):controls[name]=True
        else:controls[name]=False
    q=copy.deepcopy(d);q['nodes'][0]['members'][0][1][0]='0';reject('changed_original_domain',q)
    q=copy.deepcopy(d);q['nodes'][0]['mid']=str(Q(q['nodes'][0]['mid'])+Q(1,10**20));reject('perturbed_midpoint',q)
    q=copy.deepcopy(d);q['nodes'][0]['children']=q['nodes'][0]['children'][:1];reject('missing_half',q)
    q=copy.deepcopy(d);q['nodes'][0]['children'][1]=q['nodes'][0]['children'][0];reject('duplicate_half',q)
    q=copy.deepcopy(d);q['nodes'][1]['parent']=None;reject('extra_root',q)
    q=copy.deepcopy(d);q['nodes'][1]['members'][0][1][0]='0';reject('child_changed_other_coordinate',q)
    q=copy.deepcopy(d);leaf=next(n for n in q['nodes'] if n['status']=='EMPTY');leaf['status']='FLOAT_PACKING_CANDIDATE';q['empty_leaves']-=1;q['open_leaves']+=1;reject('float_candidate_cannot_close_root',q)
    q=copy.deepcopy(d);q['nodes'].append(copy.deepcopy(q['nodes'][-1]));q['nodes'][-1]['id']=999999;q['total_nodes']+=1;reject('unreachable_extra_leaf',q)
    need(all(controls.values()),'control failed')
    paths=[P/'independent_check.py',P/'FREEZE.json',P/'PRODUCTION.json',kpath,V/'arc-merge/INDEPENDENT_CHECK.json',V/'joint-geometry/FAMILY.json']+[P/(c['id']+'.json') for c in expected]
    out={'ok':True,'complete':True,'original_roots':len(expected),'closed_roots':sum(r['closed'] for r in results),'empty_leaves_verified':sum(r['empty_leaves'] for r in results),'open_leaves':sum(r['open_leaves'] for r in results),'results':results,'controls':controls,'cpu_s':time.process_time()-start,'sources':{str(p):sha(p) for p in paths},'scope':'Exact complete tree coverage and all EMPTY proof replay. FLOAT candidates remain OPEN. No universal root cover or global bound.'}
    (P/'INDEPENDENT_CHECK.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ['results','sources']},indent=2))
if __name__=='__main__':run()
