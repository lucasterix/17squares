"""Gezielte neue Restprofile: vorhandene Körper, dann Rahmen-Normalformen."""
import argparse,json,os,subprocess,time,resource
from pathlib import Path

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--index',type=int,required=True);ap.add_argument('--pool',required=True);ap.add_argument('--tag',required=True);a=ap.parse_args()
    py=os.environ['PY'];start=time.process_time();u0=resource.getrusage(resource.RUSAGE_CHILDREN);steps=[]
    def run(name,cmd):
        p=Path('logs',a.tag+'_'+name+'.log')
        with p.open('w') as out:r=subprocess.run(cmd,stdout=out,stderr=subprocess.STDOUT)
        steps.append(dict(name=name,exit=r.returncode,log=str(p)));assert r.returncode==0,steps[-1]
    base=a.tag+'_base'
    run('base',[py,'tools/tied_projection_cover.py','--index',str(a.index),'--tag',base,'--cpu-limit','30','--max-cards','0','--all-classes','--min-local','17','--physical-copy-order','--corner-contact-normal-form'])
    pool=json.loads(Path(a.pool).read_text());charts=list(dict.fromkeys(c['path'] for c in pool['cards'] if c['kind'] in ['poly_box_product','poly_d4_box_product']))
    tag=a.tag+'_transfer';cmd=[py,'tools/transfer_free_pool.py','data/'+base+'.json','--tag',tag,'--projection-rounds','500']
    for c in charts:cmd+=['--chart',c]
    run('transfer',cmd)
    path='data/'+tag+'.json'
    if json.loads(Path(path).read_text())['status']!='UNVERIFIED_FINITE_UNSAT':
        run('loop',[py,'tools/focus_normalform_cover_loop.py',path,'--tag',a.tag+'_loop','--max-steps','8','--budget','450','--general-frames'])
        loop=json.loads(Path('data',a.tag+'_loop_loop.json').read_text());path=loop['latest_cover']
    status=json.loads(Path(path).read_text())['status'];u1=resource.getrusage(resource.RUSAGE_CHILDREN)
    out=dict(index=a.index,status=status,latest_cover=path,steps=steps,cpu_seconds=time.process_time()-start+u1.ru_utime+u1.ru_stime-u0.ru_utime-u0.ru_stime,whole_node_verified_exact=False)
    Path('data',a.tag+'_pilot.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
