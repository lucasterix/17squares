import sys, numpy as np
sys.path.insert(0,'/private/tmp/claude-501/-Users-lucas-Documents-ChatGPT-maths/7baf73ae-8102-44e0-bdc9-082defbaaca5/scratchpad/el2')
sys.path.insert(0,'/Users/lucas/Documents/ChatGPT/maths')
from setup import *
np.set_printoptions(precision=6,suppress=True)
for pr in MULTI:
    print("="*70)
    print("pair",pr,"branches",VALID[pr])
    cols=[]
    for om in VALID[pr]:
        idxs=PAIRATOM[(pr,om)]
        for i in idxs: cols.append((om,i,rows[i][0]))
    M=np.array([Afull[:,i] for om,i,nm in cols])
    u,s,vt=np.linalg.svd(M)
    print("  atoms:",[(om,nm) for om,i,nm in cols])
    print("  singular values:",s)
    r=int((s>1e-9).sum()); print("  rank of the union of all branch gradients:",r)
    if r==2:
        # all in a 2-plane: express each as alpha*P0+beta*P1 using basis vt[:2]
        B=vt[:2]
        co=M@B.T
        print("  coords in 2-plane:")
        for (om,i,nm),c in zip(cols,co): print(f"    {om} {nm}: {c}  angle={np.arctan2(c[1],c[0]):.6f}")
