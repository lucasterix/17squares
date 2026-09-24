"""Offline exact checks of the new shared-angle statements and controls.

This is author verification, not an independent analytic audit. The continuum
proof is SHARED_ANGLE.tex. No finite sample is used to infer a uniform claim.
"""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import hashlib,json
from shared_sine import (EPS,CLOW,dot,perp,sub,axes,vertices,disjoint,
                         pair_intervals,common_intervals,contract_common,
                         rational_frame,s2_passes)

HERE=Path(__file__).resolve().parent
checks=[]


def require(condition,name):
    if not condition:
        raise ValueError(name)
    checks.append(name)


def load_control():
    manifest=json.loads((HERE/'INPUTS.json').read_text())
    entry=next(q for q in manifest if q['local_path']=='inputs/e1v.json')
    raw=(HERE/entry['local_path']).read_bytes()
    require(hashlib.sha256(raw).hexdigest()==entry['sha256'],'E1V input hash')
    data=json.loads(raw)
    return F(data['L']), [((F(q['x']),F(q['y'])),F(q['cos']),F(q['sin']),F(1))
                         for q in data['squares']]


def inside(q,L):
    return all(0<=x<=L and 0<=y<=L for x,y in vertices(q))


def support(q,n):
    u,v=axes(q)
    return q[3]*(abs(dot(n,u))+abs(dot(n,v)))/2


def separation_certificate(q,r):
    options=[]
    for owner,sq in [('r',q),('c',r)]:
        for axis,n0 in zip(('u','v'),axes(sq)):
            for sign in (1,-1):
                n=tuple(sign*x for x in n0)
                gap=dot(n,sub(r[0],q[0]))-support(q,n)-support(r,n)
                options.append((gap,owner+axis+('+' if sign==1 else '-')))
    gap,token=max(options)
    require(gap>F(1,1000000),'pair SAT margin > 1e-6')
    return {'axis':token,'gap':gap}


def new_centre(qs,eta):
    u=(qs[3][2],-qs[3][1]);v=(qs[7][1],qs[7][2])
    h=[dot(n,qs[i][0])-(1+sum(map(abs,n)))/2+eta
       for n,i in [(u,3),(v,7)]]
    det=u[0]*v[1]-u[1]*v[0]
    require(det>0,'defining centre system nonsingular')
    return ((h[0]*v[1]-u[1]*h[1])/det,
            (u[0]*h[1]-h[0]*v[0])/det)


def robust_sign_margins(a,q,n,eta,rho):
    ell=1-6*rho
    w=abs(n[0])+abs(n[1])
    sign=lambda x: 1 if x>=0 else -1
    b=n[1]*sign(n[0])-n[0]*sign(n[1])
    d=sub(q[0],a)
    low=(1+ell*(w*CLOW-abs(b)*EPS))/2
    margins={
      'unit_frame':dot(n,n)-1,
      'normal_projection_identity':dot(n,d)-(1+w)/2+eta,
      'inner_side':ell,
      'monotonicity':abs(b)*CLOW-w*EPS,
      'moving_horizontal_axis':low-abs(d[0])-EPS*abs(d[1])-(1+EPS)*rho,
      'moving_vertical_axis':low-abs(d[1])-EPS*abs(d[0])-(1+EPS)*rho,
      'fixed_tangent_axis':(1+ell)/2-abs(dot(perp(n),d))-w*rho,
      'wrong_normal_sign':dot(n,d)-w*rho,
      'strict_support_deficit':eta-(3+w)*rho,
    }
    require(margins.pop('unit_frame')==0,'directed normal unit')
    require(margins.pop('normal_projection_identity')==0,'prescribed support deficit identity')
    for k,value in margins.items():
        require(value>0,'robust branch/sign margin: '+k)
    return {'w':w,'b':b,'margins':margins}


