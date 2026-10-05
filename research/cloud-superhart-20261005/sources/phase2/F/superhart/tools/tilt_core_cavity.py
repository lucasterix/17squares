"""Rationale neigungsabhängige Hohlraumüberdeckung; kein Gitter und kein LP.

Für jedes Neigungsband wird ein garantiert enthaltenes festes Polygon gebaut.
Minkowski-Polygone dieser Kerne liefern garantierte Überschneidungsregionen.
Rationales Schneiden konvexer Polygone deckt die Lagebox eines Zielquadrats ab.
"""
import argparse,hashlib,json,time
from pathlib import Path
from fractions import Fraction as Q
from itertools import product

T=Q('4675530093604551/1000000000000000')

def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def hull(points):
    p=sorted(set(points))
    if len(p)<3:return p
    low=[];high=[]
    for x in p:
        while len(low)>1 and cross(low[-2],low[-1],x)<=0:low.pop()
        low.append(x)
    for x in reversed(p):
        while len(high)>1 and cross(high[-2],high[-1],x)<=0:high.pop()
        high.append(x)
    return low[:-1]+high[:-1]

def core(lo,hi):
    assert -Q(1,2)<lo<=hi<Q(1,2)
    t=(lo+hi)/2;e=max(abs((x-t)/(1+x*t)) for x in [lo,hi]);a=Q(1,2)/(1+2*e)
    c=(1-t*t)/(1+t*t);s=2*t/(1+t*t)
    square=[(a*(u*c-v*s),a*(u*s+v*c)) for u,v in product([-1,1],repeat=2)]
    disk=[(Q(u,2),Q(0)) for u in [-1,1]]+[(Q(0),Q(v,2)) for v in [-1,1]]
    disk += [(Q(u*p,10),Q(v*q,10)) for p,q in [(3,4),(4,3)] for u,v in product([-1,1],repeat=2)]
    assert all(x*x+y*y<=Q(1,4) for x,y in disk)
    return hull(square+disk)

def facets(polygon):
    assert len(polygon)>=3
    out=[]
    for p,q in zip(polygon,polygon[1:]+polygon[:1]):
        a=q[1]-p[1];b=p[0]-q[0];v=a*p[0]+b*p[1]
        assert all(a*x+b*y<=v for x,y in polygon)
        out.append((a,b,v))
    return out

def clip(polygon,line,inside=True):
    if not polygon:return []
    a,b,v=line
    if not inside:a,b,v=-a,-b,-v
    values=[a*x+b*y-v for x,y in polygon];out=[]
    for k,p in enumerate(polygon):
        q=polygon[(k+1)%len(polygon)];x,y=values[k],values[(k+1)%len(polygon)]
        if x<=0:out.append(p)
        if (x<0<y) or (y<0<x):
            z=x/(x-y);out.append((p[0]+z*(q[0]-p[0]),p[1]+z*(q[1]-p[1])))
    return hull(out)

def exclude(piece,lines):
    # P\R: erste strikt verletzte Halbebene. Geschlossene äußere Stücke
    # erhalten eine konservative Hülle; bloße Gleichheitsstücke sind leer.
    current=piece;outside=[]
    for line in lines:
        if not current:break
        a,b,v=line
        if max(a*x+b*y-v for x,y in current)>0:
            q=clip(current,line,False)
            if q:outside.append(q)
        current=clip(current,line,True)
    return outside

def cover(boxes,target,epsilon=Q(1,1000000),max_pieces=20000,return_pieces=False):
    assert type(target) is int and 0<=target<len(boxes) and 0<epsilon<=Q(1,100)
    cores=[core(*b[2]) for b in boxes];A=boxes[target];pieces=[hull(list(product(A[0],A[1])))];stages=[]
    # Nahe Nachbarn zuerst: beeinflusst die Zerlegung, nicht die Gültigkeit.
    midpoint=lambda b:[sum(b[k])/2 for k in range(2)]
    ma=midpoint(A)
    order=sorted([j for j in range(len(boxes)) if j!=target],key=lambda j:sum((x-y)**2 for x,y in zip(ma,midpoint(boxes[j]))))
    for j in order:
        summed=hull([(p[0]+q[0],p[1]+q[1]) for p in cores[target] for q in cores[j]])
        C=boxes[j];lines=[]
        for a,b,v in facets(summed):
            v+=a*C[0][int(a<0)]+b*C[1][int(b<0)]-epsilon*(abs(a)+abs(b));lines.append((a,b,v))
        pieces=[q for p in pieces for q in exclude(p,lines)];stages.append(dict(neighbor=j,remaining_pieces=len(pieces)))
        if not pieces or len(pieces)>max_pieces:break
    record=dict(target=target,epsilon=str(epsilon),stages=stages,remaining_pieces=len(pieces),closed=not pieces)
    return (record,pieces) if return_pieces else record

def boxes_from(d):
    n=d['n'] if 'n' in d else len(d['labels']);c=list(map(Q,d['center']));r=list(map(Q,d['radii']));assert len(c)==len(r)==3*n and min(r)>=0
    return [[[c[3*i+k]-r[3*i+k],c[3*i+k]+r[3*i+k]] for k in range(3)] for i in range(n)]

