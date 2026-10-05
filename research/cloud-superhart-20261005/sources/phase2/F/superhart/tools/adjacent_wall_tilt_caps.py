"""BEWIESENE Neigungsgrenze aus einem Quadrat an der Nachbarwand.

Geometrische Herleitung: NACHBARWAND_NEIGUNG_BEWEIS.md.
Die Zeile ist eine geometrische Folge, keine zusätzliche Konfigurationsannahme.
"""
from fractions import Fraction as Q
from pathlib import Path
import hashlib,json
from math import comb
from poly_core import Jet,add,constant,variable,scale

CERT='data/adjacent_wall_tilt_cap_constants.json'
SHA='72e5aacd567e550e162fd130de8cc55575c0c57bf6557f38a53df79325e72519'

def check_constants():
    raw=Path(CERT).read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
    d=json.loads(raw);v=Q(53,6000);b=Q(1587,1024);H=Q(20711,50000)
    assert d['type']=='analytic_adjacent_wall_tilt_cap_constants_v1' and Q(d['T'])==Q(4675530093604551,10**15)
    assert v+Q(3,2)*v*v==Q(d['support_error_exact'])<Q(1,100)
    assert H+v+H*v<1 and H<Q(5,12) and 2*H/(1+H*H)<Q(3,4)
    h=lambda t:(1-t*t+2*t)/(2*(1+t*t))
    assert h(Q(1,25))==Q(337,626) and h(H)>Q(337,626)
    assert Q(1,2)+2*Q(337,626)-Q(1,100)-b-Q(371,30000)==Q(d['positive_vertical_gap'])>0
    assert Q(149,50)-Q(5,6)*Q(31,20)>Q(5,3)
    assert Q(29,100)-Q(5,3)*Q(33,100)**2==Q(217,2000)==Q(d['positive_u_coarse_margin'])>0
    coefficients=[Q(149,100)-b,Q(3,5),-Q(1,50),-Q(7,5),b+Q(49,100)]
    assert list(map(str,coefficients))==d['negative_polynomial_coefficients']
    a=Q(3,25);width=H-a
    power=[sum((coefficients[j]*comb(j,k)*a**(j-k)*width**k for j in range(k,5)),Q(0)) for k in range(5)]
    bern=[sum((power[k]*Q(comb(i,k),comb(4,k)) for k in range(i+1)),Q(0)) for i in range(5)]
    assert list(map(str,bern))==d['negative_bernstein'] and min(bern)>0
    return d

def image(box,g,T):
    pts=[]
    for xx in box[0]:
        for yy in box[1]:
            x,y=xx,yy
            for _ in range(g%4):x,y=T-y,x
            if g>=4:x,y=y,x
            pts.append((x,y))
    return [[min(p[k] for p in pts),max(p[k] for p in pts)] for k in [0,1]]+[box[2] if g<4 else [-box[2][1],-box[2][0]]]

def derive(center,radii,n,T):
    check_constants();boxes=[[[center[3*i+k]-radii[3*i+k],center[3*i+k]+radii[3*i+k]] for k in range(3)] for i in range(n)];out={}
    for a in range(n):
        for b in range(n):
            if a==b:continue
            for g in range(8):
                A=image(boxes[a],g,T);B=image(boxes[b],g,T)
                if not (T-Q(6,5)<=A[0][0]<=A[0][1]<=T-Q(4,5) and A[1][1]<=Q(4,5)):continue
                if not (T-Q(697,1024)<=B[0][0]<=B[0][1]<=T-Q(1,2) and Q(371,256)<=B[1][0]<=B[1][1]<=Q(1587,1024) and -Q(53,6000)<=B[2][0]<=B[2][1]<=Q(53,6000)):continue
                if 0<=A[2][0]<=A[2][1]<=Q(20711,50000):sign=1;cap=Q(1,25)
                elif -Q(20711,50000)<=A[2][0]<=A[2][1]<=0:sign=-1;cap=Q(3,25)
                else:continue
                coefficient=sign*(1 if g<4 else -1)
                if max(coefficient*t for t in boxes[a][2])<=cap:continue
                key=(a,coefficient)
                rec=dict(square=a,neighbor=b,g=g,local_sign=sign,coefficient=coefficient,cap=str(cap),certificate=CERT,sha256=SHA)
                if key not in out or cap<Q(out[key]['cap']):out[key]=rec
    return [out[k] for k in sorted(out)]

def jets(records,center,radii):
    return [Jet(add(constant(Q(rec['cap'])),scale(variable(3*rec['square']+2),-rec['coefficient'])),center,radii) for rec in records]
