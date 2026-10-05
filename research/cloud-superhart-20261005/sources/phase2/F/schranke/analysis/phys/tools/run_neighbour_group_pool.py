"""Eigener begrenzter Pilotpool: einzelne vollständige Slot-Nachbarschaften."""
import os,json,sys,subprocess,time,argparse
from pathlib import Path
S=Path(os.environ['S'])
def main():
    p=argparse.ArgumentParser();p.add_argument('--labels',default='2,3,4,5,10,11,12,13,14');p.add_argument('--budget',type=float,default=240);p.add_argument('--maxit',type=int,default=40);a=p.parse_args();start=time.monotonic();records=[];labels=list(map(int,a.labels.split(',')))
    for label in labels:
        tag=f'charge_grid_0_grow{label}_union';log=Path('logs',tag+'.log');cmd=[sys.executable,'tools/neighbour_union_charge.py',f'data/charge_grid_0_grow{label}_guide.json','state/f10_c3_r.2.4.3_I0.pkl','--weights-state','state/charge_grid_0_skeleton11_opt.pkl','--tag',tag,'--optimize','--budget',str(a.budget),'--maxit',str(a.maxit)];env=dict(os.environ,LP_TLIM='60',LP_TLIM2='90')
        with log.open('w') as f:r=subprocess.run(cmd,cwd=S,env=env,stdout=f,stderr=subprocess.STDOUT)
        record=dict(label=label,exit_code=r.returncode,log=str(log))
        if r.returncode==0:
            d=json.load(open(Path('data',tag+'.json')));record.update(cpu=d['cpu'],fixed_surplus=d['fixed']['surplus'],optimized_status=d.get('optimized',{}).get('status'),full_float_closed=d.get('optimized',{}).get('full_float_excluded',d['fixed']['surplus']>d['fixed']['cost']*1e-5),surplus=d.get('optimized',d['fixed'])['surplus'])
        records.append(record);out=dict(evidence='NUMERISCH',planned_labels=labels,completed=records,cpu_completed=sum(x.get('cpu',0) for x in records),whole_test_node_closed=False);Path('data/charge_grid_0_neighbour_group_pool.json').write_text(json.dumps(out,indent=2));print('GROUP '+json.dumps(record),flush=True)
        if r.returncode!=0:break
    print('RESULT '+json.dumps(out),flush=True)
if __name__=='__main__':main()
