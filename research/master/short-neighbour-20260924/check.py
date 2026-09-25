"""Author exact controls and scope comparisons; not a non-author proof audit."""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import json, hashlib
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def J(a): return (-a[1],a[0])
def neg(a): return tuple(-x for x in a)
def vertices(p,u):
    v=J(u)
    return [tuple(p[k]+(s*u[k]+t*v[k])/2 for k in range(2)) for s,t in product((-1,1),repeat=2)]
def gap(p,u,q,v):
    A,B=vertices(p,u),vertices(q,v)
    return max(min(dot(n,b) for b in B)-max(dot(n,a) for a in A)
               for z in (u,J(u),v,J(v)) for n in (z,neg(z)))
def graph(P):
    E=[(i,j) for i,j in combinations(range(len(P)),2) if dot(sub(P[i],P[j]),sub(P[i],P[j]))<F(5,4)]
    G=[set() for _ in P]
    for i,j in E:G[i].add(j);G[j].add(i)
    C=[];left=set(range(len(P)))
    while left:
        i=min(left);left.remove(i);todo=[i];part=[]
        while todo:
            i=todo.pop();part.append(i)
            for j in G[i]&left:left.remove(j);todo.append(j)
        C.append(sorted(part))
    triangles=[(i,j,k) for i,j,k in combinations(range(len(P)),3) if j in G[i] and k in G[i] and k in G[j]]
    return E,G,C,triangles

def inspect(path,legal):
    raw=path.read_bytes();d=json.loads(raw);S=d['squares'];P=[(F(s['x']),F(s['y'])) for s in S];U=[(F(s['cos']),F(s['sin'])) for s in S]
    for u in U:assert dot(u,u)==1
    L=F(d['L'])
    for p,u in zip(P,U):
        assert all(0<=x<=L and 0<=y<=L for x,y in vertices(p,u))
    for i,j in combinations(range(len(P)),2):
        delta=sub(P[i],P[j]);w=abs(dot(U[i],U[j]))+abs(dot(J(U[i]),U[j]))
        assert dot(delta,delta)>=((1+w)/2)**2
    E,G,C,T=graph(P);assert not T and max(map(len,G))<=4
    for i in range(len(P)):
        ports=[]
        for j in G[i]:
            v=sub(P[j],P[i]);xy=(dot(U[i],v),dot(J(U[i]),v));vals=(xy[0],-xy[0],xy[1],-xy[1]);port=[k for k,x in enumerate(vals) if x>=1]
            assert len(port)==1;ports.append(port[0])
        assert len(ports)==len(set(ports))
    overlaps=[(i,j) for i,j in combinations(range(len(P)),2) if gap(P[i],U[i],P[j],U[j])<0]
    for i,j in E:assert (i,j) not in overlaps
    component={i:k for k,c in enumerate(C) for i in c}
    for i,j in overlaps:assert component[i]!=component[j]
    for c in C:
        assert all(dot(U[i],U[j])>F(9,10) for i,j in combinations(c,2))
    if legal:assert not overlaps
    else:assert len(overlaps)==10
    return {'input':str(path.relative_to(ROOT)),'sha256':hashlib.sha256(raw).hexdigest(),'edges':E,'edge_count':len(E),'components':C,'degrees':list(map(len,G)),'triangle_count':len(T),'all_ports_valid':True,'overlaps':overlaps,'all_overlaps_between_components':True,'all_within_component_pairs_fully_disjoint':True,'all_vertices_contained':True,'all_distance_angle_inequalities':True,'each_component_frames_in_common_pi_over_6_interval':True}

axis=(F(1),F(0))
def points(raw):return [(F(x),F(y)) for x,y in raw]
T=points([(0,0),(1,0),(F(1,2),1)])
assert all(gap(T[i],axis,T[j],axis)>=0 for i,j in combinations(range(3),2))
assert sorted(dot(sub(T[i],T[j]),sub(T[i],T[j])) for i,j in combinations(range(3),2))==[1,F(5,4),F(5,4)]
S=points([(0,0),(1,F(1,2)),(1,-F(1,2)),(-1,F(1,2)),(-1,-F(1,2)),(0,1),(0,-1)])
assert all(gap(S[i],axis,S[j],axis)>=0 for i,j in combinations(range(7),2))
assert all(dot(p,p)<=F(5,4) for p in S[1:])
# Rotation invariance of the exact sharpness control.
u=(F(3,5),F(4,5));v=J(u)
RS=[(p[0]*u[0]+p[1]*v[0],p[0]*u[1]+p[1]*v[1]) for p in S]
assert all(gap(RS[i],u,RS[j],u)>=0 for i,j in combinations(range(7),2))
F3=points([(0,0),(F(21,20),0),(F(21,40),F(9,10))]);D=[dot(sub(F3[i],F3[j]),sub(F3[i],F3[j])) for i,j in combinations(range(3),2)]
assert D==[F(441,400),F(1737,1600),F(1737,1600)]
assert all(F(26,25)**2<d<F(53,50)**2 for d in D)
assert F(26,25)-F(3,1000)>1 and F(53,50)+F(3,1000)<F(11,10) and F(11,10)**2<F(5,4)
# A separate degree-five obstruction, with no short triangles and no disk overlap.
F6=points([(0,0),(F(11,10),0),(F(17,50),F(21,20)),(-F(89,100),F(13,20)),(-F(89,100),-F(13,20)),(F(17,50),-F(21,20))])
assert all(dot(sub(p,q),sub(p,q))>1 for p,q in combinations(F6,2))
E,G,C,tri=graph(F6);assert len(E)==5 and len(G[0])==5 and not tri
out={'arithmetic':'exact fractions, direct vertex SAT; author controls only','sharp_triangle':[[str(x) for x in p] for p in T],'sharp_degree_six':[[str(x) for x in p] for p in S],'strict_triangle_obstruction_squared_distances':list(map(str,D)),'triangle_uniform_centre_radius':'1/1000','strict_degree_five_obstruction':[[str(x) for x in p] for p in F6],'degree_five_obstruction_graph_edges':E,'comparisons':[inspect(ROOT/'research/master/spatial-structure-20260924/inputs/e1v.json',True),inspect(ROOT/'research/master/joint-model-20260924/WITNESS_SIMPLE.json',False)]}
assert out['comparisons'][0]['edges']==out['comparisons'][1]['edges'] and len(out['comparisons'][0]['edges'])==13
assert len(out['comparisons'][0]['components'])==6
(HERE/'CHECKS.json').write_text(json.dumps(out,indent=2)+'\n')
print('PASS: sharp contacts, degree-six boundary, all-angle triple/degree-five obstructions, legal E1V, and exact joint-witness interface comparison')
