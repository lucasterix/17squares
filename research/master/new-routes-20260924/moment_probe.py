"""Discovery and exact replay for Bessel moment obstructions; standard library only."""
from fractions import Fraction as F
from pathlib import Path
import json, math, sys

HERE=Path(__file__).resolve().parent
WIT=HERE/'inputs'
V=F(11689,2500)

def mul_affine(p,a,b,c):
    out={}
    for (i,j),q in p.items():
        for k,l,r in ((i,j,a),(i+1,j,b),(i,j+1,c)):
            out[k,l]=out.get((k,l),0)+q*r
    return {ij:q for ij,q in out.items() if q}

def polys(a,b,c,d):
    ps=[{(0,0):a*0+1}]
    if not d:return ps
    ps.append({ij:q for ij,q in [((0,0),a),((1,0),b),((0,1),c)] if q})
    for k in range(1,d):
        nxt={ij:q*(2*k+1) for ij,q in mul_affine(ps[-1],a,b,c).items()}
        for ij,q in ps[-2].items():nxt[ij]=nxt.get(ij,0)-k*q
        ps.append({ij:q/(k+1) for ij,q in nxt.items() if q})
    return ps

def moments(sq,L,d,exact=False):
    T=F if exact else float
    x,y,c,t,b=map(T,sq); L=T(L)
    xp=polys(2*x/L-1,b*c/L,-b*t/L,d)
    yp=polys(2*y/L-1,b*t/L,b*c/L,d)
    out=[]
    for k in range(d+1):
        for l in range(d+1-k):
            v=T(0)
            for (i,j),r in xp[k].items():
                for (ii,jj),rr in yp[l].items():
                    if (i+ii)%2==0 and (j+jj)%2==0:
                        v+=r*rr/((i+ii+1)*(j+jj+1))
            out.append(b*v) # integral / sqrt(area)=side*uniform mean
    return out

def basis(d):return [(k,l) for k in range(d+1) for l in range(d+1-k)]

def witness(path):
    w=json.loads(path.read_text()); cs=list(map(F,w['centres_abs'])); sq=[]
    for i,(m,sg) in enumerate(zip(w['m'],w['signs'])):
        m=F(m);sq.append((cs[2*i],cs[2*i+1],(1-m*m)/(1+m*m),sg*2*m/(1+m*m),F(1)))
    for j in range(14):sq.append((cs[4+2*j],cs[5+2*j],F(1),F(0),F(3937,4000)))
    return sq

def discover(sq,d):
    rows=[moments(q,V,d) for q in sq]
    H=[float(V)**2/((2*k+1)*(2*l+1)) for k,l in basis(d)]
    n=len(rows)
    G=[[sum(a*b/h for a,b,h in zip(rows[i],rows[j],H)) for j in range(n)] for i in range(n)]
    best=(-1,None)
    for init in range(n+1):
        v=[float(init==n or i==init) for i in range(n)]
        for _ in range(300):
            w=[sum(a*b for a,b in zip(row,v)) for row in G]
            norm=math.sqrt(sum(x*x for x in w))
            v=[x/norm for x in w]
        ev=sum(v[i]*sum(G[i][j]*v[j] for j in range(n)) for i in range(n))
        if ev>best[0]:best=(ev,v)
    ev,v=best
    coeff=[F(round(sum(v[i]*rows[i][j] for i in range(n))/H[j]*10**6),10**6) for j in range(len(H))]
    return ev,coeff

def evaluate(sq,L,d,coeff):
    grid=10**8; lows=[]; highs=[]
    for q in sq:
        m=moments(q,L,d,exact=True)
        a=abs(sum(x*y for x,y in zip(m,coeff)))
        n=a.numerator*grid//a.denominator
        lows.append(F(n,grid));highs.append(F(n+1,grid))
    hnorm=sum(L*L*c*c/F((2*k+1)*(2*l+1)) for (k,l),c in zip(basis(d),coeff))
    low=sum(t*t for t in lows);high=sum(t*t for t in highs)
    return hnorm,low,high

def main():
    for name in ['w20_H2H2_pp_coupled.json','w20_H1H1_pp_coupled.json']:
        sq=witness(WIT/name)
        for d in (2,3,4,5,6,8,10):
            ev,coeff=discover(sq,d)
            print(name,'degree',d,'lambda_float',ev,flush=True)
            if ev>1.0001:
                h,lo,hi=evaluate(sq,V,d,coeff)
                print('EXACT', 'EXCLUDED' if lo>h else 'NOT CERTIFIED','lower gap',float(lo-h),flush=True)
                if lo>h:
                    cert={'source':name,'L':str(V),'degree':d,'basis':basis(d),'coefficients':list(map(str,coeff)),
                          'pieces':[[str(x) for x in q] for q in sq],
                          'norm_squared':str(h),'sum_squared_integrals_lower':str(lo),'positive_gap':str(lo-h),
                          'scope':'Sixteen mandatory pieces: fourteen centred cores and two actual T squares; point positions/tilts only.'}
                    (HERE/(name.replace('.json','')+'_moment_cert.json')).write_text(json.dumps(cert,indent=2)+'\n')
                break

if __name__=='__main__':main()
