import pickle, numpy as np, itertools, ast
from scipy.optimize import linprog
d=pickle.load(open('cons.pkl','rb'))
WC=d['WC']; PB={ast.literal_eval(k):v for k,v in d['PB'].items()}
NV=52; iL=51
def minL(rows):
    A=np.array(rows); c=np.zeros(NV); c[iL]=1.0
    return linprog(c,A_ub=-A,b_ub=np.zeros(len(A)),bounds=[(-1,1)]*NV,method='highs')
rows_all=[g for (_,g,_) in WC]+[g for p in PB for b,l in PB[p] for (_,g,_) in l]
print("--- ADVERSARIAL TESTS of the LP machinery ---")
# T1: drop all wall constraints -> must be able to shrink
r=minL([g for p in PB for b,l in PB[p] for (_,g,_) in l]); print("T1 no walls          : min dL =",r.fun,"(expect -1)")
# T2: only walls, no pairs -> squares can be shrunk together? walls alone still bound L from below? no
r=minL([g for (_,g,_) in WC]); print("T2 walls only        : min dL =",r.fun,"(expect -1)")
# T3: drop ONE stressed wall constraint from full AND set
base=list(rows_all)
for drop in range(len(WC)):
    rows=[g for i,(_,g,_) in enumerate(WC) if i!=drop]+[g for p in PB for b,l in PB[p] for (_,g,_) in l]
    r=minL(rows)
    if r.fun<-1e-9: print("   dropping wall cons",WC[drop][0],"-> min dL =",round(r.fun,6))
# T4: random subsets should often be negative
import random; random.seed(0); neg=0
for _ in range(30):
    k=random.randrange(1,len(rows_all))
    r=minL(random.sample(rows_all,k))
    if r.fun<-1e-9: neg+=1
print("T4 random subsets giving descent:",neg,"/30")
# T5: perturb one gradient slightly - should be robust
r=minL(rows_all); print("T5 full AND set      : min dL =",r.fun)
