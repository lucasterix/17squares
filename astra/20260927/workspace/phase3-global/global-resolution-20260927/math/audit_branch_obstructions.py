"""Small exact scope audit; no solver, no changes to producer artifacts."""
from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
import hashlib, json, time, math

P = Path(__file__).resolve().parent
S = P.parents[1] / 'wave1-20260927' / 'minimizer'
t0, w0 = time.process_time(), time.monotonic()
fam = json.loads((S/'FAMILY.json').read_text())
boxes = {b['id']: b for b in fam['boxes']}
certs = [json.loads(s) for s in (S/'obstructions.jsonl').read_text().splitlines()]

def pose(box):
    ps = []
    for q in box['sq']:
        x,y,t = [sum(map(F,q[k]))/2 for k in ('x','y','t')]
        c,s = (1-t*t)/(1+t*t),2*t/(1+t*t)
        u,v = (c,s),(-s,c)
        verts = [tuple((a*u[j]+b*v[j])/2 for j in (0,1))
                 for a,b in [(1,1),(-1,1),(-1,-1),(1,-1)]]
        ps.append(((x,y),(u,v,(-c,-s),(s,-c)),verts))
    return ps, sum(map(F,box['L']))/2

def value(ps,L,row):
    if row[0] == 'wall':
        _,i,k,ax,right = row
        z = ps[i][0][ax]+ps[i][2][k][ax]
        return L-z if right else z
    _,a,b,e,k = row
    ca,_,va = ps[a]; cb,nb,_ = ps[b]
    return sum(nb[e][j]*(ca[j]-cb[j]+va[k][j]) for j in (0,1))-F(1,2)

out = []
for cert in certs:
    box = boxes[cert['id']]; ps,L = pose(box); n=len(ps)
    pieces = defaultdict(set)
    signs = defaultdict(int)
    for term in cert['terms']:
        if F(term['lambda']) == 0: continue
        row = term['row']; val = value(ps,L,row)
        signs['negative' if val<0 else 'positive' if val>0 else 'zero'] += 1
        if row[0]=='pair':
            _,a,b,e,k=row; pieces[tuple(sorted((a,b)))].add((a,b,e))
    mixed = [{'pair':list(pair),'pieces':[list(p) for p in sorted(sel)]}
             for pair,sel in sorted(pieces.items()) if len(sel)>1]
    walls = [['wall',i,k,ax,r] for i in range(n) for k in range(4)
             for ax in (0,1) for r in (0,1)]
    violated_walls=[row for row in walls if value(ps,L,row)<0]
    validpieces={}
    for i in range(n):
        for j in range(i+1,n):
            validpieces[(i,j)] = [(a,b,e) for a,b in [(i,j),(j,i)] for e in range(4)
                if all(value(ps,L,['pair',a,b,e,k])>=0 for k in range(4))]
    overlapping = [list(pair) for pair,vs in validpieces.items() if not vs]
    invalid_used = [list(p) for pair,sel in sorted(pieces.items()) for p in sorted(sel)
                    if p not in validpieces[pair]]
    out.append({'id':cert['id'],'support_size':sum(signs.values()),
                'positive_multiplier_row_values_at_midpoint':dict(signs),
                'used_pairs':len(pieces),'pairs_using_multiple_pieces':mixed,
                'single_piece_support_for_every_pair':not mixed,
                'midpoint_L':str(L),'midpoint_is_packing':not violated_walls and not overlapping,
                'midpoint_violated_wall_rows':violated_walls,
                'midpoint_overlapping_pairs':overlapping,
                'selected_pieces_invalid_at_midpoint':invalid_used})

r = {'scope':'Audit of existing union-row dual certificates, not a new geometric KKT certificate',
     'sources':{x:{'path':str(S/x),'sha256':hashlib.sha256((S/x).read_bytes()).hexdigest()}
                for x in ('FAMILY.json','obstructions.jsonl')},
     'records':out,'summary':{'certificates':len(out),
        'single_piece_supports':sum(x['single_piece_support_for_every_pair'] for x in out),
        'midpoint_packings':sum(x['midpoint_is_packing'] for x in out),
        'all_used_rows_active_at_midpoint':sum(x['positive_multiplier_row_values_at_midpoint'].get('zero',0)==x['support_size'] for x in out)},
     'cpu_s':time.process_time()-t0,'wall_s':time.monotonic()-w0}
(P/'BRANCH_OBSTRUCTION_AUDIT.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps({k:r[k] for k in ('summary','cpu_s','wall_s')}))
for x in out:
    print(x['id'], 'mixed pairs',len(x['pairs_using_multiple_pieces']),
          'midpoint rows',x['positive_multiplier_row_values_at_midpoint'],
          'bad walls',len(x['midpoint_violated_wall_rows']), 'overlapping pairs',len(x['midpoint_overlapping_pairs']))
