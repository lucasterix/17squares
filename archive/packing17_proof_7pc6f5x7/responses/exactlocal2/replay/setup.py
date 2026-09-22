import sys, json, itertools, collections
sys.path.insert(0,'/Users/lucas/Documents/ChatGPT/maths')
import numpy as np
import root_stress_exact as R
from root_stress_exact import rows, NV, IL

TV = 0.4683814595235319420370513482829751360657
def kf(a):
    r=0.0
    for c in reversed(a): r=r*TV+float(c)
    return r

def parse(nm):
    if nm.startswith('wall'):
        i=int(nm.split('sq')[1].split()[0]); k=int(nm.split(' v')[1])
        return ('wall', i, nm.split()[1], k)
    o=int(nm.split('o')[1].split()[0]); m=int(nm.split(' m')[1].split()[0])
    q=int(nm.split('sq')[1].split()[0]); k=int(nm.split(' v')[1])
    return ('pair', o, m, q, k)

# exact valid-branch data
VALID = {
 (0,5):[(0,3),(5,1)], (0,8):[(0,2),(8,0)], (0,10):[(0,1)], (0,14):[(0,0)],
 (1,7):[(7,1)], (2,6):[(2,1),(6,3)], (3,6):[(3,2)], (3,8):[(3,0),(8,2)],
 (3,13):[(3,3),(13,1)], (3,15):[(3,1)], (4,8):[(4,1),(8,3)], (4,16):[(4,3)],
 (5,16):[(16,1)], (7,8):[(8,1)], (7,10):[(7,0)], (7,15):[(7,2)],
 (11,12):[(11,2),(12,0)], (11,16):[(11,1),(16,3)], (12,13):[(13,3)],
 (12,16):[(12,0),(12,1),(16,2),(16,3)],
}   # square 9 pairs (2,9),(6,9) DELETED

WALL_OK=[]; PAIRATOM=collections.defaultdict(list); OTHER=[]
for idx,(nm,gr) in enumerate(rows):
    p=parse(nm)
    if p[0]=='wall':
        if p[1]!=9: WALL_OK.append(idx)
        else: OTHER.append(idx)
        continue
    _,o,m,q,k=p
    pr=(min(o,q),max(o,q))
    if pr in VALID and (o,m) in VALID[pr]:
        PAIRATOM[(pr,(o,m))].append(idx)
    else:
        OTHER.append(idx)

SINGLE=[pr for pr in VALID if len(VALID[pr])==1]
MULTI =[pr for pr in VALID if len(VALID[pr])>1]
SINGLE.sort(); MULTI.sort()
COMMON = sorted(WALL_OK + [i for pr in SINGLE for i in PAIRATOM[(pr,VALID[pr][0])]])
ASSIGNMENTS = list(itertools.product(*[VALID[pr] for pr in MULTI]))

def atoms_of(assign):
    s=list(COMMON)
    for pr,om in zip(MULTI,assign): s+=PAIRATOM[(pr,om)]
    return sorted(s)

# float gradient matrix
NR=len(rows)
Afull=np.zeros((NV,NR))
for c,(nm,gr) in enumerate(rows):
    for i,v in gr.items(): Afull[i,c]=kf(v)

if __name__=='__main__':
    print("wall rows kept (sq!=9):",len(WALL_OK)," dropped sq9 walls:",sum(1 for i in OTHER if rows[i][0].startswith('wall')))
    print("single-branch pairs:",len(SINGLE),SINGLE)
    print("multi-branch pairs:",len(MULTI),[(pr,len(VALID[pr])) for pr in MULTI])
    print("ASSIGNMENTS:",len(ASSIGNMENTS))
    print("COMMON atoms:",len(COMMON))
    print("atoms per assignment:",len(atoms_of(ASSIGNMENTS[0])))
    # square 9 columns must vanish on every retained atom, for every assignment
    allused=set()
    for a in ASSIGNMENTS: allused|=set(atoms_of(a))
    sub=Afull[:,sorted(allused)]
    print("max |A| on square-9 coords (27,28,29) over ALL retained atoms:",np.abs(sub[[27,28,29],:]).max())
    for j in range(17):
        occ=sorted({j2 for j2 in [j] if np.abs(sub[3*j+2,:]).max()>1e-12})
        pass
    Jall=[j for j in range(17) if np.abs(sub[3*j+2,:]).max()>1e-12]
    print("angles occurring in the union of retained atoms:",Jall)
    Jcom=[j for j in range(17) if np.abs(Afull[3*j+2,COMMON]).max()>1e-12]
    print("angles occurring in COMMON:",Jcom)
