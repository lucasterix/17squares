"""Freie geometrische Produktfenster, ohne zusätzliche Normalformannahmen."""
import argparse,json,os,subprocess,resource,time
from pathlib import Path
def main():
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('--tag',required=True);ap.add_argument('--budget',type=float,default=600);a=ap.parse_args()
    py=os.environ['PY'];start=time.process_time();u=resource.getrusage(resource.RUSAGE_CHILDREN);steps=[]
    def run(name,cmd,env=None):
        log=Path('logs',a.tag+'_'+name+'.log')
        with log.open('w') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,env=env)
        steps.append(dict(name=name,log=str(log),exit=r.returncode));assert r.returncode==0,steps[-1]
    run('seed',[py,'tools/poly_chart.py','0','--input',a.input,'--tag',a.tag+'_seed','--all-pairs','--near-pairs','--context-cuts','--union-cuts','--bootstrap','0','--max_nodes','1'],dict(os.environ,CHART_CPU_BUDGET='60'))
    path='data/'+a.tag+'_seed.json'
    run('seed_python',[py,'tools/verify_poly_chart.py',path])
    run('seed_js',['/opt/homebrew/bin/node','tools/verify_poly_chart.js',path])
    if not json.loads(Path(path).read_text())['chart_closed']:
        run('refine',[py,'tools/poly_refine.py',path,'--tag',a.tag+'_refine','--budget',str(a.budget),'--max-nodes','40000','--max-depth','32','--contract-targets','8','--angle-contracts','4','--options-first'],dict(os.environ,CHART_YOUNG='1'))
        path='data/'+a.tag+'_refine.json'
    run('python',[py,'tools/verify_poly_chart.py',path])
    run('js',['/opt/homebrew/bin/node','tools/verify_poly_chart.js',path])
    d=json.loads(Path(path).read_text());v=resource.getrusage(resource.RUSAGE_CHILDREN)
    out=dict(status='VERIFIZIERT-EXAKT_CLOSED_FREE_PRODUCT' if d['chart_closed'] else 'VERIFIZIERT-EXAKT_PARTIAL_FREE_PRODUCT',certificate=path,steps=steps,cpu_seconds=time.process_time()-start+v.ru_utime+v.ru_stime-u.ru_utime-u.ru_stime,whole_original_node_closed=False)
    Path('data',a.tag+'_run.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__': main()
