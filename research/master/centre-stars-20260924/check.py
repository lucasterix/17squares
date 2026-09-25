"""Author exact certificates and controls. No optimizer, no network, no writes to inputs."""
from pathlib import Path
from fractions import Fraction as F
from itertools import combinations, product
import hashlib, importlib.util, json
from centre_stars import Quad, line_circle, allowed, packing_relaxation

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('old_geometry',HERE.parent/'coreline-ceiling-20260924/check.py')
geo=importlib.util.module_from_spec(spec);spec.loader.exec_module(geo)
dot,J,sub=geo.dot,geo.J,geo.sub

def load(path):
    D=json.loads(path.read_text())
    return D,F(D['L']),[(F(s['x']),F(s['y'])) for s in D['squares']],[(F(s['cos']),F(s['sin'])) for s in D['squares']]

def point_square_distance2(d,u):
    return sum(max(abs(dot(d,v))-F(1,2),0)**2 for v in (u,J(u)))

def verify_combined(D,L,P,U):
    A=set(D['near_indices']);T=set(range(17))-A;sig=F(D['sigma'])
    assert len(P)==17 and len(A)==10 and len(T)==7 and sig==F(3937,4000)
    assert all(dot(u,u)==1 for u in U) and all(U[i]==(1,0) for i in A)
    bodies=[geo.rectangle(p,u) for p,u in zip(P,U)]
    wm=min(min(x,y,L-x,L-y) for body in bodies for x,y in body);assert wm>=0
    bars=[];tt=[];s1=[];s2=[];orientation=[];circle=[]
    for i in A:
        for dims in [(sig,F(1)),(F(1),sig)]:
            body=geo.rectangle(P[i],U[i],*dims)
            for j in range(17):
                if i!=j:bars.append(geo.separated(body,bodies[j],[U[i],J(U[i]),U[j],J(U[j])]))
    for i,j in combinations(T,2):tt.append(geo.separated(bodies[i],bodies[j],[U[i],J(U[i]),U[j],J(U[j])]))
    eps=F(1,64);clow=F(8191,8192)
    for i,j in combinations(A,2):
        x,y=map(abs,sub(P[j],P[i]));s1.append(max(x+eps*y,y+eps*x)-1)
    for i in A:
        for j in T:
            x,y=sub(P[j],P[i]);c,s=U[j];w=abs(c)+abs(s)
            s2.append(max(abs(c*x+s*y),abs(-s*x+c*y),abs(x)+eps*abs(y),abs(y)+eps*abs(x))-(1+w*clow-abs(abs(c)-abs(s))*eps)/2)
    for i,j in combinations(range(17),2):
        v=sub(P[j],P[i]);w=abs(dot(U[i],U[j]))+abs(dot(J(U[i]),U[j]))
        orientation.append(dot(v,v)-((1+w)/2)**2)
        circle.extend([point_square_distance2(v,U[i])-F(1,4),point_square_distance2(v,U[j])-F(1,4)])
    widths=sorted([abs(c)+abs(s) for c,s in U],reverse=True)
    assert widths[0]>F(2289,2000) and widths[1]>F(5479,5000) and widths[2]>F(21,20)
    rank=2+sum(1/w for w in widths[:3]);assert L>=rank
    assert all(min(v)>=0 for v in [bars,tt,s1,s2,orientation,circle])
    overlaps=[]
    for i,j in combinations(range(17),2):
        g=geo.separated(bodies[i],bodies[j],[U[i],J(U[i]),U[j],J(U[j])])
        if g<0:overlaps.append({'pair':[i,j],'margin':str(g)})
    assert overlaps and L==F(46743,10000)<F(9351,2000)
    return {'L':str(L),'old_model_checks':{'bars':len(bars),'T_pairs':len(tt),'S1':len(s1),'S2':len(s2),'orientation_distance':len(orientation)},
            'square_disk_checks':len(circle),'minimum_square_disk_squared_margin':str(min(circle)),
            'minimum_wall_margin':str(wm),'rank_rhs':str(rank),'full_square_overlaps':overlaps,
            'scope':'Exact combined necessary-model witness, NOT an admissible square packing.'}

def segment_min(a,b,d):
    v,w=(a,d),(d,b);z=sub(v,w);den=dot(z,z)
    t=F(0) if not den else min(F(1),max(F(0),-dot(w,z)/den))
    p=tuple(w[i]+t*z[i] for i in (0,1))
    return t,dot(p,p)

out={'stage':'author proof and checks; non-author analytic/software audit pending','inputs':[]}
paths={'joint':HERE.parent/'joint-model-20260924/WITNESS_SIMPLE.json',
       'e1v':HERE.parent/'spatial-structure-20260924/inputs/e1v.json',
       'new':HERE/'RELAXATION_WITNESS_SIMPLE.json'}
