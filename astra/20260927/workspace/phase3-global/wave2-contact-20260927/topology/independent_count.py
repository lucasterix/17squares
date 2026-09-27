"""Independent exact Q(sqrt(2)) count. Stdlib only, no floating-point decisions."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json,hashlib,time
P=Path(__file__).resolve().parent

def sign(x,y):
 x,y=F(x),F(y)
 if x==0:return (y>0)-(y<0)
 if y==0:return (x>0)-(x<0)
 if x>0 and y>0:return 1
 if x<0 and y<0:return -1
 d=x*x-2*y*y
 return ((d>0)-(d<0))*(1 if x>0 else -1)

def compare(a,b,c,d):return sign(F(a)-F(c),F(b)-F(d))

start=time.process_time();lo,hi=F(233,50),F(117,25) # [4.66,4.68], larger than the target interval
words=[];counts={};excluded=[]
for n in range(1,7):
 keep=[]
 for letters in product('AD',repeat=n):
  w=''.join(letters);a=w.count('A');b=w.count('D');ends=(w[0]=='A')+(w[-1]=='A')
  # For n<3 no strengthened endpoint bound is invoked.
  good=n<3 or sign(F(a)+F(ends,2),F(b)-hi)<=0
  if good:keep.append(w)
  else:excluded.append(w)
 counts[str(n)]=len(keep)
 if n<=5:words.extend(keep)
# All n>=6 are impossible: minimal end-corrected length is n-2+2sqrt(2),
# since replacing a D endpoint by A changes this by 3/2-sqrt(2)>0,
# and replacing an inner A by D changes this by sqrt(2)-1>0.
assert sign(F(3,2),-1)>0 and sign(-1,1)>0
assert sign(4,F(2)-hi)>0
assert counts=={'1':2,'2':4,'3':8,'4':16,'5':16,'6':0}
hits=[];all_spectra=[]
for a in range(18):
 for b in range(18-a):
  if not a+b:continue
  for kind,(r,s) in [('axis',(F(a),F(b))),('diagonal',(F(b),F(a,2)))]:
   inside=compare(r,s,lo,0)>=0 and compare(r,s,hi,0)<=0
   if inside:hits.append({'a':a,'b':b,'kind':kind})
   all_spectra.append({'a':a,'b':b,'kind':kind,'rational':str(r),'sqrt2_coefficient':str(s),'below_interval':compare(r,s,lo,0)<0,'above_interval':compare(r,s,hi,0)>0})
assert hits==[]
out={'ok':True,'ambient_L_interval':[str(lo),str(hi)],'counts_by_length':counts,'oriented_nonempty_words':words,'count_nonempty':len(words),'count_with_empty':1+len(words),'all_n_ge_6_excluded':True,'pure_W_spectrum_tests':len(all_spectra),'pure_W_hits':hits,'spectrum_rows':all_spectra,'cpu_s':time.process_time()-start,'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'arithmetic':'exact signs in Q(sqrt(2)); no FLOAT comparison'}
(P/'INDEPENDENT_COUNT.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ('oriented_nonempty_words','spectrum_rows')}))
