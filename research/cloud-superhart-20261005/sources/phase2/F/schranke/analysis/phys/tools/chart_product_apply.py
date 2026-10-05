"""Rational nachgerechnete Produktdiagnosen in ihren vollständigen Quellbaum einfügen."""
import argparse,hashlib,json
from pathlib import Path
from fractions import Fraction as F
def main():
    ap=argparse.ArgumentParser();ap.add_argument('source');ap.add_argument('probe');ap.add_argument('--tag',required=True);a=ap.parse_args();path=Path(a.source);d=json.loads(path.read_text());p=json.loads(Path(a.probe).read_text());sha=hashlib.sha256(path.read_bytes()).hexdigest();assert sha==p['source_replay']['certificate_sha256'];changed=0
    for b in p['boxes']:
        if 'exact_upper' not in b['search'] or F(b['search']['exact_upper'])>=0:continue
        name=b['path'];assert d['nodes'][name]['kind'] in ['open','open_budget']
        if b['products']:d['nodes'][name]=dict(kind='local_product_closed',bound_method='aggregate_monomials_v1',products=b['products'],weights=b['weights'],upper=b['search']['exact_upper'])
        else:d['nodes'][name]=dict(kind='local_closed',bound_method='aggregate_monomials_v1',weights=b['weights'],upper=b['search']['exact_upper'])
        changed+=1
    d['closed_leaves']+=changed;d['open_leaves']-=changed;d['chart_closed']=d['open_leaves']==0;d['product_probe_source']=dict(source_sha256=sha,probe_sha256=hashlib.sha256(Path(a.probe).read_bytes()).hexdigest());dest=Path('data',a.tag+'.json');dest.write_text(json.dumps(d,indent=2));print(json.dumps(dict(path=str(dest),new_closed=changed,closed=d['closed_leaves'],open=d['open_leaves'],full_test_node_closed=False)))
if __name__=='__main__':main()