data={}
for key,path in paths.items():
    data[key]=load(path)
    D,L,P,U=data[key]
    result=packing_relaxation(L,P)
    assert result['relaxation_feasible']==(key!='joint')
    if key=='joint':assert result['impossible_stars']==[9,10]
    out['inputs'].append({'name':key,'path':str(path.relative_to(HERE.parents[2])),
                          'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'star_result':result})

# The old joint witness is impossible even if every square can rotate freely.
# Only a bottom wall, centres 9 and 13, and the second square's incircle are used.
_,L,P,U=data['joint'];rho=F(1,10000);i,j=9,13
H=P[i][1]+rho;k=1/(4*H)
upper=sum(max(abs(P[i][v]-P[j][v])+2*rho-k,0)**2 for v in (0,1))
assert upper<F(1,4)
out['old_joint_all_angle_cylinder']={'centres':[i,j],'coordinate_radius':str(rho),'wall':'bottom only; no upper bound on L needed',
                                   'squared_margin':str(F(1,4)-upper),'other_centres_and_all_angles':'unrestricted'}

D,L,P,U=data['new'];out['combined_model']=verify_combined(D,L,P,U)

# A uniform three-square cylinder. The upper/lower squares need only be
# contained in x>=0. Their rotations are entirely unrestricted.
boxes={1:[['.5','.5001'],['4.1742','4.1744']],
       15:[['.5','.5001'],['2.6115','2.6118']],
       7:[['1.4280','1.4283'],['3.3715','3.3718']]}
boxes={i:[[F(a),F(b)] for a,b in box] for i,box in boxes.items()}
for i,box in boxes.items():assert all(box[k][0]<=P[i][k]<=box[k][1] for k in (0,1))
half=1/(4*F('.5001'))
X=F('.9998');left=F('.001');bottom=F('3.1113');top=F('3.6746')
rects={1:[(left,X),(top,F('4.674'))],15:[(left,X),(F('2.112'),bottom)]}
for i,rect in rects.items():
    # Every fixed rectangle lies in every forced axis core over its centre box.
    for k in (0,1):
        assert max(abs(t-centre) for t in rect[k] for centre in boxes[i][k])<=half
    assert all((hi-lo)>F(3,4) for lo,hi in rect)
assert F(3,4)**2>F(1,2)
dmax=boxes[7][0][1]-X;amax=top-boxes[7][1][0];bmax=boxes[7][1][1]-bottom
assert 0<boxes[7][0][0]-X<=dmax<F(1,2)
assert bottom<boxes[7][1][0]<=boxes[7][1][1]<top and top-bottom<1
Amax=(amax+3*dmax)/4;Bmax=(dmax+3*bmax)/4
assert Amax<=F(159,400) and Bmax<=F(121,400)
assert 159**2+121**2==39922<40000
out['notch_uniform_cylinder']={'boxes':{str(i):[[str(a),str(b)] for a,b in box] for i,box in boxes.items()},
    'rectangles':{str(i):[[str(a),str(b)] for a,b in rect] for i,rect in rects.items()},
    'dual_weight':'1/4','first_coefficient_upper':str(Amax),'second_coefficient_upper':str(Bmax),
    'simple_integer_contradiction':'159^2+121^2=39922<40000','angles':'all three unrestricted',
    'other_squares':'arbitrary; not used','wall':'only x>=0 for squares 1 and 15'}

# All three pairs at the new rational centres are individually packable at L,
# but the same three centres have no joint orientation assignment.
pair_controls=[]
for j,frame in [(1,(F(3,5),F(4,5))),(15,(F(15,17),F(8,17)))]:
    a=geo.rectangle(P[7],frame);b=geo.rectangle(P[j],(F(1),F(0)))
    assert all(0<=x<=L and 0<=y<=L for x,y in a+b)
    margin=geo.separated(a,b,[frame,J(frame),(F(1),F(0)),(F(0),F(1))]);assert margin>=0
    pair_controls.append({'pair':[7,j],'moving_frame':list(map(str,frame)),'other_frame':['1','0'],'margin':str(margin)})
assert P[1][1]-P[15][1]>1
pair_controls.append({'pair':[1,15],'both_frames':['1','0'],'vertical_margin':str(P[1][1]-P[15][1]-1)})
out['all_three_pairs_feasible_separately']=pair_controls

# Sharp legal boundary of the general notch theorem.
a,b,d=F(7,30),F(23,80),F(9,20);t,v=segment_min(a,b,d)
assert t==F(9,13) and v==F(1,4)
moving=geo.rectangle((d,0),(F(3,5),F(4,5)))
for centre in [(F(-1,2),a+F(1,2)),(F(-1,2),-b-F(1,2))]:
    fixed=geo.rectangle(centre,(F(1),F(0)))
    assert geo.separated(moving,fixed,[(F(1),F(0)),(F(0),F(1)),(F(3,5),F(4,5)),(F(-4,5),F(3,5))])==0
assert segment_min(a,b,d-F(1,1000))[1]<F(1,4)
assert segment_min(a,b,d+F(1,1000))[1]>F(1,4)
out['sharp_notch_control']={'a':str(a),'b':str(b),'d':str(d),'dual_weight':str(t),
                            'distance_squared':str(v),'legal_two_contacts':True,'d_plus_minus_1_1000_correctly_separated':True}

# Small arithmetic/boundary controls, not a substitute for an independent audit.
assert Quad(1,-1,1).sign()==0 and Quad(-1,1,1).sign()==0
assert Quad(1,-1,2).sign()<0 and Quad(-1,1,2).sign()>0
assert len(line_circle(1,0,1))==1 and not line_circle(1,0,2)
assert packing_relaxation(2,[(F(1,2),F(1,2)),(F(3,2),F(1,2))])['relaxation_feasible']
assert not packing_relaxation(2,[(F(1,2),F(1,2)),(F(7,5),F(1,2))])['relaxation_feasible']
(HERE/'CHECKS.json').write_text(json.dumps(out,indent=2)+'\n')
print('PASS: exact centre projection, old all-angle cylinder, stronger combined-model ceiling, uniform notch cylinder, separate-pair controls, and sharp legal boundary.')
