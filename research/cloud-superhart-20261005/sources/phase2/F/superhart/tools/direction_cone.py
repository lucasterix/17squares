"""Trennnormale im Quadranten: unzulässige Winkelhälfte separat ausschließen."""
from fractions import Fraction as Q
from copy import deepcopy
from monotone_wall_push import boxes
from unit_projection_options import possible

def prove(d,i,j,opt,from_square,quadrant):
    owner=i if opt<4 else j;edge=opt%4;sigma=(1 if edge%2==0 else -1)*(1 if owner==from_square else -1)
    is_u=edge<2
    expected=1 if is_u or quadrant=='NE' else -1
    assert sigma==expected,('Normale in falscher gerichteter Halbachse',opt,quadrant)
    positive_angle=(quadrant=='NE') if is_u else (quadrant=='SE')
    b=boxes(d);lo,hi=b[owner][2];r=dict(option=opt,owner=owner,normal='u' if is_u else ('v' if quadrant=='NE' else '-v'))
    if (positive_angle and lo<0) or (not positive_angle and hi>0):
        a,z=(lo,min(hi,Q(0))) if positive_angle else (max(lo,Q(0)),hi)
        bad=deepcopy(d);bad['center'][3*owner+2]=str((a+z)/2);bad['radii'][3*owner+2]=str((z-a)/2)
        p=possible(bad,i,j)
        if opt not in p['allowed']:r['off_cone_exclusion']=dict(parameter_interval=[str(a),str(z)],pair_proof=p)
        else:
            pieces=[]
            def cover(lo,hi,depth,proof=None):
                q=deepcopy(d);q['center'][3*owner+2]=str((lo+hi)/2);q['radii'][3*owner+2]=str((hi-lo)/2);proof=proof or possible(q,i,j)
                if opt not in proof['allowed']:pieces.append(dict(parameter_interval=[str(lo),str(hi)],pair_proof=proof));return
                assert depth<4 and lo<hi,('Gemischte Normale auf unzulaessiger Winkelhaelfte',opt,quadrant)
                mid=(lo+hi)/2;cover(lo,mid,depth+1);cover(mid,hi,depth+1)
            cover(a,z,0,p);r['off_cone_exclusion']=dict(parameter_interval=[str(a),str(z)],partition=pieces)
    return r
