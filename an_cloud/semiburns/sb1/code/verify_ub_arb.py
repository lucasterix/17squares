"""Path B (independent): check a certificate <x>.cert.json written by path A using python-flint arb intervals only
(own vertex/SAT/containment/chart code). Certificate: exact rational centres and Pythagorean-rational (cos, sin), side L'.
Checks: cos^2+sin^2==1 exactly (Fraction); containment and pairwise separation (some edge normal of either square
separates) in arb at 256 bits -- a pair counts as separated only if the interval inequality is certified;
chart membership: pocket core rows and angle rows with radii + 1e-8, beta = beta_hint (must lie in I_beta).
Exit 0 iff everything is certified. Option --tamper <kind> for negative controls: shrinkL | swap | beta."""
import sys, json, math
from fractions import Fraction as Fr
import flint
flint.ctx.prec=256
A=lambda q: flint.arb(Fr(q).numerator)/Fr(q).denominator
def main(fn,tamper=None):
    c=json.load(open(fn)); S=[[Fr(v) for v in s] for s in c['squares']]; L=Fr(c['Lprime']); ch=c['chart']
    ok_py=all(s[2]**2+s[3]**2==1 for s in S)
    if tamper=='shrinkL': L-=Fr(1,10**6)
    if tamper=='swap': S[14],S[11]=S[11],S[14]
    SA=[[A(v) for v in s] for s in S]; LA=A(L); h=flint.arb(1)/2
    def V(s):
        x,y,cc,ss=s; return [(x+cc*a*h-ss*b*h, y+ss*a*h+cc*b*h) for a,b in ((1,1),(-1,1),(-1,-1),(1,-1))]
    VS=[V(s) for s in SA]
    ok_cont=all(bool(p[0]>=0) and bool(p[1]>=0) and bool(p[0]<=LA) and bool(p[1]<=LA) for vs in VS for p in vs)
    n_sep=0
    for i in range(17):
        for j in range(i+1,17):
            done=False
            for (nx,ny) in ((SA[i][2],SA[i][3]),(-SA[i][3],SA[i][2]),(SA[j][2],SA[j][3]),(-SA[j][3],SA[j][2])):
                pi=[nx*p[0]+ny*p[1] for p in VS[i]]; pj=[nx*p[0]+ny*p[1] for p in VS[j]]
                if all(bool(a<=b) for a in pi for b in pj) or all(bool(b<=a) for a in pi for b in pj): done=True; break
            n_sep+=done
    ok_sep=(n_sep==136)
    # chart (independent re-implementation)
    d=json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact/data/burns_F2_exact.json'))
    R=[[A(Fr(s[k])) for k in ('x','y','cos','sin')] for s in d['squares']]
    tol=flint.arb(1)/10**8; rp=A(Fr(ch['rp']).limit_denominator(10**9))+tol
    ra=flint.arb(ch['ra_deg'])*flint.arb.pi()/180+tol; raf=(flint.arb(ch['raf_deg'])*flint.arb.pi()/180+tol) if ch.get('raf_deg') else ra
    beta=flint.arb(c['beta_hint_deg'])*flint.arb.pi()/180
    if tamper=='beta': beta=beta+flint.arb(3)*flint.arb.pi()/180
    ok_beta=bool(beta>=flint.arb(ch['beta_deg'][0])*flint.arb.pi()/180) and bool(beta<=flint.arb(ch['beta_deg'][1])*flint.arb.pi()/180)
    ux,uy=R[14][2],R[14][3]
    def rel_angle(q):
        # angle of S[q] minus reference angle, reduced mod pi/2 to the representative nearest 0 (via atan2 of the rotation)
        cq,sq=SA[q][2],SA[q][3]; cr,sr=R[q][2],R[q][3]
        cd=cq*cr+sq*sr; sd=sq*cr-cq*sr            # rotation by (theta_q - theta_ref)
        a=flint.arb.atan2(sd,cd); k=round(float(a.mid())/(math.pi/2)); return a-k*flint.arb.pi()/2
    ok_pos=True
    for q in (3,14,11,10,16,13,9,4):
        dx=SA[q][0]-R[q][0]; dy=SA[q][1]-R[q][1]
        if q==14: t1=ux*dx+uy*dy; t2=-uy*dx+ux*dy; s=ch['s14']
        elif q==4: t1=-uy*dx+ux*dy; t2=ux*dx+uy*dy; s=ch['s4']
        elif q==16: t1=dx; t2=dy; s=ch['s16']
        else: t1=dx; t2=dy; s=None
        if s is None: ok_pos&=bool(abs(t1)<=rp) and bool(abs(t2)<=rp)
        else: ok_pos&=bool(t1>=flint.arb(s[0])-rp) and bool(t1<=flint.arb(s[1])+rp) and bool(abs(t2)<=rp)
    ok_ang=all(bool(abs(rel_angle(q)-beta)<=ra) for q in (14,11,10,4)) and all(bool(abs(rel_angle(q))<=raf) for q in (3,16,13,9))
    ok=ok_py and ok_cont and ok_sep and ok_pos and ok_ang and ok_beta
    print(json.dumps(dict(cert=fn.split('/')[-1],tamper=tamper,ok=ok,pyth=ok_py,cont=ok_cont,sep_pairs=n_sep,pos=ok_pos,ang=ok_ang,beta_in=ok_beta,Lprime=c['Lprime'])))
    return ok
if __name__=='__main__':
    fn=sys.argv[1]; ok=main(fn); bad=[main(fn,t) for t in ('shrinkL','swap','beta')]
    print('pathB ok=%s; tampered accepted=%s (all must be False)'%(ok,bad)); sys.exit(0 if ok and not any(bad) else 1)
