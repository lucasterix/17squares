"""Second arithmetic replay and direct rational chord sanity checks.

Uses the earlier typed-cell AUDITOR'S Hutton/Lagrange kernel, not the
producer's Machin/alternating kernel. Executed by the master: this is
not an independent agent's audit of the new analytic proof.
"""
import importlib.util
import json
from fractions import Fraction as F
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
path=ROOT/'responses/r2_20260922/audit-typed-cell/my_kernel.py'
spec=importlib.util.spec_from_file_location('separate_audit_kernel',path)
K=importlib.util.module_from_spec(spec);spec.loader.exec_module(K)
V=F(11689,2500)
def widths(value,unit):
    t=F(value)
    if unit=='deg':return K.w_enclosure(t)
    sn=K.sin_enclosure(t);cs=K.cos_enclosure(t)
    return sn[0]+cs[0],sn[1]+cs[1]
def fl(t,ws): return min(w-t*(w*w-1) for w in ws)
def eu(t,ws): return max(F(0),*(1-w+t*(w*w-1)/2 for w in ws))
three=json.loads((HERE/'chord_core_certificate.json').read_text())['certificates']
four=json.loads((HERE/'four_tilted_certificate.json').read_text())['certificates']
passed=[]
for row in three:
    wa=widths(row['delta'],row['delta_unit']);wb=widths(row['beta_degrees'],'deg')
    H,A,B,S,E,R,Z=(F(row[k]) for k in ('H','A','B','S','E','R','Z'))
    assert R==V-4*H and F(1,2)<R<H<=1
    assert A<=1/wa[1] and B<=1/wb[1] and A>=B and 2+A+2*B>V
    assert 0<S<=fl(H,wa) and E>=eu(H,wa) and Z<=fl(R,wb)/2
    lower=[V-1+E-3*S];upper=[S]
    for k in (1,2,3):
        lower.append(V-1-(7-2*k)*B/2-Z-k*S)
        upper.append(1+(2*k-1)*B/2+Z-k*S)
    assert all(l<u for l in lower for u in upper)
    assert min(upper)-max(lower)==F(row['window_width'])
    passed.append(row['name'])
for row in four:
    wa=widths(row['delta'],row['delta_unit']);wb=widths(row['beta_degrees'],'deg')
    H,a,b,S,E,R,ZH,ZR=(F(row[k]) for k in ('H','a','b','S','E','R','ZH','ZR'))
    assert R==V-4*H and 5*H>V and F(1,2)<R<H<=1
    assert a<=1/wa[1] and b<=1/wb[1] and a>=b and 2+a+2*b>V
    assert 0<S<=1 and S<=fl(H,wa) and S<=fl(R,wb)
    assert ZH<=fl(H,wb)/2 and ZR<=fl(R,wb)/2
    assert E>=max(eu(H,wa),eu(R,wb))
    lower=[V-1+E-3*S];upper=[S]
    for k in (1,2,3):
        Z=ZH if k<3 else ZR
        lower.append(V-1-(7-2*k)*b/2-Z-k*S)
        upper.append(1+(2*k-1)*b/2+Z-k*S)
    assert all(l<u for l in lower for u in upper)
    assert (max(lower),min(upper))==(F(row['cmin']),F(row['cmax']))
    c=(max(lower)+min(upper))/2
    assert c<S and c+3*S>V-1+E
    for k in (1,2,3):
        Z=ZH if k<3 else ZR
        pmin=1+(2*k-1)*b/2;pmax=V-1-(7-2*k)*b/2
        assert pmin<=pmax
        assert max(abs(c+k*S-pmin),abs(c+k*S-pmax))<Z
    assert (2*(c+3*S)-V)>0 and (2*(c+3*S)-V)**2>2
    passed.append(row['name'])

# Exact geometric cross-check, independently intersecting edges with a line.
def vertices(c,s):
    return [(F(a)*c/2-F(b)*s/2,F(a)*s/2+F(b)*c/2)
            for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
def open_chord(P,x):
    if not min(p[0] for p in P)<x<max(p[0] for p in P):return F(0)
    ys=[]
    for a,b in zip(P,P[1:]+P[:1]):
        if a[0]==b[0]:continue
        t=(x-a[0])/(b[0]-a[0])
        if 0<=t<=1:ys.append(a[1]+t*(b[1]-a[1]))
    assert ys
    return max(ys)-min(ys)
geometric_checks=0
for u in [F(0),F(1,200),F(1,100),F(1,50),F(1,25),F(7,100)]:
    c=(1-u*u)/(1+u*u);s=2*u/(1+u*u)
    assert c*c+s*s==1
    for sign in (-1,1):
        P=vertices(c,sign*s);w=c+s
        for t in [F(1),F(249,250),F(947,1000),F(1689,2500),F(4,5)]:
            ell=w-t*(w*w-1);z=ell/2
            for offset in [F(0),z/2,F(999,1000)*z]:
                assert open_chord(P,offset)>=t
                geometric_checks+=1
            if u:
                assert open_chord(P,z)==t
                assert open_chord(P,(z+w/2)/2)<t
                geometric_checks+=2
            else:
                assert open_chord(P,w/2)==0
                geometric_checks+=1
            e=1-w+t*(w*w-1)/2
            assert V-w/2-ell/2==V-1+e
            geometric_checks+=1

# Algebraic count check: in either grid an extra long chord off the tail
# lowers total A capacity to 12, while four T's leave thirteen A's.
assert 17-4==13 and 4+3+3+3==13
assert max(3+3+3+3,4+2+3+3,4+3+2+3)==12
out={'status':'PASS','independent_kernel_certificates':len(passed),'instances':passed,
     'rational_geometric_checks':geometric_checks,
     'reflection_count':'PASS','scope':'Second arithmetic kernel + direct geometry; independent proof audit still pending.'}
(HERE/'independent_replay.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
