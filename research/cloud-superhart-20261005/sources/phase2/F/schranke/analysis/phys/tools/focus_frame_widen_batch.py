"""Verbreitert nur frei bewiesene Rahmenfenster und prüft beide Sprachen frisch."""
import argparse,json,os,subprocess,time,resource
from pathlib import Path
from fractions import Fraction as Q
from axis_pair_normalform import construct as pair_construct
from upper_left_corner_normalform import construct as corner_construct
from right_wall_axis_normalform import construct as wall_construct
from monotone_wall_push import boxes

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--prefix',required=True);ap.add_argument('--max',type=int,default=12);ap.add_argument('--tag',required=True);ap.add_argument('--general-frames',action='store_true');a=ap.parse_args();records=[];u0=resource.getrusage(resource.RUSAGE_CHILDREN);start=time.process_time()
    for k in range(a.max):
        rp=Path('data',a.prefix+f'_p{k}_run.json')
        if not rp.exists():continue
        r=json.loads(rp.read_text())
        if r['status']!='VERIFIZIERT-EXAKT_CLOSED_FREE_POCKET':continue
        d=json.loads(Path(r['input']).read_text());b=boxes(d)
        for i in [0,4,5,6]:b[i][2]=[-Q(1,2),Q(1,2)] if a.general_frames else [-Q(53,6000),Q(53,6000)]
        b[6][0]=[min(b[6][0][0],Q(7,5)),max(b[6][0][1],Q(8,5))];b[6][1]=[min(b[6][1][0],Q(1,2)),max(b[6][1][1],Q(69,100) if a.general_frames else Q(4,5))]
        d.update(center=[str(sum(v)/2) for row in b for v in row],radii=[str((v[1]-v[0])/2) for row in b for v in row])
        try:
            if a.general_frames:
                from wall_angle_restriction import construct as ar
                from axis_pair_quadrant_normalform import construct as qp
                from upper_left_corner_quadrant_normalform import construct as qc
                p=ar(d,[[0,'2/5'],[4,'17/100'],[5,'2/5'],[6,'2/5']]);q=dict(d,center=p['inner_center'],radii=p['inner_radii']);p=qp(q,6,5,True,True);q.update(center=p['inner_center'],radii=p['inner_radii']);p=qc(q,0);q.update(center=p['inner_center'],radii=p['inner_radii']);wall_construct(q,4,True,True)
            else:
                p=pair_construct(d,6,5,True,True);q=dict(d,center=p['inner_center'],radii=p['inner_radii']);p=corner_construct(q,0,True);q.update(center=p['inner_center'],radii=p['inner_radii']);wall_construct(q,4,True)
        except AssertionError as e:records.append(dict(index=k,status='OFFEN_HYPOTHESIS',reason=str(e)));continue
        tag=a.tag+f'_p{k}';p=Path('data',tag+'_input.json');p.write_text(json.dumps(d,indent=2)+'\n');log=Path('logs',tag+'.log');cmd=[os.environ['PY'],'tools/normalform_pocket_run.py',str(p),'--tag',tag,'--body',r['body']]
        if a.general_frames:cmd+=['--general-frames']
        rc=subprocess.run(cmd,stdout=log.open('w'),stderr=subprocess.STDOUT).returncode
        rr=json.loads(Path('data',tag+'_run.json').read_text());records.append(dict(index=k,input=str(p),status=rr['status'],run=f'data/{tag}_run.json',cover=rr['cover'],exit_code=rc));print(json.dumps(records[-1]),flush=True)
    u1=resource.getrusage(resource.RUSAGE_CHILDREN);out=dict(status='EXACT_WIDENED_FREE_POCKET_BATCH',records=records,cpu=time.process_time()-start+u1.ru_utime+u1.ru_stime-u0.ru_utime-u0.ru_stime,whole_root_closed=False);Path('data',a.tag+'_batch.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
