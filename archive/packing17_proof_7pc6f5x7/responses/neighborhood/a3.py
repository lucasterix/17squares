import pickle, numpy as np, itertools, ast
from scipy.optimize import linprog
d=pickle.load(open('cons.pkl','rb'))
WC=d['WC']; PB={ast.literal_eval(k):v for k,v in d['PB'].items()}
NV=52; iL=51
def solve(rows,label,verbose=True):
    A=np.array([r for r in rows])
    # min dL s.t. A d >= 0, -1<=d<=1
    c=np.zeros(NV); c[iL]=1.0
    res=linprog(c, A_ub=-A, b_ub=np.zeros(len(A)), bounds=[(-1,1)]*NV, method='highs')
    return res
rows_all=[g for (_,g,_) in WC]
for p in PB:
    for b,l in PB[p]:
        for (_,g,_) in l: rows_all.append(g)
r=solve(rows_all,'AND-of-all')
print("AND of ALL tight valid constraints (smallest cone): min dL =",r.fun, r.status)
# now the per-branch-choice LPs
pairs=sorted(PB.keys())
choices=[range(len(PB[p])) for p in pairs]
worst=[]
cnt=0
import sys
best_neg=None
for combo in itertools.product(*choices):
    rows=[g for (_,g,_) in WC]
    for p,ci in zip(pairs,combo):
        for (_,g,_) in PB[p][ci][1]: rows.append(g)
    r=solve(rows,'')
    cnt+=1
    if r.fun is None: print("LP fail",combo); continue
    worst.append((r.fun,combo))
    if best_neg is None or r.fun<best_neg[0]: best_neg=(r.fun,combo,r.x.copy())
    if cnt%800==0: print("  ...",cnt,"min so far",best_neg[0]); sys.stdout.flush()
worst.sort()
print("TOTAL branch choices tested:",cnt)
print("most negative min dL:",worst[0][0])
print("number of branch choices with min dL < -1e-9:",sum(1 for f,_ in worst if f<-1e-9))
print("worst 10:")
for f,c in worst[:10]: print("   ",f,c)
np.save('best_dir.npy',best_neg[2])
pickle.dump((pairs,worst[:50],best_neg[1]),open('worst.pkl','wb'))
