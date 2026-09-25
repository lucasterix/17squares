"""Exact applicability check, reconstructed from XR's stated rectangle formulas.
No producer code import, discovery, or claim of full XR/S1J admission.
"""
from fractions import Fraction as F
from pathlib import Path
import json
V=F(11689,2500);s=F(3937,4000);d=V-4*s
holes={(0,1),(1,2)};rows=[];owners={}
for axis in ('v','h'):
    for k in range(4):
        members=[l for l in range(4) if ((k,l) if axis=='v' else (l,k)) not in holes]
        n=len(members);E=[F(0)]*(n+1);S=[F(0)]*(n+1);S[n]=V
        for j in range(1,n+1):E[j]=max(E[j-1]+1,(members[j-1]+1)*s)
        for j in range(n,0,-1):S[j-1]=min(S[j]-1,members[j-1]*s+d)
        for j in range(1,n+1):
            l=members[j-1];token=(k,l) if axis=='v' else (l,k)
            anchor=(k*s+d,(k+1)*s)
            box=(anchor,(S[j-1],E[j])) if axis=='v' else ((S[j-1],E[j]),anchor)
            assert all(a<b for a,b in box)
            rows.append({'token':token,'axis':axis,'box':[[str(a),str(b)] for a,b in box]})
            owners.setdefault(token,[]).append(box)
bounds=[]
for token,boxes in owners.items():
    sides=[max(b[k][1] for b in boxes)-min(b[k][0] for b in boxes) for k in (0,1)]
    assert max(sides)<=F(811,2500) and F(811,2500)**2<F(1,2)
    bounds.append({'token':token,'bounding_box_sides':list(map(str,sides))})
assert len(rows)==28 and len(bounds)==14
assert s-F(3,4)==F(937,4000) and F(3,4)**2>F(1,2)
out={'source_commit':'94723286ba3a25b3191e72efb4a1744077ffd32b',
     'source_formula':'teams/team-a/runs/20260924-18/consumer-design-v2-check/k_geom.py: xr_rects',
     'scope':'Each raw XR rectangle and each same-owner convex hull is too small for the current NOTCH rectangle hypotheses. This does not bound all stronger token information.',
     'rows':rows,'owner_bounds':bounds,'maximum_side':'811/2500',
     'sufficient_new_centre_box_width_for_side_3_4':'937/4000'}
(Path(__file__).resolve().parent/'XR_DIMENSIONS.json').write_text(json.dumps(out,indent=2)+'\n')
print('PASS: 28 raw XR rectangles and all 14 same-owner hulls fail the NOTCH size premise; explicit stronger centre-pin threshold recorded.')
