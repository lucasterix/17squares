"""Begrenzter Produktpass auf sämtlichen offenen Boxen eines geprüften Baums.

Keine neuen Lage- oder Winkelverzweigungen: alte offene Blätter bleiben
erhalten, wenn kein rational negativer gemeinsamer Zeuge gefunden wird.
"""
import argparse,json,time,hashlib
from pathlib import Path
from fractions import Fraction as F
from poly_core import local_jets
from poly_product_search import search
from verify_poly_chart import verify
def main():
    ap=argparse.ArgumentParser();ap.add_argument('source');ap.add_argument('--tag',required=True);ap.add_argument('--budget',type=float,default=900);a=ap.parse_args();start=time.process_time();path=Path(a.source);d=json.loads(path.read_text());tasks=[];v=verify(path,on_open=lambda name,rows,used,c,r,pairs:tasks.append((name,rows,c,r)));j=json.loads(path.with_name(path.stem+'_js_verify.json').read_text());assert v['certificate_sha256']==j['certificate_sha256'];tasks.sort(key=lambda z:-z[0].count('.'));history=[];changed=0;productclosed=0
    for name,rows,c,r in tasks:
        if time.process_time()-start>a.budget:break
        w,products,mt=search(local_jets(rows,c,r),c,r)
        b=F(mt['exact_upper']) if 'exact_upper' in mt else None;closed=b is not None and b<0
        if closed:
            d['nodes'][name]=dict(kind='local_product_closed' if products else 'local_closed',bound_method='aggregate_monomials_v1',weights=list(map(str,w)),upper=str(b))
            if products:d['nodes'][name]['products']=products;productclosed+=1
            changed+=1
        info=dict(path=name,closed=closed,products=len(products),upper=float(b) if b is not None else None,status=mt['status'],cpu=time.process_time()-start);history.append(info)
        if len(history)%10==0:print('SWEEP '+json.dumps(dict(evaluated=len(history),new_closed=changed,product_closed=productclosed,cpu=time.process_time()-start)),flush=True)
    d['closed_leaves']+=changed;d['open_leaves']-=changed;d['chart_closed']=d['open_leaves']==0;d['product_sweep']=dict(source_sha256=v['certificate_sha256'],evaluated=len(history),new_closed=changed,product_closed=productclosed,cpu=time.process_time()-start);dest=Path('data',a.tag+'.json');dest.write_text(json.dumps(d,indent=2));Path('data',a.tag+'_search.json').write_text(json.dumps(dict(source_replay=v,history=history,statistics=d['product_sweep']),indent=2));print('RESULT '+json.dumps(dict(certificate=str(dest),closed=d['closed_leaves'],open=d['open_leaves'],statistics=d['product_sweep'],whole_test_node_closed=False)),flush=True)
if __name__=='__main__':main()
