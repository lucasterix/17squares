"""Independent exact replay of the new typed-cell certificates.

No imports from the certificate producer. No floating-point decisions.
The mixed-band minimum is bounded analytically at its right endpoint,
not by the producer's 64-subinterval procedure.
"""
from fractions import Fraction as F
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[2]
source=ROOT/'responses/master22-coupled-lp/certificate.json'
cert=json.loads(source.read_text())
DEN=10**36
def down(x): return F(x.numerator*DEN//x.denominator,DEN)
def up(x): return -down(-x)
def atan_bounds(n):
    z=F(1,n); value=F(0)
    for j in range(30):
        value+=(-1)**j*z**(2*j+1)/F(2*j+1)
    other=value+z**61/61
    return down(value),up(other)
a,b=atan_bounds(5),atan_bounds(239)
PI=(down(16*a[0]-4*b[1]),up(16*a[1]-4*b[0]))
assert F(3)<PI[0]<PI[1]<F(22,7)

def series_bounds(z,sine):
    assert 0<=z<=1
    term=z if sine else F(1)
    total=term
    for j in range(1,20):
        term*=-z*z/F((2*j)*(2*j+1) if sine else (2*j-1)*(2*j))
        total+=term
    j=20
    term*=-z*z/F((2*j)*(2*j+1) if sine else (2*j-1)*(2*j))
    return down(total),up(total+term)

cache={}
def trig(degrees):
    degrees=F(degrees)
    if degrees in cache: return cache[degrees]
    lo,hi=(degrees*x/180 for x in PI)
    sinlo=series_bounds(lo,True)[0]; sinhi=series_bounds(hi,True)[1]
    coslo=series_bounds(hi,False)[0]; coshi=series_bounds(lo,False)[1]
    cache[degrees]=dict(sin=(sinlo,sinhi),cos=(coslo,coshi),
                        w=(down(sinlo+coslo),up(sinhi+coshi)))
    return cache[degrees]

def floor6(x): return F(x.numerator*10**6//x.denominator,10**6)
rows=[]
for item in cert['certificates']:
    delta,a,b=map(F,(item['delta'],item['a'],item['b']))
    assert 0<=delta<a<=b and b+delta<=45 and 2*b<=45
    td,ta,tb=trig(delta),trig(a),trig(b)
    # f(t)=(1+w(t-delta))/(2w(t)) has derivative with the sign of
    # 2 sin(delta)-(cos(t)-sin(t)). This is strictly negative throughout
    # [a,b] if negative at b, since cos(t)-sin(t) decreases there.
    assert 2*td['sin'][1] < tb['cos'][0]-tb['sin'][1]
    alpha=1/td['w'][1]
    beta=(1+trig(b-delta)['w'][0])/(2*tb['w'][1])
    gamma=1/tb['w'][1]
    opposite=(1+trig(2*a)['w'][0])/(2*tb['w'][1])
    eps=(ta['w'][0]-1)/2
    outer=min(alpha,beta,gamma+eps,opposite+eps)
    inner=min(alpha,beta,gamma,opposite)
    C1,C2=F(item['C1']),F(item['C2'])
    assert C1<=outer and C2<=inner
    original=1+2*C1+2*C2
    assert original==F(item['proved_bound']) and original>F(cert['target_L'])
    sharpened_outer,sharpened_inner=floor6(outer),floor6(inner)
    improved=1+2*sharpened_outer+2*sharpened_inner
    assert improved>=original
    bounds9={name:F(x.numerator*10**9//x.denominator,10**9)
             for name,x in [('alpha',alpha),('beta',beta),('gamma',gamma),
                            ('opposite',opposite),('epsilon',eps)]}
    assert sharpened_outer<=min(bounds9['alpha'],bounds9['beta'],
                               bounds9['gamma']+bounds9['epsilon'],
                               bounds9['opposite']+bounds9['epsilon'])
    assert sharpened_inner<=min(bounds9['alpha'],bounds9['beta'],
                               bounds9['gamma'],bounds9['opposite'])
    rows.append(dict(name=item['name'],domain=item['domain'],
        original_bound=original,independent_replay='PASS',
        improved_C1=sharpened_outer,improved_C2=sharpened_inner,
        improved_bound=improved,
        rational_lower_bounds=bounds9,
        improved_decimal=str(improved.numerator/improved.denominator)))

# Negative control: the producer's overlarge interior width must be rejected.
assert F(9460,10000)>1/trig(F(7))['w'][1]
result=dict(status='EXACT_PASS',source=str(source),pi_interval=PI,
            mixed_band_proof='strictly decreasing; endpoint minimum',
            negative_control='overlarge interior width rejected',certificates=rows)
out=Path(__file__).with_name('typed_cell_replay.json')
out.write_text(json.dumps(result,indent=2,default=str)+'\n')
for row in rows:
    print(row['name'], 'PASS', 'old',row['original_bound'],
          'new',row['improved_bound'],row['improved_decimal'])
print('EXACT_PASS: four certificates independently replayed; negative control rejected.')
