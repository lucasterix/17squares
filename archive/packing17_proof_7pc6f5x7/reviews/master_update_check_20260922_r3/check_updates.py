"""Master update check: new constants and full certificate tilings.

Only rational decisions. Reuses the mathematical Machin/Taylor method of the
master's earlier kernel; no worker code is imported. This is NOT a third
replay of SC1's geometric inequalities; their independent replay is reported
separately by xaudit-family-B.
"""
from fractions import Fraction as F
from pathlib import Path
from collections import Counter
import hashlib,json

ROOT=Path(__file__).resolve().parents[2]
DEN=10**36
def down(x): return F(x.numerator*DEN//x.denominator,DEN)
def up(x): return -down(-x)
def atan(n):
    x=F(1,n)
    a=sum((-1)**k*x**(2*k+1)/F(2*k+1) for k in range(30))
    return down(a),up(a+x**61/61)
a,b=atan(5),atan(239)
PI=(down(16*a[0]-4*b[1]),up(16*a[1]-4*b[0]))
def series(x,sine):
    assert 0<=x<=1
    term=x if sine else F(1); total=term
    for j in range(1,20):
        term*=-x*x/F((2*j)*(2*j+1) if sine else (2*j-1)*(2*j))
        total+=term
    term*=-x*x/F(40*41 if sine else 39*40)
    return down(total),up(total+term)
def trig(lo,hi):
    sn=(series(lo,True)[0],series(hi,True)[1])
    cs=(series(hi,False)[0],series(lo,False)[1])
    return sn,cs,(down(sn[0]+cs[0]),up(sn[1]+cs[1]))
def degrees(t):
    return trig(F(t)*PI[0]/180,F(t)*PI[1]/180)

V=F(11689,2500);s=F(3937,4000);g=V-4;D=V-3*s
f=lambda w:w-g*(w*w-1)
w=degrees(F(149,20))[2]
FC=(2+3/w[1],2+3/w[0])
assert FC[0]>=F('4.675658464')>V
assert FC[1]<F('4.675658465') # the former rounded-up manuscript value
w746=degrees(F(373,50))[2]
assert 2+3/w746[0]<V
q2=F('1.41421356');assert q2*q2<2
SCsmall=f(F(1041,1000))+q2-g-D
SClarge=2*f(F(6311,5000))-D
assert SCsmall==F(571691,2500000000)>0
assert SClarge==F(2727731,31250000000)>0
assert degrees(F('2.40'))[2][1]<F(1041,1000)
assert degrees(F('18.19'))[2][1]<F(6311,5000)
assert 2*(V-2-2*s)**2<1

sigma=down(1/trig(F(1,64),F(1,64))[2][1])
sn,cs,wb=degrees(F('8.03'))
bmin=down(1/wb[1]);room=V-4*sigma
z=down(wb[0]/2-room*sn[1]*cs[1])
assert sigma>=bmin and 2+sigma+2*bmin>V and 5*sigma>V
assert F(1,2)<room<1
low=max([V-1-3*sigma]+[V-1-(7-2*k)*bmin/2-z-k*sigma for k in (1,2,3)])
high=min([sigma]+[1+(2*k-1)*bmin/2+z-k*sigma for k in (1,2,3)])
assert high-low>F(58,10**6)

# Independent strip tiling check, not just an area comparison.
U=F(41422,100000);all_counts=Counter();tiles=[]
for k in range(4):
 for r in range(4):
    path=ROOT/f'responses/r3_20260922/family-B/cert_k{k}r{r}.jsonl'
    data=path.read_bytes();rows=[json.loads(line) for line in data.splitlines()]
    boxes=[];counts=Counter()
    for row in rows:
        assert (row['k'],row['r'])==(k,r)
        assert row['status'] in ('OK','F<=D')
        counts[row['status']]+=1
        x0,x1=map(F,row['u1']);y0,y1=map(F,row['u2'])
        assert -U<=x0<x1<=U and -U<=y0<y1<=U
        boxes.append((x0,x1,y0,y1))
    cuts=sorted({x for b in boxes for x in b[:2]})
    assert cuts[0]==-U and cuts[-1]==U
    for left,right in zip(cuts,cuts[1:]):
        mid=(left+right)/2
        spans=sorted((y0,y1) for x0,x1,y0,y1 in boxes if x0<mid<x1)
        end=-U
        for a,b in spans:
            assert a==end,(k,r,'gap or overlap',left,right,a,end)
            end=b
        assert end==U
    all_counts.update(counts)
    tiles.append({'cell':[k,r],'leaves':len(rows),'strip_count':len(cuts)-1,
                  'tiling':'PASS','statuses':dict(counts),'sha256':hashlib.sha256(data).hexdigest()})
assert sum(all_counts.values())==16120
assert all_counts=={'OK':13336,'F<=D':2784}
out={'status':'PASS','FC1_lower_bound':str(down(FC[0])),
     'SC1_corollary_margins':list(map(str,[SCsmall,SClarge])),
     'FF1_b_degrees':'8.03','FF1_delta_radians':'1/64',
     'FF1_phase_window_width_lower':str(down(high-low)),
     'SC1_leaf_statuses':dict(all_counts),'SC1_tilings':tiles,
     'scope':'Own constants + complete tiling checks. SC1 geometric per-leaf replay not repeated.'}
Path(__file__).with_name('update_certificate.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='SC1_tilings'},indent=2))
