"""Exakter Quellreplay und begrenzter gemeinsamer Quadratpolynom-Pilot."""
import argparse,json,time
from pathlib import Path
from poly_core import local_jets
from poly_square_search import search
from verify_poly_chart import verify

def main():
    ap=argparse.ArgumentParser();ap.add_argument('source');ap.add_argument('--tag',required=True);ap.add_argument('--samples',type=int,default=8);a=ap.parse_args();start=time.process_time();tasks=[]
    v=verify(a.source,on_open=lambda name,rows,used,c,r,pairs:tasks.append((name,rows,c,r)))
    tasks.sort(key=lambda z:-z[0].count('.'));out=[]
    for name,rows,c,r in tasks[:a.samples]:
        w,forms,mt=search(local_jets(rows,c,r),c,r)
        info=dict(path=name,search=mt,forms=forms,weights=list(map(str,w)) if w is not None else None)
        out.append(info);print('BOX '+json.dumps(dict(path=name,search=mt,cpu=time.process_time()-start)),flush=True)
    report=dict(type='local_square_polynomial_probe_v1',evidence='NUMERISCH; rationale Schranken intern berechnet',source=a.source,source_replay=v,boxes=out,cpu=time.process_time()-start,whole_test_node_closed=False)
    Path('data',a.tag+'.json').write_text(json.dumps(report,indent=2));print('RESULT '+json.dumps({k:v for k,v in report.items() if k!='boxes'}),flush=True)
if __name__=='__main__':main()