def fixture_three():
    c,s,D=F(4,5),F(3,5),F(1199,1000)
    w,b=c+s,c-s
    rho=F(1,8192);ell=1-6*rho
    a=(F(0),F(0))
    tp=((D*c,D*s),c,s,F(1))
    tm=((-D*c,D*s),c,-s,F(1))
    cp,sp=rational_frame(F(1,128))
    ap=(a,cp,sp,F(1));am=(a,cp,-sp,F(1))
    require(disjoint(tp,tm),'three-body obstacles disjoint')
    require(disjoint(ap,tp) and disjoint(am,tm),'three-body exact pair realizations')
    require(s2_passes(a,tp) and s2_passes(a,tm),'three-body S2 passes')
    require(all(pair_intervals(a,q) for q in [tp,tm]),'three-body individual sine sets nonempty')
    require(not common_intervals(a,[tp,tm]),'three-body common sine sets empty')
    core=(a,F(1),F(0),F(3937,4000))
    require(disjoint(core,tp) and disjoint(core,tm),'three-body common cores disjoint')
    margins={
      'weighted_support':w*CLOW-(2*D-ell+2*s*rho),
      'horizontal_owner_exclusion':(1+ell)/2-D*(c+EPS*s)-(1+EPS)*rho,
      'vertical_owner_exclusion':(1+ell)/2-D*(s+EPS*c)-(1+EPS)*rho,
      'tangent_exclusion':(1+ell)/2-w*rho,
      'wrong_normal_sign':D-w*rho,
      'pair_realization':D-(1+w*cp-b*sp)/2,
      'S2':D-(1+w*CLOW-b*EPS)/2,
    }
    for k,v in margins.items():require(v>0,'three-body '+k)
    require(margins['weighted_support']==F(973,1024000),'three-body stated margin identity')
    return margins


