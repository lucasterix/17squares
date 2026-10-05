"""Vollständige freie Produktfenster auf restlichen Bildbelegungen erzeugen.

Die Geometriekörper werden jeweils frisch in zwei Sprachen geprüft. Die endliche
UNSAT-Suche ist weiterhin nur numerisch, bis der gesamte Deck nachgespielt ist.
"""
import argparse,json,os,subprocess,resource,time
from pathlib import Path
def main():
    ap=argparse.ArgumentParser();ap.add_argument('cover');ap.add_argument('--tag',required=True);ap.add_argument('--max-steps',type=int,default=20);ap.add_argument('--budget',type=float,default=120);ap.add_argument('--initial-chart');a=ap.parse_args();py=os.environ['PY'];start=time.process_time();u0=resource.getrusage(resource.RUSAGE_CHILDREN);current=a.cover;steps=[]
    def run(cmd,log):
        with Path(log).open('w') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
        assert r.returncode==0,(cmd,log)
    status='OPEN'
    for k in range(a.max_steps):
        p=json.loads(Path(current).read_text())
        if p['status']=='UNVERIFIED_FINITE_UNSAT':status=p['status'];break
        if p['status']!='OPEN':status='OPEN_SEARCH_UNKNOWN';break
        if k==0 and a.initial_chart: chart=a.initial_chart
        else:
            inp=str(Path(current).with_name(Path(current).stem+'_open_input.json'));tag=a.tag+'_p'+str(k)
            run([py,'tools/free_poly_pilot.py',inp,'--tag',tag,'--budget',str(a.budget)],'logs/'+tag+'_run.log')
            r=json.loads(Path('data',tag+'_run.json').read_text());steps.append(dict(run='data/'+tag+'_run.json',status=r['status']))
            if r['status']!='VERIFIZIERT-EXAKT_CLOSED_FREE_PRODUCT':status='OPEN_PRODUCT_NOT_CLOSED';break
            chart=r['certificate']
        tag=a.tag+'_pool'+str(k)
        run([py,'tools/transfer_free_pool.py',current,'--chart',chart,'--tag',tag,'--projection-rounds','500'],'logs/'+tag+'_transfer.log')
        current='data/'+tag+'.json'
    else:status=json.loads(Path(current).read_text())['status']
    u=resource.getrusage(resource.RUSAGE_CHILDREN);out=dict(status=status,initial_cover=a.cover,latest_cover=current,steps=steps,cpu_seconds=time.process_time()-start+u.ru_utime+u.ru_stime-u0.ru_utime-u0.ru_stime,whole_original_node_verified_exact=False)
    Path('data',a.tag+'_loop.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
