# DIAGNOSTIC (exact values, informational): list the tightest line constraints of a witness.
import sys, json
sys.path.insert(0,'..'); sys.path.insert(0,'.')
from fractions import Fraction as F
import exact_geom as G
d=json.load(open(sys.argv[1])); L=F(d['L'])
sq=[(F(q['x']),F(q['y']),F(q['cos']),F(q['sin'])) for q in d['squares']]
polys=[G.square_vertices(q) for q in sq]; box=[(F(0),F(0)),(L,F(0)),(L,L),(F(0),L)]
res=[]
for n in G.DIRECTIONS:
    bps=sorted(set(G.dot(p,n) for P in polys+[box] for p in P))
    for k in range(len(bps)-1):
        a,b=bps[k],bps[k+1]; t1=a+(b-a)/3; t2=a+2*(b-a)/3
        S1=G.chord_extent(box,n,t1)
        g1=sum(G.chord_extent(P,n,t1) for P in polys)-S1
        g2=sum(G.chord_extent(P,n,t2) for P in polys)-G.chord_extent(box,n,t2)
        res.append((float(2*g1-g2),n,float(a),float(S1)))
        res.append((float(2*g2-g1),n,float(b),float(S1)))
res.sort(reverse=True)
for r in res[:12]: print(r)