def main():
    L,original=load_control()
    require(len(original)==17,'seventeen input squares')
    require(all(inside(q,L) for q in original),'E1V containment')
    require(all(disjoint(original[i],original[j]) for i,j in combinations(range(17),2)),
            'E1V all 136 pairs')
    for i,q in enumerate(original):
        if q[1:3]==(1,0):
            history=contract_common(q[0],[r for j,r in enumerate(original) if j!=i])
            require(all(any(lo<=0<=hi for lo,hi in h['sine_intervals']) for h in history),
                    'legal E1V common angle preserved')
    eta=F(1,1000000);rho=F(1,100000000)
    a=new_centre(original,eta)
    qs=original.copy();qs[15]=(a,F(1),F(0),F(1))
    c,s=rational_frame(F(1,50000))
    minus=(a,c,-s,F(1));plus=(a,c,s,F(1))
    require(2*F(1,50000)<EPS,'both rational control angles within epsilon')
    require(all(inside(q,L) for q in qs+[minus,plus]),'all pair choices fully contained')
    wall_margin=min(min(x,y,L-x,L-y) for q in qs+[minus,plus] for x,y in vertices(q))
    require(wall_margin==F(187,25000000),'published containment margin identity')
    require(6*rho<F(1,1000000) and 2*rho<wall_margin,
            'uniform pair and containment Lipschitz margins')
    certificate=[]
    for i,j in combinations(range(17),2):
        q,r=qs[i],qs[j]
        if (i,j)==(3,15):r=minus
        if (i,j)==(7,15):r=plus
        require(disjoint(q,r),'pair-specific angle realization')
        certificate.append({'i':i,'j':j,**separation_certificate(q,r)})
    for special,excluded in [(minus,7),(plus,3)]:
        require([i for i,q in enumerate(qs) if i!=15 and not disjoint(special,q)]==[excluded],
                'each special placement has exactly the claimed conflicting neighbor')
    near=[i for i,q in enumerate(qs) if q[1:3]==(1,0)]
    tilted=[i for i in range(17) if i not in near]
    require(len(near)==10 and len(tilted)==7,'ten near-axis and seven tilted poses')
    for i,j in combinations(near,2):
        dx,dy=sub(qs[i][0],qs[j][0])
        require(max(abs(dx)+EPS*abs(dy),abs(dy)+EPS*abs(dx))>=1,'S1 all near pairs')
    for i in near:
        for j in tilted:
            require(s2_passes(qs[i][0],qs[j]),'S2 all near/tilted pairs')
    core_side=F(3937,4000)
    require(core_side*(1+EPS)<1,'fixed axis cores contained at every allowed near tilt')
    pieces=[(q[0],F(1),F(0),core_side) if i in near else q for i,q in enumerate(qs)]
    require(all(inside(q,L) for q in pieces),'mandatory pieces contained')
    require(all(disjoint(pieces[i],pieces[j]) for i,j in combinations(range(17),2)),
            'all mandatory pieces mutually disjoint')
    n3=(qs[3][2],-qs[3][1]);n7=(qs[7][1],qs[7][2])
    robust={str(i):robust_sign_margins(a,qs[i],n,eta,rho) for i,n in [(3,n3),(7,n7)]}
    require(robust['3']['b']>0 and robust['7']['b']<0,'opposite strict angle demands')
    # Simple published lower bounds, all established by rational comparisons.
    bounds={
      '3':{'monotonicity':F(1,10),'moving_horizontal_axis':F(1,25),
           'moving_vertical_axis':F(2,3),'fixed_tangent_axis':F(13,20),
           'wrong_normal_sign':F(6,5),'strict_support_deficit':F(9,10000000)},
      '7':{'monotonicity':F(9,50),'moving_horizontal_axis':F(1,4),
           'moving_vertical_axis':F(2,5),'fixed_tangent_axis':F(9,10),
           'wrong_normal_sign':F(119,100),'strict_support_deficit':F(9,10000000)}}
    for i,data in bounds.items():
        for k,bound in data.items():
            require(robust[i]['margins'][k]>bound,'published rational margin lower bound')
    history=contract_common(a,[qs[3],qs[7]])
    require(len(history)==2 and not history[-1]['sine_intervals'],
            'general all-branch contraction excludes in two passes')
    require(all(pair_intervals(a,q) for q in qs[:15]+qs[16:]),
            'individual all-branch sine tests pass at new centre')
    # Bind the human-readable triangular certificate to the computed one.
    tex=(HERE/'SHARED_ANGLE.tex').read_text()
    token_lines=[line for line in tex.splitlines() if ' & cu-' in line or ' & ru' in line or ' & rv' in line or ' & cv' in line or ' & cu+' in line]
    require(len(token_lines)==16,'manuscript has all sixteen certificate rows')
    for i,line in enumerate(token_lines):
        left,right=line.split('&',1)
        actual=right.replace('\\','').strip().split(', ')
        expected=[x['axis'] for x in certificate if x['i']==i]
        require(int(left.strip())==i and actual==expected,'manuscript axis table bound to replay')
    # Check deliberate invalid uses: these must fail the corresponding gate.
    require(not disjoint(plus,qs[3]) and not disjoint(minus,qs[7]),
            'reversing pair-specific angles is rejected')
    require(any(eta-(3+data['w'])*F(1,1000000)<=0 for data in robust.values()),
            'unjustified larger pose radius is rejected')
    require(all(-eta-(3+data['w'])*rho<0 for data in robust.values()),
            'wrong deficit sign cannot pass robust strictness')
    poses={
      'kind':'FACTORIZED_ORIENTATION_RELAXATION_ONLY_NOT_A_PACKING',
      'L':L,'epsilon':EPS,'uniform_coordinate_and_frame_radius':rho,
      'near_indices':near,'tilted_indices':tilted,
      'squares':[{'x':q[0][0],'y':q[0][1],'cos':q[1],'sin':q[2]} for q in qs],
      'pair_specific_half_angle_tangent':{'3,15':'-1/50000','7,15':'1/50000'},
      'all_other_near_pair_angles':'0',
      'actual_reference_conflicts':[[3,15],[7,15]],
      'global_scalar_bound_gain':False,
    }
    (HERE/'SAC17_POSES.json').write_text(json.dumps(poses,default=str,indent=2)+'\n')
    result={
      'status':'AUTHOR_EXACT_REPLAY_PASS_NONAUTHOR_AUDIT_PENDING',
      'scope':'A necessary shared-angle condition and explicit uniformly excluded pose domains; no new scalar bound or full angle-profile closure.',
      'epsilon':EPS,'L':L,'centre':a,'eta':eta,'rho':rho,
      'minimum_containment_margin':wall_margin,
      'checks_completed':len(checks),'seventeen_pair_certificates':certificate,
      'robust_sign_data':robust,'published_margin_bounds':bounds,
      'common_sine_contraction':history,'three_body_fixture_margins':fixture_three(),
    }
    result['checks_completed']=len(checks)
    (HERE/'EXACT_REPLAY.json').write_text(json.dumps(result,default=str,indent=2)+'\n')
    print(result['status'],'checks',len(checks),'all 136 pair witnesses legal; common pose box excluded')


if __name__=='__main__':
    main()
