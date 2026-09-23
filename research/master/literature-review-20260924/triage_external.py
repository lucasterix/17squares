"""Limited, original rational premise triage. NOT a full certificate verifier.

Input is the separately obtained, pinned public n17 certificate. No network,
external imports, source checker execution, or centre-coverage scan occurs.
The source's point-index convention is retained to interpret its data.
"""
import argparse
from fractions import Fraction as F
from pathlib import Path
import hashlib,itertools,json
EXPECTED='0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec'

def require(x,msg):
    if not x:raise ValueError(msg)

def qmin(a,b,c,l,h):
    values=[a*l*l+b*l+c,a*h*h+b*h+c]
    if a>0 and l<=-b/(2*a)<=h:values.append(c-b*b/(4*a))
    return min(values)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('certificate',type=Path);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    raw=args.certificate.read_bytes();require(hashlib.sha256(raw).hexdigest()==EXPECTED,'certificate identity')
    d=json.loads(raw);L,A=F(d['L']),F(d['A']);D=d['coordinate_denominator'];W=d['weight_denominator']
    require(type(D) is int and type(W) is int and D>0 and W>0,'scales')
    side=L*D;require(side.denominator==1,'coordinate lattice');side=int(side)
    def transform(p,k):
        x,y=p
        if k&4:x,y=y,x
        if k&2:x=side-x
        if k&1:y=side-y
        return x,y
    points=[];weights=[]
    for x,y,w in d['point_orbits']:
        require(all(type(z) is int for z in (x,y,w)) and w>=0 and 0<=x<=side and 0<=y<=side,'site')
        orbit=sorted({transform((x,y),k) for k in range(8)})
        points.extend(orbit);weights.extend([w]*len(orbit))
    require(len(set(points))==len(points),'duplicate sites');index={p:i for i,p in enumerate(points)}
    triple_budget=0;triples=0
    for row in d['threshold_orbits']:
        group=row['triples'];w=row['weight'];require(type(w) is int and w>=0 and len(group)>0,'triple weight')
        for t in group:require(len(t)==3 and len(set(t))==3 and all(type(i) is int and 0<=i<len(points) for i in t),'indices')
        declared={frozenset(t) for t in group}
        transformed={frozenset(index[transform(points[i],k)] for i in group[0]) for k in range(8)}
        require(len(declared)==len(group) and declared==transformed,'D4 triple closure')
        triple_budget+=w*len(group);triples+=len(group)
    point_budget=sum(weights);budget=point_budget+triple_budget
    require(budget==d['budget_units'],'budget')
    require(point_budget+5*triple_budget<2**50,'integer accumulator budget')
    previous=F(0);checks=0;margin=F(1,10**12)
    for left,right,t,B in d['entries']:
        l,h,t,B=map(F,(left,right,t,B));require(previous==l<h and B>0,'interval cover');previous=h
        # All signed projections of a fixed core onto the varying parent axes.
        # Multiply by (1+t^2)(1+u^2)>0; four quadratics suffice without
        # relying on an endpoint-only trigonometric maximum argument.
        for e,f in itertools.product((-1,1),repeat=2):
            r=e*(1-t*t)+2*f*t
            aa=(A-margin)*(1+t*t)+B*r
            bb=-B*(4*e*t-2*f*(1-t*t))
            cc=(A-margin)*(1+t*t)-B*r
            require(qmin(aa,bb,cc,l,h)>=0,'strict parent-core containment')
            checks+=1
    require(previous*previous+2*previous>1,'folded angle range')
    require(F(d['bound'])==L/A==F(461300,99853),'rescaling')
    gamma=d['minimum_units'];require(type(gamma) is int,'minimum field')
    surplus=17*gamma-budget;require(surplus>0,'conditional count')
    report={'status':'LIMITED_PREMISE_TRIAGE_PASS_NOT_FULL_VERIFICATION','certificate_sha256':EXPECTED,
      'point_sites':len(points),'point_budget_units':point_budget,'triple_instances':triples,'triple_budget_units':triple_budget,
      'total_budget_units':budget,'weight_denominator':W,'angle_intervals':len(d['entries']),
      'signed_quadratic_containment_checks':checks,'uniform_strict_core_margin_at_least':str(margin),
      'D4_sites_and_triples':'PASS','angle_interval_cover':'PASS','scaled_side':str(L/A),
      'source_asserted_minimum_charge_units':gamma,'conditional_counting_surplus_units':surplus,
      'source_minimum_charge_reverified':False,'all_centre_coverage_replayed':False,
      'full_external_bound_accepted_in_this_repository':False,
      'remaining':'Universal minimum charge over every legal centre, source checker soundness, independent complete replay, and final audit. No global bound is changed by this triage.'}
    args.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
