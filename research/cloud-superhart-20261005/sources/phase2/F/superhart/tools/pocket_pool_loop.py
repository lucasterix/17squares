"""Begrenzte freie Taschenüberdeckung eines einzelnen eigenen Klassendecks.

Keine serverseitigen Daten werden geändert. Jede neue geschlossene Tasche
braucht frischen Python- und JS-Replay. Der gesamte Deck braucht am Ende
zusätzlich die unabhängige endliche Überdeckungsprüfung.
"""
import argparse,hashlib,json,os,resource,subprocess,sys,time
from pathlib import Path

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser();ap.add_argument('cover');ap.add_argument('--tag',required=True)
    ap.add_argument('--steps',type=int,default=20);ap.add_argument('--budget',type=float,default=3600)
    ap.add_argument('--refine-budget',type=float,default=900);a=ap.parse_args();start=time.process_time()
    use=resource.getrusage(resource.RUSAGE_CHILDREN)
    def cpu():
        u=resource.getrusage(resource.RUSAGE_CHILDREN)
        return time.process_time()-start+u.ru_utime+u.ru_stime-use.ru_utime-use.ru_stime
    def run(cmd,tag):
        with Path('logs',tag+'.log').open('w') as f:
            r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
        if r.returncode:raise RuntimeError('Eigener Unteraufruf fehlgeschlagen: '+tag)
    state=dict(type='free_pocket_pool_search_v1',initial_cover=a.cover,current_cover=a.cover,
               steps=[],whole_original_node_verified_exact=False,status='RUNNING')
    report=Path('data',a.tag+'_search.json')
    def save():state['cpu']=cpu();report.write_text(json.dumps(state,indent=2)+'\n')
    for step in range(a.steps):
        save();current=state['current_cover'];deck=json.loads(Path(current).read_text())
        if deck['status']=='UNVERIFIED_FINITE_UNSAT':state['status']=deck['status'];break
        if cpu()>a.budget:state['status']='CPU_LIMIT';break
        tag=a.tag+'_s'+str(step)
        source=str(Path(current).with_name(Path(current).stem+'_open_input.json'))
        run([sys.executable,'tools/focus_pocket_select.py',source,'--tag',tag,'--local-only','--symmetric-small-angles'],tag+'_select')
        inp='data/'+tag+'_input.json';seedtag=tag+'_seed';seed='data/'+seedtag+'.json'
        run([sys.executable,'tools/poly_chart.py','0','--input',inp,'--tag',seedtag,'--max_nodes','100','--bootstrap','0','--all-pairs'],seedtag)
        run(['/opt/homebrew/bin/node','tools/verify_poly_chart.js',seed],seedtag+'_js')
        body=seed;d=json.loads(Path(body).read_text())
        if not d['chart_closed']:
            bodytag=tag+'_refine';body='data/'+bodytag+'.json'
            run([sys.executable,'tools/poly_refine.py',seed,'--tag',bodytag,'--budget',str(min(a.refine_budget,max(1,a.budget-cpu()))),'--max-nodes','30000','--max-depth','96','--contract-targets','0','--angle-contracts','1','--options-first','--products','--products-root-only'],bodytag)
            d=json.loads(Path(body).read_text())
        record=dict(step=step,input=inp,body=body,sha256=sha(body),closed=d['chart_closed'],closed_leaves=d['closed_leaves'],open_leaves=d['open_leaves'],cpu=cpu())
        state['steps'].append(record);save();print(json.dumps(record),flush=True)
        if not d['chart_closed']:state['status']='OPEN_GEOMETRIC_POCKET';break
        run([sys.executable,'tools/verify_poly_chart.py',body],tag+'_python')
        if body!=seed:run(['/opt/homebrew/bin/node','tools/verify_poly_chart.js',body],tag+'_js')
        py=json.loads(Path(body).with_name(Path(body).stem+'_python_verify.json').read_text())
        js=json.loads(Path(body).with_name(Path(body).stem+'_js_verify.json').read_text())
        assert py['chart_closed'] and js['chart_closed'] and py['certificate_sha256']==js['certificate_sha256']==sha(body)
        cover_tag=tag+'_cover'
        run([sys.executable,'tools/transfer_free_pool.py',current,'--chart',body,'--tag',cover_tag],cover_tag)
        state['current_cover']='data/'+cover_tag+'.json';record['exact_body_python_js']=True
        new=json.loads(Path(state['current_cover']).read_text());record['deck_status']=new['status'];save()
        print(json.dumps(dict(step=step,deck_status=new['status'],cards=len(new['cards']),cpu=cpu())),flush=True)
    else:state['status']='STEP_LIMIT'
    if json.loads(Path(state['current_cover']).read_text())['status']=='UNVERIFIED_FINITE_UNSAT':state['status']='UNVERIFIED_FINITE_UNSAT'
    save();print('RESULT '+json.dumps(state),flush=True)

if __name__=='__main__':main()
