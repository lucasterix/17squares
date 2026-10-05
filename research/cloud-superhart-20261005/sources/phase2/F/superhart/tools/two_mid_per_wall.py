"""Exakte rationale Konstanten / endliche Überdeckung des Mid-Kapazitätssatzes."""
from pathlib import Path
from fractions import Fraction as F
import itertools,json,hashlib,time
from corner_band_cert import bernstein_upper
from poly_core import scale
H=F(20711,50000);T=F('4675530093604551/1000000000000000');SITE=F(999999999,10**9)
def main():
    start=time.process_time();coeff=[5,-75,500,-325,245];P={(() if k==0 else ((0,k),)):F(v) for k,v in enumerate(coeff)};bins=[]
    for k in range(16):
        lo,hi=H*k/16,H*(k+1)/16;bound=-bernstein_upper(scale(P,-1),[[lo,hi],[F(0),F(0)]]);assert bound>0;bins.append(dict(lo=str(lo),hi=str(hi),lower=str(bound)))
    coverage=[]
    for total in [5,6,7]:
        counts=[v for v in itertools.product(range(3),repeat=4) if sum(v)==total];orbits=[];unseen=set(counts)
        while unseen:
            v=min(unseen);images=set()
            for flip in [False,True]:
                b=v if not flip else (v[0],v[3],v[2],v[1])
                for k in range(4):images.add(b[k:]+b[:k])
            images&=set(counts);orbits.append(dict(representative=list(v),images=list(map(list,sorted(images)))));unseen-=images
        coverage.append(dict(total=total,counts=list(map(list,counts)),orbits=orbits))
    anchor=Path('data/virtual_anchor_constants.json');family=Path('data/wall_potential_family.json');margin=2*SITE+4*F(12,25)+2*F(2,5)-T;assert margin>0
    d=dict(type='two_mid_per_wall_saturated_anchor_constants_v1',T=str(T),site=str(SITE),shallow_depth='4/5',marker_depth='6/5',mid_tangent_lower='6/5',q_shallow_lower='12/25',q_marker_lower='2/5',half_angle_padding=str(H),q_shallow_positive_polynomial=list(map(str,coeff)),positive_bins=bins,three_mid_span_lower='48/25',three_mid_available_span_upper=str(T-2*SITE-F(4,5)),contradiction_margin=str(margin),anchor_certificate=str(anchor),anchor_sha256=hashlib.sha256(anchor.read_bytes()).hexdigest(),potential_family=str(family),potential_family_sha256=hashlib.sha256(family.read_bytes()).hexdigest(),wall_count_covers=coverage,whole_test_node_closed=False)
    p=Path('data/two_mid_per_wall.json');p.write_text(json.dumps(d,indent=2));out=dict(status='PASS_EXACT_TWO_MID_PER_WALL_CONSTANTS',sha256=hashlib.sha256(p.read_bytes()).hexdigest(),margin=str(margin),count_cover_sizes=[len(c['counts']) for c in coverage],cpu=time.process_time()-start,whole_test_node_closed=False);p.with_name(p.stem+'_python_verify.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
if __name__=='__main__':main()
