"""Messpilot: vorhandene notwendige Zeilen mit neuen rationalen Obergrenzen."""
import argparse,json,time
from pathlib import Path
from fractions import Fraction as Q
from verify_poly_chart import verify
from poly_core import local_jets,aggregate_combination
from poly_chart import search_weights
from concave_quadratic_bound import upper
def main():
    ap=argparse.ArgumentParser();ap.add_argument('source');ap.add_argument('--tag',required=True);ap.add_argument('--limit',type=int,default=50);ap.add_argument('--optimize',action='store_true');a=ap.parse_args();start=time.process_time();tasks=[]
    def collect(name,rows,used,c,r,pairs):
        if len(tasks)<a.limit:tasks.append((name,list(rows),list(c),list(r)))
    checked=verify(a.source,on_open=collect);results=[]
    for name,rows,c,r in tasks:
        jets=local_jets(rows,c,r);w,m=search_weights(jets,r)
        if w is None:results.append(dict(name=name,status='NO_WEIGHTS'));continue
        old=Q(m['exact_upper']);agg=aggregate_combination(jets,w,r);axis=upper(jets,w,r);young=upper(jets,w,r,True)
        result=dict(name=name,old_upper=str(old),aggregate_upper=str(agg),axis_upper=str(axis),young_upper=str(young),new_closed=old>=0 and min(axis,young)<0)
        if a.optimize:
            from young_quadratic_search import search
            yw,ym=search(jets,r)
            result['optimized_young']=ym
            if yw is not None and Q(ym['exact_upper'])<0:result['new_closed']=old>=0
        results.append(result)
    out=dict(evidence='NUMERISCHER_MESSPILOT_RATIONALE_SCHRANKEN_INTERN',source=a.source,source_sha256=checked['certificate_sha256'],samples=results,new_closed=sum(x.get('new_closed',False) for x in results),cpu=time.process_time()-start,whole_node_closed=False)
    Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='samples'}))
if __name__=='__main__':main()
