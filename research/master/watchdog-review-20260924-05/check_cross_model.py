"""Exact full-bar verification of SAC17's core-line relaxation.

This is new master arithmetic, not a non-author audit. No sampled lines:
rectangle containment/separation covers every line through every open core.
All imports are standard library; no author or team geometric kernel is used.
"""
from fractions import Fraction as F
from pathlib import Path
from itertools import combinations
import hashlib,json

HERE=Path(__file__).resolve().parent
SOURCE='inputs/research/master/shared-angle-20260924/SAC17_POSES.json'


def dot(v,w):
    return sum(x*y for x,y in zip(v,w))


def support(rect,n):
    p,u,v,wx,wy=rect
    return (wx*abs(dot(n,u))+wy*abs(dot(n,v)))/2


def separation(a,b):
    options=[]
    for owner,q in [('bar',a),('other',b)]:
        for k,n in enumerate(q[1:3]):
            delta=tuple(y-x for x,y in zip(a[0],b[0]))
            sign=1 if dot(n,delta)>=0 else -1
            nn=tuple(sign*x for x in n)
            gap=dot(nn,delta)-support(a,nn)-support(b,nn)
            options.append((gap,owner,k,sign,nn))
    return max(options)


def main():
    entry=next(q for q in json.loads((HERE/'INPUTS.json').read_text()) if q['local_path']==SOURCE)
    raw=(HERE/SOURCE).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==entry['sha256']
    data=json.loads(raw);L=F(data['L']);rho=F(data['uniform_coordinate_and_frame_radius'])
    assert data['kind']=='FACTORIZED_ORIENTATION_RELAXATION_ONLY_NOT_A_PACKING'
    squares=[]
    for q in data['squares']:
        c,s=F(q['cos']),F(q['sin'])
        assert c*c+s*s==1
        squares.append(((F(q['x']),F(q['y'])),(c,s),(-s,c),F(1),F(1)))
    assert len(squares)==17
    near=[i for i,q in enumerate(squares) if q[1]==(1,0)]
    assert near==data['near_indices'] and len(near)==10
    core=F(3937,4000)
    rows=[]
    for i in near:
        q=squares[i]
        for label,wx,wy in [('vertical',core,F(1)),('horizontal',F(1),core)]:
            rect=(*q[:3],wx,wy)
            for j,other in enumerate(squares):
                if i==j:continue
                gap,owner,axis,sign,n=separation(rect,other)
                assert gap>6*rho
                rows.append({'near_square':i,'bar':label,'other_square':j,
                             'owner':owner,'axis':axis,'sign':sign,
                             'normal':n,'gap':gap,'uniform_gap_lower':gap-6*rho})
    assert len(rows)==320
    minimum=min(q['gap'] for q in rows)
    assert minimum==F(299,20000000)
    # With all ten near angles set to zero, only two FULL square pairs overlap.
    conflicts=[]
    for i,j in combinations(range(17),2):
        if separation(squares[i],squares[j])[0]<0:conflicts.append([i,j])
    assert conflicts==[[3,15],[7,15]]
    wall_margin=min(min(q[0][k]-support(q,n),L-q[0][k]-support(q,n))
                    for q in squares for k,n in enumerate([(F(1),F(0)),(F(0),F(1))]))
    assert wall_margin==F(187,25000000) and wall_margin>2*rho
    tilted=[i for i in range(17) if i not in near]
    assert all(separation(squares[i],squares[j])[0]>6*rho for i,j in combinations(tilted,2))
    # Numeric facts in the independently audited ATC proof.
    eps=F(1,64)
    facts={'flat_zone':1-eps-eps*eps/2-core,
           'core_inside':1-core*(1+eps),
           'slope':F(1,63)-eps/(1-eps*eps/2)}
    assert all(x>0 for x in facts.values())
    result={'status':'EXACT_AUTHOR_CHECK_PASS_NONAUTHOR_COMPARISON_AUDIT_PENDING',
            'scope':'All core-intersecting vertical and horizontal line constraints of ATC, including exact chord length and shared zero slope, are simultaneously satisfied throughout this SAC17 pose neighbourhood. This does not assert global unit-square packability.',
            'rho':rho,'bar_pair_count':len(rows),'minimum_bar_gap':minimum,
            'minimum_uniform_bar_gap':minimum-6*rho,
            'wall_margin':wall_margin,'full_square_conflicts':conflicts,
            'ATC_numeric_facts':facts,'separations':rows}
    (HERE/'CROSS_MODEL_CHECKS.json').write_text(json.dumps(result,default=str,indent=2)+'\n')
    print('CROSS MODEL PASS: 320 full-bar certificates, all core lines covered, strict uniform margin',minimum-6*rho)


if __name__=='__main__':
    main()
