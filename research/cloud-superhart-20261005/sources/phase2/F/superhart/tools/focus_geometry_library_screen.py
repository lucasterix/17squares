"""NUMERISCH: vollständige diskrete Überdeckung mit festen freien Körpern.

Jeder Erfolg braucht danach einen frischen vollständigen Doppel-Replay.
Fehler und nicht ausgeschlossene Profile bleiben offen.
"""
import argparse,json,os,subprocess,resource,time
from pathlib import Path
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--start',type=int,default=0);ap.add_argument('--count',type=int,default=30);ap.add_argument('--tag',required=True);a=ap.parse_args();py=os.environ['PY']
    indices=json.loads(Path('data/renewed_geometry_screen_indices.json').read_text())[a.start:a.start+a.count]
    pools=['focus_f11c3_generic33_wide_pool','focus_f11c3_generic41_pool','focus_f10c4_generic0b_compressed_pool','focus_f11c3_general50_compressed_pool','renewed_f11c3_51_transfer','renewed_f11c3_52_transfer','renewed_f11c3_32_loop_pool1','renewed_f10c4_6_free_pool2']
    charts=[]
    for tag in pools:
        p=json.loads(Path('data',tag+'.json').read_text());charts.extend(c['path'] for c in p['cards'] if c['kind'] in ['poly_box_product','poly_d4_box_product'])
    charts=list(dict.fromkeys(charts));records=[];start=time.process_time();u0=resource.getrusage(resource.RUSAGE_CHILDREN)
    def save():
        u=resource.getrusage(resource.RUSAGE_CHILDREN);d=dict(evidence='NUMERISCH_FINITE_COVER_SEARCH',charts=charts,records=records,cpu_seconds=time.process_time()-start+u.ru_utime+u.ru_stime-u0.ru_utime-u0.ru_stime,complete=len(records)==len(indices),whole_roots_closed=False)
        Path('data',a.tag+'_screen.json').write_text(json.dumps(d,indent=2)+'\n')
    for index in indices:
        tag=a.tag+'_i'+str(index);base=tag+'_base';row=dict(index=index,status='OPEN_TOOL_FAILURE')
        with Path('logs',tag+'_base.log').open('w') as out:r=subprocess.run([py,'tools/tied_projection_cover.py','--index',str(index),'--tag',base,'--cpu-limit','30','--max-cards','0','--all-classes','--min-local','17','--physical-copy-order','--corner-contact-normal-form'],stdout=out,stderr=subprocess.STDOUT)
        if r.returncode==0:
            command=[py,'tools/transfer_free_pool.py','data/'+base+'.json','--tag',tag,'--projection-rounds','500']
            for c in charts:command+=['--chart',c]
            with Path('logs',tag+'_transfer.log').open('w') as out:r=subprocess.run(command,stdout=out,stderr=subprocess.STDOUT)
            if r.returncode==0:
                path='data/'+tag+'.json';d=json.loads(Path(path).read_text());row.update(status=d['status'],cover=path,cards=len(d['cards']))
        records.append(row);save();print(json.dumps(row),flush=True)
    save()
if __name__=='__main__':main()
