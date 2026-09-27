"""Exact closed-master-box inclusion into imported SEMI-E1 radius 3/100.
No feasibility assertion and no global covering claim. Standard library only.
Angles are half-angle parameters t in [0,1]; the only wrap is +/- pi/2,
which preserves the square itself, never an individual reflection.
"""
from fractions import Fraction as F
from pathlib import Path
import json, hashlib, sys
ROOT=Path(__file__).resolve().parent
CORE=(0,1,3,5,6,7,8,10,11,12,14,15,16)
BLOCK={0,3,5,8};RHO=F(3,100);B=F(466001,100000)
PINS={'e1_exact.json':'c83fd451bd23447f7990a1cb3b46c9cd14bf6b2d12665e214d81aed84c773f7b','semi_e1.tex':'31bbdb7a50e7d68d78be479c3619dc5d25e5301ed1eb607060c43b6758075e62','slide4status.tex':'df303785e2109d7fe70217e6c238d1faf33393b9b2783fc8fe79d77bc57f2c26','rv-semi-e1.md':'068c34cd8d07e679cf4b35b270a53110e18f8dfded6f6ac52982535733dffc9b'}
def need(ok,msg):
    if not ok:raise ValueError(msg)
class I:
    def __init__(self,a,b=None):
        self.a=F(a);self.b=self.a if b is None else F(b);need(self.a<=self.b,'inverted interval')
    def __add__(self,o):
        o=asI(o);return I(self.a+o.a,self.b+o.b)
    __radd__=__add__
    def __neg__(self):return I(-self.b,-self.a)
    def __sub__(self,o):return self+-asI(o)
    def __rsub__(self,o):return asI(o)+-self
    def __mul__(self,o):
        o=asI(o);v=[x*y for x in (self.a,self.b) for y in (o.a,o.b)];return I(min(v),max(v))
    __rmul__=__mul__
    def __truediv__(self,o):
        o=asI(o);need(not o.a<=0<=o.b,'division crosses zero');return self*I(1/o.b,1/o.a)
    def abs(self):return I(0 if self.a<=0<=self.b else min(abs(self.a),abs(self.b)),max(abs(self.a),abs(self.b)))
    def list(self):return [str(self.a),str(self.b)]
    def rounded(self,bits=160):
        d=1<<bits;return I(F((self.a*d).__floor__(),d),F((self.b*d).__ceil__(),d))
def asI(v):return v if isinstance(v,I) else I(v)
def load_reference():
    for name,sha in PINS.items():need(hashlib.sha256((ROOT/'inputs'/name).read_bytes()).hexdigest()==sha,'source hash '+name)
    j=json.loads((ROOT/'inputs/e1_exact.json').read_text());T=I(*j['t0_isolating_interval'])
    def ev(co):
        v=I(0)
        for c in reversed(co):v=(v*T+F(c)).rounded()
        return v
    ref={s['i']:{'x':ev(s['x']),'y':ev(s['y'])} for s in j['squares']};W=ev(j['K']['w'])
    for i in ref:ref[i]['t']=T if i in {0,3,4,5,8,13} else W if i==7 else I(0)
    return ref,ev(j['K']['L'])
def angle_distance(t,r):
    """Rational enclosure of circular square-angle distance in radians.
    d=tan(|theta-phi|/2); quarter-turn alternative has q=(1-d)/(1+d).
    For z in [0,1], z-z^3/3 <= atan z <= z. No floating point.
    """
    d=((t-r)/(1+t*r)).abs();lo=max(F(0),d.a);hi=min(F(1),d.b)
    need(lo<=hi,'invalid angular distance')
    qlo=(1-hi)/(1+hi);qhi=(1-lo)/(1+lo)
    lower=2*min(lo-lo**3/3,qlo-qlo**3/3)
    upper=2*min(hi,qhi)
    return I(max(0,lower),upper)
def validate_box(box,U):
    need(box.get('schema')=='master-square17-halfangle-v1','schema')
    need(box.get('frame')=='identity-anchored-no-rescale','frame/gauge')
    need(box.get('origin') in ('synthetic-control','master-leaf'),'origin')
    need(box.get('reference_sha256')==PINS['e1_exact.json'],'reference hash')
    need(F(box.get('radius','0'))==RHO,'unregistered endgame radius')
    need(box.get('endgame')=='SEMI-E1-C-3/100','endgame')
    ll,lh=box['L'];ll=F(ll);need(ll>=B,'below admitted root domain')
    if lh=='U':need(ll<=U.a,'L lower not established <=U')
    else:need(ll<=F(lh)<=U.a,'L upper not established <=U')
    need(len(box['squares'])==17,'must retain 17 full parent labels')
    ids=[s['id'] for s in box['squares']];need(all(type(q)is int for q in ids) and sorted(ids)==list(range(17)),'labels not bijective')
    out={}
    for s in box['squares']:
        q=s['id'];out[q]={k:I(*s[k]) for k in ('x','y','t')}
        need(0<=out[q]['t'].a<=out[q]['t'].b<=1,'half-angle domain')
    return out

def check_box(box,ref=None,U=None):
    if ref is None:ref,U=load_reference()
    sq=validate_box(box,U);metrics=[];outside=[];uncertain=[]
    for q in CORE:
        for k in ('x','y'):
            z=(sq[q][k]-ref[q][k]).abs()
            metrics.append((q,k,z))
        metrics.append((q,'angle_rad',angle_distance(sq[q]['t'],ref[q]['t'])))
    for q,k,z in metrics:
        if z.a>RHO:outside.append({'square':q,'coordinate':k,'distance':z.list()})
        elif z.b>RHO:uncertain.append({'square':q,'coordinate':k,'distance':z.list()})
    status='REJECTED' if outside else 'UNRESOLVED' if uncertain else 'ACCEPTED'
    return {'id':box['id'],'origin':box['origin'],'status':status,'meaning':'scope inclusion only; REJECTED is not geometric UNSAT','core_labels':list(CORE),'core_coordinates_checked':39,'whole_closed_box':True,'imported_theorem':'SEMI-E1 Theorem C, radius3/100, SLIDE-4/STRUT-4 via pinned inherited proof chain; no fresh full proof replay','conclusion':'Every actual 17-square packing in this whole box has L>=U' if status=='ACCEPTED' else None,'outside_fixed_identity_chart':outside,'unresolved_coordinates':uncertain,'max_position_distance_upper':str(max(z.b for q,k,z in metrics if k!='angle_rad')),'max_angle_distance_upper_rad':str(max(z.b for q,k,z in metrics if k=='angle_rad')),'frame':'identity, no translation/scaling/individual reflections','reference_sha256':PINS['e1_exact.json'],'box_sha256':hashlib.sha256(json.dumps(box,sort_keys=True).encode()).hexdigest()}

def axis_from_t(t,k=0):
    c=(1-t*t)/(1+t*t);s=2*t/(1+t*t)
    return (c,s) if k==0 else (-s,c)
def forcing_parallel_at_zero(delta):
    """Exact closed-center-box test of a simple word cell at equal angle0.
    Candidates +u_i,+u_j; transverse axes v_i,v_j; rho=1.
    Strictness is intentional. This does not certify all19 E1 cells.
    """
    dx,dy=(I(*v) for v in delta);return dy.abs().b<1 and dx.a>-1
if __name__=='__main__':
    box=json.loads(Path(sys.argv[1]).read_text());print(json.dumps(check_box(box),indent=2))
