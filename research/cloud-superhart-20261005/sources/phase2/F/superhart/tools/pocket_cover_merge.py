"""Freie Acht-Quadrate-Karte mit allen Kopienteilmengen in einen Deck einfügen.

SAT dient nur zur Auswahl. Die Ausgabe behauptet keinen exakten Abschluss;
dafür sind die beiden vollständigen unabhängigen Deckprüfer erforderlich.
"""
import argparse,hashlib,json,time
from pathlib import Path
from fractions import Fraction as Q
from free_product_cards import generate
from verify_tied_projection_cover import reconstruct, transform
from local_cadical import LocalSolver
from rational_direction_chain import try_chain,verify_record as verify_chain
from joint_projection_farkas import try_farkas,verify_record as verify_joint

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--domains',required=True);ap.add_argument('--pairs',required=True)
    ap.add_argument('--chart',required=True);ap.add_argument('--resume',required=True)
    ap.add_argument('--tag',required=True)
    ap.add_argument('--projection-rounds',type=int,default=0)
    a=ap.parse_args();start=time.process_time()
    src=json.loads(Path(a.domains).read_text())
    d=dict(type='tied_d4_projection_cover_v1',domains=a.domains,domains_sha256=sha(a.domains),
           pairs=a.pairs,pairs_sha256=sha(a.pairs),cards=[],disk_pairs=[],
           whole_node_closed_python=False,whole_node_verified_exact=False)
    raw,slots,origin,contacts=reconstruct(src,d)
    rank=[src['copy_order'].index(g) for g in range(8)]
    same={p:s for s,ps in enumerate(slots) for p in ps}
    p=json.loads(Path(a.chart).read_text())
    assert p['chart_closed'] and p['open_leaves']==0 and not p.get('wall_contacts')
    rebuilt=[[[Q(p['center'][3*s+k])-Q(p['radii'][3*s+k]),Q(p['center'][3*s+k])+Q(p['radii'][3*s+k])] for k in range(3)] for s in range(p['n'])]
    asg=p['source']['selected']
    for g in range(8):
        windows=[transform(b,g) for b in rebuilt]
        d['cards'].extend(generate(a.chart,sha(a.chart),windows,asg,raw,slots,origin,rank,g))
    old=json.loads(Path(a.resume).read_text());oldsrc=json.loads(Path(old['domains']).read_text())
    assert src['pose_outer_bounds']==oldsrc['pose_outer_bounds']
    d['cards'].extend(old['cards']);d['disk_pairs']=old['disk_pairs']
    conflicts=[p['pair'] for p in json.loads(Path(a.pairs).read_text())['pairs']]+d['disk_pairs']
    clauses=[]
    for ids in slots:
        clauses.append(' '.join(str(i+1) for i in ids)+' 0')
        clauses.extend(f'-{i+1} -{j+1} 0' for i in ids for j in ids if i<j)
    clauses.append(str(slots[0][0]+1)+' 0')
    for s in range(1,len(slots)):
        if origin[slots[s][0]][0]==origin[slots[s-1][0]][0]:
            clauses.extend(f'-{p+1} -{q+1} 0' for p in slots[s-1] for q in slots[s]
                           if rank[origin[p][2]]>rank[origin[q][2]])
    clauses.extend(f'-{i+1} -{j+1} 0' for i,j in conflicts)
    for card in d['cards']:
        if card['kind'] in ['poly_box_product','poly_d4_box_product']:
            clauses.append(' '.join(str(p+1) for group in card['groups'] for p in slots[same[group[0]]] if p not in group)+' 0')
        else:
            poses=card['poses'] if 'poses' in card else card['proof']['poses']
            clauses.append(' '.join(str(-p-1) for p in poses)+' 0')
    cnf=Path('state',a.tag+'_images.cnf')
    cnf.write_text(f'p cnf {len(raw)} {len(clauses)}\n'+'\n'.join(clauses)+'\n')
    solver=LocalSolver(cnf);code=solver.solve(30)
    for step in range(a.projection_rounds):
        if code!=10:break
        values=solver.values(len(raw));assignment=[next(i for i in ids if values[i]>0) for ids in slots]
        proof=try_chain(raw,assignment);kind='chain'
        if proof is None:proof=try_farkas(raw,assignment);kind='joint'
        if proof is None:break
        (verify_chain if kind=='chain' else verify_joint)(raw,proof)
        d['cards'].append(dict(kind=kind,proof=proof))
        solver.add([' '.join(str(-p-1) for p in proof['poses'])+' 0'])
        print(json.dumps(dict(step=step,kind=kind,poses=proof['poses'],cpu=time.process_time()-start)),flush=True)
        code=solver.solve(30)
    unclosed=None
    if code==10:
        values=solver.values(len(raw));unclosed=[next(i for i in ids if values[i]>0) for ids in slots]
        boxes=[raw[i] for i in unclosed]
        inp=dict(type='geometric_local_poly_input_v1',labels=list(range(len(slots))),
                 center=[str(sum(axis)/2) for b in boxes for axis in b],
                 radii=[str((axis[1]-axis[0])/2) for b in boxes for axis in b],
                 source=dict(tied_domains=a.domains,selected=unclosed))
        Path('data',a.tag+'_open_input.json').write_text(json.dumps(inp,indent=2)+'\n')
    solver.close()
    d.update(status='UNVERIFIED_FINITE_UNSAT' if code==20 else 'OPEN' if code==10 else 'UNKNOWN',
             evidence='NUMERISCH; unabhängige vollständige Prüfung ausstehend',unclosed=unclosed,
             steps=[],cpu=time.process_time()-start)
    path=Path('data',a.tag+'.json');path.write_text(json.dumps(d,indent=2)+'\n')
    print(json.dumps(dict(path=str(path),sha256=sha(path),cards=len(d['cards']),status=d['status'],unclosed=unclosed,cpu=d['cpu'])))

if __name__=='__main__':main()
