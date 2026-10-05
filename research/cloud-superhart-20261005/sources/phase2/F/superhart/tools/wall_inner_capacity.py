"""Exakte Konstanten der verbreiterten Nichtanker-Wandkapazität."""
from pathlib import Path
from fractions import Fraction as F
import json,hashlib,time,argparse
from poly_core import scale
from corner_band_cert import bernstein_upper
H=F(20711,50000);T=F('4675530093604551/1000000000000000');SITE=F(999999999,10**9)
CO=[3,-46,200,-146,97]
def data():
    P={(() if k==0 else ((0,k),)):F(v) for k,v in enumerate(CO)};bins=[]
    for k in range(32):
        a,b=H*k/32,H*(k+1)/32;lower=-bernstein_upper(scale(P,-1),[[a,b],[F(0),F(0)]]);assert lower>0
        bins.append(dict(lo=str(a),hi=str(b),lower=str(lower)))
    anchor=Path('data/virtual_anchor_constants.json');family=Path('data/wall_potential_family.json')
    assert hashlib.sha256(anchor.read_bytes()).hexdigest()=='64435117faaeacaffcde7cbf3e39c2713af4c3b4952ab23d41b58597f2469115'
    assert hashlib.sha256(family.read_bytes()).hexdigest()=='f894d3b4b76a774ad204f795e9a8d2766fb77ac3372b0eba3e80f40ef890bbf0'
    # All remaining geometric inequalities use the previously replayed family.
    from wall_potential_family import produce
    assert produce()==json.loads(family.read_text())
    span=F(47,25);available=T-2*SITE-F(4,5);margin=span-available;assert margin>0
    assert F(5,4)-SITE<F(2,5) and T-2*SITE<F(16,5)
    return dict(type='two_nonanchors_widened_wall_constants_v1',T=str(T),site=str(SITE),half_angle_padding=str(H),
                required_anchor_count=4,shallow_depth='24/25',q_shallow_lower='47/100',marker_depth='6/5',q_marker_lower='2/5',
                positive_polynomial=list(map(str,CO)),positive_bins=bins,three_nonanchor_span_lower=str(span),
                three_nonanchor_available_span_upper=str(available),contradiction_margin=str(margin),
                shallow_capacity=2,resource_depths=['6/5','5/4'],resource_budget=str(T-2*SITE),resource_uniform_capacity=3,
                anchor_certificate=str(anchor),anchor_sha256=hashlib.sha256(anchor.read_bytes()).hexdigest(),
                potential_family=str(family),potential_family_sha256=hashlib.sha256(family.read_bytes()).hexdigest(),whole_test_node_closed=False)
def main():
    p=argparse.ArgumentParser();p.add_argument('--verify');a=p.parse_args();start=time.process_time();d=data()
    path=Path(a.verify or 'data/wall_inner_capacity.json')
    if a.verify:assert json.loads(path.read_text())==d
    else:path.write_text(json.dumps(d,indent=2))
    r=dict(status='PASS_EXACT_WIDENED_NONANCHOR_WALL_CONSTANTS',sha256=hashlib.sha256(path.read_bytes()).hexdigest(),margin=d['contradiction_margin'],cpu=time.process_time()-start,whole_test_node_closed=False)
    path.with_name(path.stem+'_python_verify.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))
if __name__=='__main__':main()
