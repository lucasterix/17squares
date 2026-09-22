"""Exact constants for the master's chord-core improvement of FF1.

Standard library only. Independent of the FF1 producer/auditor code.
All decisions are Fraction comparisons; displayed decimals are not inputs.
"""
from fractions import Fraction as F
from pathlib import Path
import json

V=F(11689,2500); DEN=10**40
def floor_to(x,n=DEN): return F(x.numerator*n//x.denominator,n)
def ceil_to(x,n=DEN): return -floor_to(-x,n)
def atan_inv(n):
    x=F(1,n); y=sum((-1)**k*x**(2*k+1)/F(2*k+1) for k in range(34))
    return floor_to(y),ceil_to(y+x**69/69)
a,b=atan_inv(5),atan_inv(239)
PI=(floor_to(16*a[0]-4*b[1]),ceil_to(16*a[1]-4*b[0]))
assert F('3.14159265358979323846')<PI[0]<PI[1]<F('3.14159265358979323847')
def series(x,sine):
    assert 0<=x<=1
    term=x if sine else F(1); total=term
    for j in range(1,24):
        term*=-x*x/F((2*j)*(2*j+1) if sine else (2*j-1)*(2*j))
        total+=term
    term*=-x*x/F(48*49 if sine else 47*48)
    return floor_to(total),ceil_to(total+term)
def width(value,unit):
    value=F(value)
    lo,hi=(value,value) if unit=='rad' else (value*PI[0]/180,value*PI[1]/180)
    sn=(series(lo,True)[0],series(hi,True)[1])
    cs=(series(hi,False)[0],series(lo,False)[1])
    return floor_to(sn[0]+cs[0]),ceil_to(sn[1]+cs[1])
def certify(name,delta,unit,beta,H):
    delta,beta,H=F(delta),F(beta),F(H)
    assert 0<H<=1
    wa=width(delta,unit);wb=width(beta,'deg')
    assert wa[1]<wb[0]
    A=floor_to(1/wa[1],10**9); B=floor_to(1/wb[1],10**9)
    S=floor_to(min(F(1),*(w-H*(w*w-1) for w in wa)),10**9)
    E=ceil_to(max(F(0),*(1-w+H*(w*w-1)/2 for w in wa)),10**9)
    R=V-4*H
    Z=floor_to(min(F(1),*(w-R*(w*w-1) for w in wb))/2,10**9)
    low=max([V-1+E-3*S]+[V-1-(7-2*k)*B/2-Z-k*S for k in (1,2,3)])
    high=min([S]+[1+(2*k-1)*B/2+Z-k*S for k in (1,2,3)])
    checks={'five_chain_types':2+A+2*B>V,'four_A_per_line':5*H>V,
            'room_lower':R>F(1,2),'room_upper':R<1,'probe_spacing':0<S<=1,
            'nonempty_phase_window':low<high,'ordered_box_bounds':A>=B}
    compact={'spacing_at_least_box':S>=B,'spacing_above_half':S>F(1,2),
             'cover_margin':4*S-(V-1+E),'zone_margin':2+5*B/2+Z-(V+E)}
    return {'name':name,'delta':str(delta),'delta_unit':unit,'beta_degrees':str(beta),
            'H':str(H),'A':str(A),'B':str(B),'S':str(S),'E':str(E),'R':str(R),'Z':str(Z),
            'window_lower':str(low),'window_upper':str(high),'window_width':str(high-low),
            'chain_margin':str(2+A+2*B-V),'checks':checks,
            'compact_checks':{k:str(v) if isinstance(v,F) else v for k,v in compact.items()},
            'certified':all(checks.values())}

PARAMETERS=[
 ('C1','1/64','rad','8.28','1'),
 ('C2','1/2','deg','8.28','1'),
 ('C3','2','deg','8.27','1'),
 ('C4','3','deg','8.24','1'),
 ('C5','4','deg','8.21','1'),
 ('C6','22/5','deg','8.20','1'),
 ('C7','9/2','deg','8.14','249/250'),
 ('C8','23/5','deg','7.99','9857/10000'),
 ('C9','47/10','deg','7.85','4879/5000'),
 ('C10','24/5','deg','7.73','9663/10000'),
 ('C11','49/10','deg','7.60','9567/10000'),
 ('C12','5','deg','7.46','947/1000'),
]
if __name__=='__main__':
    rows=[certify(*args) for args in PARAMETERS]
    for row in rows:
        print(row['name'],'PASS' if row['certified'] else 'FAIL',
              'delta',row['delta'],row['delta_unit'],'beta',row['beta_degrees'],
              'H',row['H'],'window',row['window_width'])
    assert all(row['certified'] for row in rows)
    for row in rows:
        c=row['compact_checks']
        assert c['spacing_at_least_box'] and c['spacing_above_half']
        assert F(c['cover_margin'])>0 and F(c['zone_margin'])>0
    # Negative controls reject this sufficient criterion; they do not prove feasibility.
    controls=[certify('N1','1/64','rad','8.29','1'),
              certify('N2','9/2','deg','8.14','1'),
              certify('N3','5','deg','7.46','473/500')]
    assert all(not r['certified'] for r in controls)
    result={'status':'EXACT_PASS','L0':str(V),'pi_interval':list(map(str,PI)),
            'scope':'Exclusion if at most three tilts exceed delta and all tilts are at most beta.',
            'certificates':rows,'negative_controls':controls,
            'note':'No unrestricted lower bound is changed.'}
    Path(__file__).with_name('chord_core_certificate.json').write_text(json.dumps(result,indent=2)+'\n')
    print('EXACT_PASS:',len(rows),'positive certificates and',len(controls),'rejected controls.')
