"""Endliche Optionsüberdeckung aus den tatsächlich benutzten Farkas-Zeilen.

Zunächst Diagnose; die unabhängigen Prüfer müssen Geometrie UND SAT-Replay prüfen.
"""
import argparse,hashlib,json,time
from pathlib import Path
from fractions import Fraction as F

def extract(d):
    n=d['n'];base=16*n+sum(len(g['indices'])-1 for g in d.get('orders',[]))+len(d.get('union_cuts',[]))+4*len(d['forced_pairs'])
    clauses={}
    def walk(name,path):
        node=d['nodes'][name]
        if node['kind']=='option_split':
            for option,child in zip(node['options'],node['children']):walk(child,path+[(tuple(node['pair']),option)])
            return
        if node['kind'] not in ['closed','bootstrap_empty']:return
        allweights=[]
        if node['kind']=='closed':allweights.append(node['weights'])
        else:allweights.extend(node['weights'])
        for step in node['steps']:allweights.extend(step['weights'])
        assert all(len(w)==base+4*len(path) for w in allweights)
        dependency=[]
        for k,(pair,option) in enumerate(path):
            if any(any(F(x)!=0 for x in w[base+4*k:base+4*k+4]) for w in allweights):dependency.append((*pair,option))
        key=tuple(sorted(dependency))
        if key not in clauses:clauses[key]=name
    walk('r',[])
    retained=[]
    for lits,name in sorted(clauses.items(),key=lambda x:len(x[0])):
        ss=set(lits)
        if not any(old<=ss for old,_,_ in retained):retained.append((ss,lits,name))
    return [dict(literals=[list(t) for t in lits],source_leaf=name) for _,lits,name in retained]

def solve(d,clauses,max_nodes=1000000):
    domains={tuple(p['pair']):set(p['allowed']) for p in d['selected_pairs'] if len(p['allowed'])>1}
    sets=[[(tuple(l[:2]),l[2]) for l in c['literals']] for c in clauses]
    counts={pair:sum(pair==p for cl in sets for p,o in cl) for pair in domains}
    nodes={};counter=0;opened=closed=0
    def visit(name,dom):
        nonlocal counter,opened,closed
        counter+=1;steps=[]
        if opened:
            nodes[name]=dict(kind='open_budget',steps=[]);opened+=1;return
        while True:
            changed=False
            for j,clause in enumerate(sets):
                if any(o not in dom[p] for p,o in clause):continue
                free=[(p,o) for p,o in clause if dom[p]!={o}]
                if not free:
                    nodes[name]=dict(kind='conflict',steps=steps,clause=j);closed+=1;return
                if len(free)==1:
                    pair,option=free[0];dom[pair].remove(option);steps.append(dict(clause=j,pair=list(pair),option=option));changed=True
            if not changed:break
        remain=[p for p,ds in dom.items() if len(ds)>1]
        if not remain:
            nodes[name]=dict(kind='open',steps=steps,word=[[*p,min(v)] for p,v in sorted(dom.items())]);opened+=1;return
        if counter>max_nodes:
            nodes[name]=dict(kind='open_budget',steps=steps);opened+=1;return
        pair=max(remain,key=lambda p:counts[p]/len(dom[p]));opts=sorted(dom[pair]);children=[name+'.'+str(o) for o in opts]
        nodes[name]=dict(kind='split',steps=steps,pair=list(pair),options=opts,children=children)
        for o,child in zip(opts,children):
            dd={p:set(v) for p,v in dom.items()};dd[pair]={o};visit(child,dd)
    visit('r',domains)
    return dict(nodes=nodes,closed_leaves=closed,open_leaves=opened,chart_closed=not opened)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('source');ap.add_argument('--max-nodes',type=int,default=1000000);a=ap.parse_args();p=Path(a.source);start=time.process_time();d=json.loads(p.read_text());clauses=extract(d);out=solve(d,clauses,a.max_nodes)
    out.update(type='geometric_option_pool_v1',evidence='NUMERISCH; unabhängiger Kombinations-/SAT-Prüfer erforderlich',source=str(p.resolve()),source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),clauses=clauses,full_test_node_closed=False,cpu=time.process_time()-start)
    dest=p.with_name(p.stem+'_option_pool.json');dest.write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k not in ['nodes','clauses']}))
if __name__=='__main__':main()
