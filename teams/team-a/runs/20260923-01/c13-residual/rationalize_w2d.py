# Discovery helper (floats only to choose numbers): rationalise a float R2D configuration and run the
# EXACT checker w2d_check.check; tries a few roundings and small margin-improving perturbations.
import sys, json, math, random
from fractions import Fraction as Fr
from w2d_check import check
from flt_witness_ALRS import energy
def to_w(holes, T, boxes, den=10000, tauden=1000):
    sq=[]
    for (x,y,deg),bx in zip(T,boxes):
        t=math.radians(abs(deg)); tau=Fr(round(math.tan(t/2)*tauden),tauden)
        sq.append({'x':str(Fr(round(x*den),den)),'y':str(Fr(round(y*den),den)),'tau':str(tau),'sign':1 if deg>=0 else -1,'box':[str(bx[0]),str(bx[1])]})
    return {'holes':[list(hh) for hh in holes],'squares':sq}
if __name__=='__main__':
    holes=[tuple(x) for x in json.loads(sys.argv[1])]; T=json.loads(sys.argv[2]); boxes=json.loads(sys.argv[3]); out=sys.argv[4]
    W=to_w(holes,T,boxes)
    ok,rep=check(W)
    print('\n'.join(rep)); print('OK' if ok else 'NOT OK')
    if ok: json.dump(W,open(out,'w'),indent=1)
