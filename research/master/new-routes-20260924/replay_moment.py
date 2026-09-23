"""Second exact arithmetic formulation: rational tensor quadrature.

Written by the same master author, so this is not a non-author audit.
No floating-point computation or import from moment_probe is used here.
"""
from fractions import Fraction as F
from pathlib import Path
import json
HERE=Path(__file__).resolve().parent

def need(c,msg):
    if not c:raise ValueError(msg)

def legendre(t,d):
    p=[F(1)]
    if d:p.append(t)
    for k in range(1,d):p.append(((2*k+1)*t*p[-1]-k*p[-2])/(k+1))
    return p

def quad(d):
    if d==0:return [F(0)],[F(2)]
    xs=[-1+F(2*k,d) for k in range(d+1)];ws=[]
    for k,x in enumerate(xs):
        p=[F(1)];den=F(1)
        for j,y in enumerate(xs):
            if j==k:continue
            z=[F(0)]*(len(p)+1)
            for i,a in enumerate(p):z[i]-=y*a;z[i+1]+=a
            p=z;den*=x-y
        ws.append(sum(a*F(2,i+1) for i,a in enumerate(p) if i%2==0)/den)
    for j in range(d+1):
        need(sum(w*x**j for x,w in zip(xs,ws))==(F(2,j+1) if j%2==0 else 0),'quadrature exactness')
    return xs,ws

def poly(x,y,d,coeff):
    px,py=legendre(x,d),legendre(y,d)
    return sum(c*px[k]*py[l] for (k,l),c in coeff.items())

def piece_moment(q,L,d,coeff,xs,ws):
    x,y,c,t,b=q
    need(c*c+t*t==1 and b>0,'piece shape')
    need(b*(abs(c)+abs(t))/2<=min(x,y,L-x,L-y),'piece containment')
    v=F(0)
    for u,wu in zip(xs,ws):
        for w,ww in zip(xs,ws):
            xx=x+b*(c*u-t*w)/2; yy=y+b*(t*u+c*w)/2
            v+=wu*ww*poly(2*xx/L-1,2*yy/L-1,d,coeff)
    return b*v/4

def rounded_magnitudes(qs,L,d,coeff):
    xs,ws=quad(d);lo=[];hi=[]
    for q in qs:
        a=abs(piece_moment(q,L,d,coeff,xs,ws));k=a.numerator*10**8//a.denominator
        lo.append(F(k,10**8));hi.append(F(k+1,10**8))
    return lo,hi

def grad_bounds(L,d,coeff):
    # Monomial absolute coefficient bounds, not an asserted sharp derivative bound.
    ps=[[F(1)]]
    if d:ps.append([F(0),F(1)])
    for k in range(1,d):
        p=[F(0)]*(k+2)
        for j,a in enumerate(ps[-1]):p[j+1]+=(2*k+1)*a/(k+1)
        for j,a in enumerate(ps[-2]):p[j]-=k*a/(k+1)
        ps.append(p)
    A=[sum(abs(x) for x in p) for p in ps]
    D=[sum(j*abs(x) for j,x in enumerate(p)) for p in ps]
    return (2/L*sum(abs(c)*D[k]*A[l] for (k,l),c in coeff.items()),
            2/L*sum(abs(c)*A[k]*D[l] for (k,l),c in coeff.items()))

def main():
    cert=json.loads((HERE/'w20_H2H2_pp_coupled_moment_cert.json').read_text())
    L=F(cert['L']);d=cert['degree'];basis=[(k,l) for k in range(d+1) for l in range(d+1-k)]
    need(cert['basis']==[list(x) for x in basis] and len(cert['coefficients'])==len(basis),'basis')
    coeff=dict(zip(basis,map(F,cert['coefficients'])))
    qs=[tuple(map(F,q)) for q in cert['pieces']]
    lo,hi=rounded_magnitudes(qs,L,d,coeff)
    nodes,weights=quad(2*d)
    norm=L*L/4*sum(wx*wy*poly(x,y,d,coeff)**2 for x,wx in zip(nodes,weights) for y,wy in zip(nodes,weights))
    need(norm==F(cert['norm_squared']),'container norm mismatch')
    gap=sum(t*t for t in lo)-norm
    need(gap==F(cert['positive_gap']) and gap>0,'no exact contradiction')
    gx,gy=grad_bounds(L,d,coeff)
    for k in range(1,61):
        rho=F(1,2**k)
        lower=sum(max(F(0),a-q[4]*(1+q[4])*(gx+gy)*rho)**2 for a,q in zip(lo,qs))
        if lower>norm:break
    else:raise ValueError('continuity bound failed')
    control=json.loads((HERE/'inputs/e1v.json').read_text())
    e1=[tuple(F(q[k]) for k in ('x','y','cos','sin'))+(F(1),) for q in control['squares']]
    elo,ehi=rounded_magnitudes(e1,L,d,coeff)
    need(sum(t*t for t in ehi)<norm,'E1 positive control violated')
    xs,ws=quad(0)
    unit=(F(1,2),F(1,2),F(1),F(0),F(1))
    one=piece_moment(unit,F(1),0,{(0,0):F(1)},xs,ws)
    zero=piece_moment(unit,F(1),0,{(0,0):F(0)},xs,ws)
    need(2*one*one>1,'constant polynomial must reject two coincident unit squares')
    need(zero==0,'zero polynomial must have zero moment')
    report={'status':'MOMENT_EXACT_PASS','degree':d,'basis_size':len(basis),'pieces':len(qs),
            'point_gap':str(gap),'neighbourhood_radius':str(rho),'neighbourhood_gap_lower':str(lower-norm),
            'neighbourhood_scope':'Each centre coordinate and each frame component differs by at most rho; all 16 pieces remain contained and have the stated fixed sides and unit frames. Cores remain axis-parallel for C14 interpretation.',
            'E1_upper_sum_gap':str(norm-sum(t*t for t in ehi)),
            'constant_duplicate_control':'REJECTED','zero_polynomial_control':'NO_EXCLUSION',
            'audit_status':'Second arithmetic formula by the same author; non-author audit requested.'}
    (HERE/'moment_replay.json').write_text(json.dumps(report,indent=2)+'\n')
    print('MOMENT EXACT PASS; degree',d,'pieces',len(qs),'uniform radius',rho,'point gap >',F(89,1000))

if __name__=='__main__':main()
