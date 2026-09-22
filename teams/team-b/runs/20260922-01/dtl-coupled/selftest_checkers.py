"""Negative controls for the exact checkers: perturbed witnesses that MUST be rejected.

    python selftest_checkers.py witness_E1class_L465.json

T1: shrink L by 1/100 without moving squares            -> (R1) must FAIL
T2: move an axis square onto a tilted neighbour          -> (R3) must FAIL
T3: add a copy of an axis square shifted by 1/2 in x     -> (R2) and (R3) must FAIL
Each test writes a temporary JSON next to this file and runs both kernels.
"""
import json, os, subprocess, sys
from fractions import Fraction as F
HERE=os.path.dirname(os.path.abspath(__file__))
def run(path, kernel):
    r=subprocess.run([sys.executable, os.path.join(HERE,kernel), path], capture_output=True, text=True, cwd=HERE)
    return r.returncode, r.stdout
def main():
    src=sys.argv[1]; d=json.load(open(os.path.join(HERE,src)))
    ok=True
    tests=[]
    t1=json.loads(json.dumps(d)); t1['L']=str(F(d['L'])-F(1,100)); tests.append(('T1 shrink L',t1,'(R1)'))
    t2=json.loads(json.dumps(d))
    ax=[i for i,q in enumerate(d['squares']) if F(q['sin'])==0]; tl=[i for i,q in enumerate(d['squares']) if F(q['sin'])!=0]
    t2['squares'][ax[0]]['x']=d['squares'][tl[0]]['x']; t2['squares'][ax[0]]['y']=d['squares'][tl[0]]['y']
    tests.append(('T2 axis square onto tilted square',t2,'(R3)'))
    t3=json.loads(json.dumps(d)); q=dict(d['squares'][ax[0]]); q['x']=str(F(q['x'])+F(1,2)); t3['squares'].append(q)
    tests.append(('T3 extra overlapping square',t3,'(R3)'))
    for name,dd,item in tests:
        p=os.path.join(HERE,'_selftest_tmp.json'); json.dump(dd,open(p,'w'))
        for k in ('check_witness.py','check_witness_alt.py'):
            rc,out=run('_selftest_tmp.json',k)
            rej = rc!=0
            print('%-36s %-22s rejected=%s' % (name,k,rej))
            ok &= rej
        os.remove(p)
    print('SELFTEST:', 'ALL NEGATIVE CONTROLS REJECTED' if ok else 'FAILURE')
    return ok
if __name__=='__main__':
    sys.exit(0 if main() else 1)
