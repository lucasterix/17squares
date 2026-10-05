"""Suchheuristik: aus einem freien Körper entbehrliche Quadrate entfernen.

Jede akzeptierte Verkleinerung hat einen frischen vollständigen Doppel-Replay.
Die kleinere Konfiguration liefert anschließend eine breit übertragbare Karte.
"""
import argparse,json,os,subprocess,resource,time
from pathlib import Path
def main():
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('--tag',required=True);ap.add_argument('--budget',type=float,default=45);ap.add_argument('--min-n',type=int,default=8);a=ap.parse_args();py=os.environ['PY']
    original=json.loads(Path(a.input).read_text());rows=list(range(len(original['labels'])));accepted=[];attempts=[];start=time.process_time();u0=resource.getrusage(resource.RUSAGE_CHILDREN)
    # Broad angle boxes and peripheral squares are attempted first.
    from fractions import Fraction as Q
    order=sorted(rows,key=lambda i:Q(original['radii'][3*i+2]),reverse=True)
    for index in order:
        if len(rows)<=a.min_n:break
        selected=[i for i in rows if i!=index];tag=a.tag+'_drop'+str(index)
        d=dict(type='geometric_local_poly_input_v1',labels=list(range(len(selected))),center=[original['center'][3*i+j] for i in selected for j in range(3)],radii=[original['radii'][3*i+j] for i in selected for j in range(3)],source=dict(input=a.input,rows=selected))
        inp=Path('data',tag+'_input.json');inp.write_text(json.dumps(d,indent=2)+'\n')
        with Path('logs',tag+'_run.log').open('w') as f:r=subprocess.run([py,'tools/free_poly_pilot.py',str(inp),'--tag',tag,'--budget',str(a.budget)],stdout=f,stderr=subprocess.STDOUT)
        if r.returncode:attempts.append(dict(removed=index,status='OPEN_TOOL_FAILURE'));continue
        run=json.loads(Path('data',tag+'_run.json').read_text());record=dict(removed=index,status=run['status'],run='data/'+tag+'_run.json',remaining=len(selected));attempts.append(record)
        if run['status']=='VERIFIZIERT-EXAKT_CLOSED_FREE_PRODUCT':rows=selected;accepted.append(run['certificate'])
        u=resource.getrusage(resource.RUSAGE_CHILDREN);out=dict(evidence='EXACT_LOCAL_PRODUCTS; NUMERISCH_SEARCH_HEURISTIC',source=a.input,rows=rows,accepted=accepted,attempts=attempts,cpu_seconds=time.process_time()-start+u.ru_utime+u.ru_stime-u0.ru_utime-u0.ru_stime,whole_original_node_closed=False)
        Path('data',a.tag+'_minimize.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(record),flush=True)
    print(json.dumps(dict(rows=rows,certificate=accepted[-1] if accepted else None)))
if __name__=='__main__':main()
