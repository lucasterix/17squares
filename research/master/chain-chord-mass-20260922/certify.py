"""Rational certificate for a uniform width exclusion; no optimization or sampling."""
from fractions import Fraction as F
from pathlib import Path
import json

HERE=Path(__file__).resolve().parent
V=F(11689,2500)

def certify(W,epsilon=F(1,10**6),container=V):
    W,epsilon,container=map(F,(W,epsilon,container))
    b=1/W;E=(W-1)**2/2;q=1-E-epsilon
    G=container-2-2*b
    if G<=0:return {'certified':False,'reason':'G is nonpositive'}
    w0=1/G
    D=max(container-1-F(5,2)*b-q,G/2)
    T=W*W-1
    mass=(6*W-2*container+4*q)/T
    margins={
        'width_above_one':W-1,'width_below_sqrt2_squared':2-W*W,
        'strict_wall_offset':epsilon,'probe_inside':q,'probe_order':1-q,
        'pin_width_above_one':1-G,'pin_width_interval':W-w0,
        'outer_probe_gap':2*q-(container-1-2*b),
        'middle_probe_gap':q-(container-2-b)/2,
        'positive_pin_chords':W-2*D,
        'width_comparison':w0*W+1-2*D*(w0+W),
        'mass_surplus':mass-(4*container-14),
    }
    return {'V':str(container),'W':str(W),'epsilon':str(epsilon),'b':str(b),
            'E':str(E),'q':str(q),'G':str(G),'w0':str(w0),'D':str(D),
            'T':str(T),'pinned_mass_lower':str(mass),
            'margins':{k:str(v) for k,v in margins.items()},
            'certified':all(v>0 for v in margins.values())}

if __name__=='__main__':
    main=certify(F(2289,2000))
    assert main['certified']
    assert F(main['margins']['mass_surplus'])>F(1,20)
    # Exact identity: (cos(9 degrees)+sin(9 degrees))^2=(3+sqrt(5))/4.
    # Its elementary trigonometric proof is included in the article.
    golden_comparator=4*F(main['W'])**2-3
    assert golden_comparator>0 and golden_comparator**2>5
    controls=[certify(F(229,200)),certify(F(23,20)),
              certify(F(2289,2000),container=F(5)),
              certify(F(2289,2000),epsilon=F(-1,100))]
    assert not any(row['certified'] for row in controls)
    out={'status':'EXACT_PASS','analytic_audit':'PENDING independent audit',
         'statement':'No packing of 17 unit squares in L<=11689/2500 can have all widths <=2289/2000.',
         'corollary':'Some unsigned tilt exceeds 9 degrees.',
         'certificate':main,'nine_degree_comparison':{'four_W_squared_minus_three':str(golden_comparator),'squared_margin_over_five':str(golden_comparator**2-5)},
         'negative_controls':controls,
         'scope':'Universal necessary tilt condition; unrestricted side-length lower bound is unchanged.'}
    (HERE/'certificate.json').write_text(json.dumps(out,indent=2)+'\n')
    print('PASS: W=',main['W'],'pin mass=',main['pinned_mass_lower'])
    for k in ['width_comparison','mass_surplus','outer_probe_gap','middle_probe_gap']:
        print(k,main['margins'][k])
    print('9-degree corollary PASS; four negative sufficient-criterion controls rejected.')
