"""DISCOVERY ONLY: random search for genuine switch single squares (d<a<s) satisfying their atoms."""
import sys, os, random, collections
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fractions import Fraction as Fr
import jlp as J, myR
S,D,V=J.S,J.D,J.V
exec(open('explore/dbg_c3b.py').read().split('found=collections.Counter()')[0])
random.seed(5); hits=[]
for trial in range(30000):
    m=Fr(random.randint(0,25000),100000); sg=random.choice((1,-1)); j=0
    f=J.f_of_w(J.w_of(m))
    if f>=S-Fr(3,10000): continue
    aval=Fr(random.randint(int(f*10000)+1, int(S*10000)-1),10000)
    cx=(S,S+aval)
    if cx[1]-cx[0]<f: continue
    x=cx[0]+f/2+(cx[1]-cx[0]-f)*Fr(random.randint(0,1000),1000)
    y=S+f/2+(S+D-f)*Fr(random.randint(0,1000),1000)
    if ok_atoms(((x,y),(J.c_of(m),sg*J.a_of(m))),[D,D,aval,S,S]):
        hits.append((m,sg,aval,x,y))
print(len(hits)); print([(float(h[0]),h[1],float(h[2]),float(h[3]),float(h[4])) for h in hits[:10]])
