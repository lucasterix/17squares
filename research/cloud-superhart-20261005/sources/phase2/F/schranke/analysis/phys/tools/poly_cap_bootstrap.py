"""Bewiesene Neigungszeilen einmal an der Kartenwurzel kontrahieren.

Benutzt ausschließlich den vorhandenen exakt geprüften coordinate_contract-Typ.
Null-/Einheitsmultiplikatoren, keine LP-Suche und kein neuer geometrischer Satz.
"""
import argparse,copy,json
from pathlib import Path
from fractions import Fraction as F
from poly_core import combination,local_jets
from verify_poly_chart import verify

def main():
    ap=argparse.ArgumentParser();ap.add_argument('source');ap.add_argument('--tag',required=True);a=ap.parse_args();p=Path(a.source);d=json.loads(p.read_text());tasks=[]
    receipt=verify(p,on_open=lambda name,rows,used,c,r,pairs:tasks.append((rows,used,c,r)))
    assert tasks and d.get('adjacent_wall_caps')
    assert all(n['kind'] in ['option_split','closed','bootstrap_empty','empty_pair','open','open_budget'] for n in d['nodes'].values()),'Nur frische Karte ohne lokale Boxänderungen'
    rows,used,c,r=tasks[0];initial_len=len(rows)-4*(len(used)-len(d['forced_pairs']));rows=rows[:initial_len]
    assert len(c)==len(r)==3*d['n'];c=list(c);r=list(r)
    contracts=[]
    for index,rec in enumerate(d['adjacent_wall_caps']):
        axis=3*rec['square']+2;coefficient=rec['coefficient'];assert coefficient in [-1,1]
        if max(coefficient*t for t in [c[axis]-r[axis],c[axis]+r[axis]])<=F(rec['cap']):continue
        local=local_jets(rows,c,r);weights=[[F(0)]*len(rows) for _ in range(2)];weights[int(coefficient>0)][index]=F(1)
        bounds=[combination(local,w,r,(axis,sign)) for w,sign in zip(weights,[-1,1])]
        lo=max(c[axis]-r[axis],c[axis]-bounds[0]);hi=min(c[axis]+r[axis],c[axis]+bounds[1]);assert lo<=hi and hi-lo<2*r[axis]
        contracts.append(dict(kind='coordinate_contract',axis=axis,bound_method='separate_taylor_v1',weights=[list(map(str,w)) for w in weights],upper=list(map(str,bounds)),new_bounds=list(map(str,[lo,hi]))))
        c[axis]=(lo+hi)/2;r[axis]=(hi-lo)/2
    assert contracts
    def rename(name):assert name=='r' or name.startswith('r.');return 'r.content'+name[1:]
    nodes={}
    for name,node in d['nodes'].items():
        node=copy.deepcopy(node)
        if 'children' in node:node['children']=[rename(child) for child in node['children']]
        nodes[rename(name)]=node
    names=['r']+['r.cap'+str(i) for i in range(1,len(contracts))]+['r.content']
    for i,node in enumerate(contracts):node['child']=names[i+1];nodes[names[i]]=node
    d['nodes']=nodes;d['root_cap_bootstrap_source_sha256']=receipt['certificate_sha256'];d['root_cap_bootstrap_count']=len(contracts)
    assert all(c.isalnum() or c in '_-' for c in a.tag);out=Path('data',a.tag+'.json');out.write_text(json.dumps(d,indent=2));check=verify(out)
    print(json.dumps(dict(certificate=str(out),contracts=len(contracts),verification=check)))

if __name__=='__main__':main()
