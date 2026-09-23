"""Exclusion of eleven near-axis squares near six fixed obstacle frames.

Each actual obstacle may vary by rho in each centre/frame component. The
fixed square with side 1-8*rho is contained in every such actual obstacle.
Both polygon subtraction and the line-arrangement projection are checked.
"""
import json
from fractions import Fraction as F
from pathlib import Path
import centre_capacity as cap
import replay_capacity as replay
HERE=Path(__file__).resolve().parent

def main():
    source=json.loads((HERE/'inputs/e1v.json').read_text());L=F(source['L']);b=F(64,65)
    ids=[i for i,q in enumerate(source['squares']) if F(q['sin'])]
    claims=[]
    for omitted,phase in [(0,F(1,4)),(4,F(1,4)),(5,F(0)),(8,F(0)),(13,F(1,4))]:
        keep=[i for i in ids if i!=omitted]
        for k in range(7,31):
            rho=F(1,2**k);a=1-8*rho
            obs=[dict(source['squares'][i],side=str(a)) for i in keep]
            polys=cap.erosion(L,b,obs);number,strips=cap.bound(polys,L,b,phase)
            if number<=10:break
        else:raise ValueError('No uniform exclusion found')
        facets=[cap.forbidden(q,b) for q in obs]
        for strip in strips:
            l,h=map(F,strip['strip']);l=max(l,b/2);h=min(h,L-b/2)
            expected=replay.project(l,h,b/2,L-b/2,facets)
            if expected!=[tuple(map(F,x)) for x in strip['projection']]:raise ValueError('alternative replay mismatch')
        claims.append({'obstacle_indices':keep,'omitted_index':omitted,'rho':str(rho),'inner_side':str(a),
                       'near_axis_core_side':str(b),'phase':str(phase),'capacity':number,'strips':strips})
        print('ROBUST EXCLUSION omit',omitted,'rho',rho,'capacity',number,flush=True)
    report={'status':'ROBUST_EROSION_PASS','L':str(L),'scope':'Six labelled unit obstacles close to the listed admitted E1V frames; no eleven other unit squares with unsigned tilts <=1/64 fit. All centre coordinates and cos/sin frame components may differ by at most rho. No restriction or exclusion of the full seven-obstacle E1 family is claimed.','cases':claims,'audit_status':'Master derivation and two exact projection formulations; non-author audit pending.'}
    (HERE/'robust_erosion_result.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':main()
