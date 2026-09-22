"""Exact certificates for adaptive midpoint probes; no floating proof decisions."""
from fractions import Fraction as F
from pathlib import Path
import importlib.util
import json

HERE = Path(__file__).resolve().parent
KPATH = HERE.parent/'reflected-probes-20260922/certify_chord_core.py'
spec = importlib.util.spec_from_file_location('master_machin_kernel', KPATH)
K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
V = F(11689, 2500)

def constants(name, delta, unit, beta, mode):
    H=F(1); R=V-4*H; J=(V-3*H)/2
    wa=K.width(delta,unit); wb=K.width(beta,'deg')
    assert wa[1]<wb[0]
    floor=lambda x: K.floor_to(x,10**9)
    ell=lambda h,w: w-h*(w*w-1)
    a=floor(1/wa[1]);b=floor(1/wb[1])
    S=floor(min(F(1),*(ell(H,w) for w in wa)))
    E=K.ceil_to(max(F(0),*(1-w+H*(w*w-1)/2 for w in wa)),10**9)
    LR=floor(min(F(1),*(ell(R,w) for w in wb)))
    LJ=floor(min(F(1),*(ell(J,w) for w in wb)))
    eps=F(1,1000000)
    G=V-2-2*b; M=(V-2-b)/2
    margins={
        'chain':2+a+2*b-V,
        'outer_probe_positive':1-E-eps,
        'outer_gap_coverage':S-G-E-eps,
        'middle_gap_coverage':S-M,
        'outer_T_chord':LR/2-(V-2-F(5,2)*b+E+eps),
        'weak_middle_T_chord':LR-G,
        'strong_middle_chords':LJ-(G if mode=='seven' else M),
    }
    checks={'ordered_reciprocals':a>=b>0,'five_A_chords_overflow':5*H>V,
            'threshold_order':F(1,2)<R<J<H<=1,
            'all_strict_margins_positive':all(v>0 for v in margins.values())}
    return dict(name=name,delta=str(delta),delta_unit=unit,beta_degrees=str(beta),
                conclusion_min_T=7 if mode=='seven' else 6,
                H=str(H),R=str(R),J=str(J),a=str(a),b=str(b),S=str(S),E=str(E),
                epsilon=str(eps),ell_R_lower=str(LR),ell_J_lower=str(LJ),
                gap_max=str(G),gap_average_max=str(M),
                margins={k:str(v) for k,v in margins.items()},checks=checks,
                certified=all(checks.values()))

PARAMETERS=[
 ('MP6a','1/64','rad','8.17','six'),
 ('MP6b','24/5','deg','8.17','six'),
 ('MP7a','1/64','rad','7.82','seven'),
 ('MP7b','21/4','deg','7.82','seven'),
]
if __name__=='__main__':
    rows=[constants(*p) for p in PARAMETERS]
    controls=[constants('N6','1/64','rad','8.18','six'),
              constants('N7','1/64','rad','7.83','seven'),
              constants('NA','49/10','deg','8.17','six')]
    assert all(r['certified'] for r in rows)
    assert not any(r['certified'] for r in controls)
    out={'status':'EXACT_PASS','proof_audit':'PENDING independent analytic audit',
         'scope':'At L<=11689/2500 and all unsigned tilts<=beta, at least conclusion_min_T tilts exceed delta.',
         'certificates':rows,'negative_controls':controls}
    (HERE/'certificate.json').write_text(json.dumps(out,indent=2)+'\n')
    for r in rows:
        print(r['name'], 'PASS', 'min_T',r['conclusion_min_T'],'delta',r['delta'],r['delta_unit'],
              'beta',r['beta_degrees'],'minimum margin',min(F(v) for v in r['margins'].values()))
    print('Negative sufficient-criterion controls rejected:',len(controls))