def verify(path):
    start=time.process_time();raw=Path(path).read_bytes();d=json.loads(raw);assert d['type']=='tilt_core_cavity_v1' and Q(d['T'])==T and d['labels']==list(range(d['n']))
    boxes=boxes_from(d);rec=cover(boxes,d['proof']['target'],Q(d['proof']['epsilon']));assert rec==d['proof'] and rec['closed'] and d['chart_closed'] and d['open_leaves']==0
    out=dict(status='PASS_EXACT_CLOSED_TILT_CORE_CAVITY',certificate_sha256=hashlib.sha256(raw).hexdigest(),n=d['n'],target=rec['target'],stages=len(rec['stages']),chart_closed=True,open_leaves=0,full_test_node_closed=False,cpu=time.process_time()-start)
    Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(out,indent=2));return out

def verify_angle(path):
    start=time.process_time();raw=Path(path).read_bytes();d=json.loads(raw);assert d['type']=='tilt_core_angle_cover_v1' and Q(d['T'])==T and d['labels']==list(range(d['n']))
    boxes=boxes_from(d);target=d['target'];assert type(target) is int and 0<=target<len(boxes);lo,hi=boxes[target][2];previous=lo;remaining=[];closed=0
    assert d['cells']
    for cell in d['cells']:
        a,b=map(Q,cell['interval']);assert a==previous and a<b<=hi;previous=b
        if cell['proof'] is None:remaining.append([a,b]);continue
        sub=[[axis[:] for axis in box] for box in boxes];sub[target][2]=[a,b];p=cell['proof'];r=cover(sub,target,Q(p['epsilon']));assert r==p and r['closed'];closed+=1
    assert previous==hi
    outbounds=None if not remaining else [str(remaining[0][0]),str(remaining[-1][1])]
    assert d['remaining_bounds']==outbounds and d['closed_cells']==closed and d['chart_closed']==(not remaining)
    out=dict(status='PASS_EXACT_'+('CLOSED' if not remaining else 'PARTIAL')+'_TILT_CORE_ANGLE_COVER',certificate_sha256=hashlib.sha256(raw).hexdigest(),n=d['n'],target=target,cells=len(d['cells']),closed_cells=closed,remaining_bounds=outbounds,chart_closed=not remaining,open_leaves=len(remaining),full_test_node_closed=False,cpu=time.process_time()-start)
    Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(out,indent=2));return out

def generate_angle(source,tag,target,N=16):
    start=time.process_time();sp=Path(source);d=json.loads(sp.read_text());boxes=boxes_from(d);lo,hi=boxes[target][2];assert lo<hi;cells=[]
    for i in range(N):
        sub=[[axis[:] for axis in box] for box in boxes];sub[target][2]=[lo+(hi-lo)*Q(i,N),lo+(hi-lo)*Q(i+1,N)];rec=cover(sub,target);cells.append(dict(interval=list(map(str,sub[target][2])),proof=rec if rec['closed'] else None))
    remaining=[c['interval'] for c in cells if c['proof'] is None]
    out=dict(type='tilt_core_angle_cover_v1',T=str(T),n=len(boxes),labels=list(range(len(boxes))),center=d['center'],radii=d['radii'],target=target,cells=cells,closed_cells=sum(c['proof'] is not None for c in cells),remaining_bounds=[remaining[0][0],remaining[-1][1]] if remaining else None,chart_closed=not remaining,source=dict(path=str(sp),sha256=hashlib.sha256(sp.read_bytes()).hexdigest()),cpu=time.process_time()-start)
    out['open_leaves']=len(remaining);out['closed_leaves']=out['closed_cells'];p=Path('data',tag+'.json');p.write_text(json.dumps(out,indent=2));return p,verify_angle(p)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('source');ap.add_argument('--tag');ap.add_argument('--target',type=int);ap.add_argument('--verify',action='store_true');ap.add_argument('--angle-cells',type=int,default=0);a=ap.parse_args()
    if a.verify:
        d=json.loads(Path(a.source).read_text());print(json.dumps((verify_angle if d['type']=='tilt_core_angle_cover_v1' else verify)(a.source)));return
    if a.angle_cells:
        assert a.tag and a.target is not None and all(x.isalnum() or x in '_-' for x in a.tag) and 1<=a.angle_cells<=128
        p,r=generate_angle(a.source,a.tag,a.target,a.angle_cells);print(json.dumps(dict(certificate=str(p),verification=r)));return
    start=time.process_time();source=Path(a.source);d=json.loads(source.read_text());boxes=boxes_from(d);attempts=[]
    order=[a.target] if a.target is not None else sorted(range(len(boxes)),key=lambda j:boxes[j][2][1]-boxes[j][2][0],reverse=True)
    for target in order:
        rec=cover(boxes,target);attempts.append(rec);print('TRY '+json.dumps(rec),flush=True)
        if rec['closed']:
            assert a.tag and all(x.isalnum() or x in '_-' for x in a.tag)
            out=dict(type='tilt_core_cavity_v1',T=str(T),n=len(boxes),labels=list(range(len(boxes))),center=d['center'],radii=d['radii'],proof=rec,source=dict(path=str(source),sha256=hashlib.sha256(source.read_bytes()).hexdigest()),chart_closed=True,closed_leaves=1,open_leaves=0,full_test_node_closed=False,cpu=time.process_time()-start)
            path=Path('data',a.tag+'.json');path.write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps(verify(path)));return
    print('RESULT '+json.dumps(dict(evidence='EXAKTE_KERNKONSTRUKTION_KEIN_ABSCHLUSS',attempts=len(attempts),closed=False,cpu=time.process_time()-start)))

if __name__=='__main__':main()
