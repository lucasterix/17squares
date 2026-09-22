"""Exact constants for reflected probing: exclude at most FOUR large tilts.

Imports only the master's own rational trigonometric kernel. A rational
two-variable feasibility problem is eliminated exactly; no optimizer or
sampled-angle assertion enters the certificate.
"""
from fractions import Fraction as F
from pathlib import Path
import json
from certify_chord_core import V,width,floor_to,ceil_to

def certify(name,delta,unit,beta,H):
    delta,beta,H=F(delta),F(beta),F(H)
    assert 0<H<=1 and 5*H>V
    R=V-4*H; assert F(1,2)<R<H<=1
    wa=width(delta,unit);wb=width(beta,'deg');assert wa[1]<wb[0]
    a=floor_to(1/wa[1],10**9); b=floor_to(1/wb[1],10**9)
    FA=floor_to(min(F(1),*(w-H*(w*w-1) for w in wa)),10**9)
    ZH=floor_to(min(F(1),*(w-H*(w*w-1) for w in wb))/2,10**9)
    ZR=floor_to(min(F(1),*(w-R*(w*w-1) for w in wb))/2,10**9)
    E=ceil_to(max(F(0),*(1-w+H*(w*w-1)/2 for w in wa),
                         *(1-w+R*(w*w-1)/2 for w in wb)),10**9)
    lower=[(V-1+E,F(-3))];upper=[(F(0),F(1))]
    for k in (1,2,3):
        z=ZH if k<3 else ZR
        lower.append((V-1-(7-2*k)*b/2-z,F(-k)))
        upper.append((1+(2*k-1)*b/2+z,F(-k)))
    slo=F(0);shi=min(F(1),FA,2*ZR);zero_slacks=[]
    for l0,l1 in lower:
        for u0,u1 in upper:
            coefficient=l1-u1;rhs=u0-l0
            if coefficient>0:shi=min(shi,rhs/coefficient)
            elif coefficient<0:slo=max(slo,rhs/coefficient)
            else:zero_slacks.append(rhs)
    prelim=(a>=b and 2+a+2*b>V and slo<shi and all(v>0 for v in zero_slacks))
    out={'name':name,'delta':str(delta),'delta_unit':unit,'beta_degrees':str(beta),'H':str(H),
         'R':str(R),'a':str(a),'b':str(b),'A_core_lower':str(FA),'E':str(E),
         'ZH':str(ZH),'ZR':str(ZR),'spacing_lower':str(slo),'spacing_upper':str(shi),
         'chain_margin':str(2+a+2*b-V),'certified':False}
    if not prelim:return out
    S=floor_to((slo+shi)/2,10**9)
    assert slo<S<shi and S<=FA and S<=2*ZR
    cmin=max(l0+l1*S for l0,l1 in lower)
    cmax=min(u0+u1*S for u0,u1 in upper)
    assert cmin<cmax
    assert cmin+3*S>V/2
    # Both exceptional tail lines are farther apart than a square's width.
    assert (V-2)**2>2
    out.update(S=str(S),cmin=str(cmin),cmax=str(cmax),
               phase_window_width=str(cmax-cmin),
               visibility_margin=str(2*ZR-S),certified=True)
    return out

PARAMETERS=[
 ('F1','1/64','rad','8.28','1'),
 ('F2','1/2','deg','8.28','1'),
 ('F3','2','deg','8.27','1'),
 ('F4','3','deg','8.24','1'),
 ('F5','7/2','deg','8.23','1'),
 ('F6','4','deg','8.20','1249/1250'),
 ('F7','41/10','deg','8.16','9967/10000'),
 ('F8','21/5','deg','8.12','9943/10000'),
 ('F9','43/10','deg','8.08','4959/5000'),
 ('F10','22/5','deg','8.04','4947/5000'),
 ('F11','9/2','deg','8.01','9869/10000'),
 ('F12','23/5','deg','7.97','1969/2000'),
 ('F13','47/10','deg','7.76','9759/10000'),
]

if __name__=='__main__':
    rows=[certify(*x) for x in PARAMETERS]
    for row in rows:
        print(row['name'],'PASS' if row['certified'] else 'FAIL',
              'delta',row['delta'],row['delta_unit'],'beta',row['beta_degrees'],
              'H',row['H'],'S',row.get('S'),'window',row.get('phase_window_width'))
    assert all(row['certified'] for row in rows)
    controls=[certify('N1','1/64','rad','8.29','1'),
              certify('N2','22/5','deg','8.20','1')]
    assert all(not row['certified'] for row in controls)
    first=rows[0]
    assert F(first['A_core_lower'])>2*F(first['ZR'])
    # Taking the full A-core length as probe spacing misses the extra-T visibility condition.
    result={'status':'EXACT_PASS','scope':'At most FOUR tilts above delta, all tilts at most beta, L<=11689/2500.',
            'certificates':rows,'negative_controls':controls,
            'oversized_spacing_control':'Using the full A-core length violates S<=2ZR in F1.',
            'proof_audit':'PENDING independent adversarial audit'}
    Path(__file__).with_name('four_tilted_certificate.json').write_text(json.dumps(result,indent=2)+'\n')
    print('EXACT_PASS:',len(rows),'positive certificates; 2 parameter controls and 1 spacing control.')
