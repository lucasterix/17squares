import numpy as np
from collections import defaultdict
U=4.675530093604551; N=17
T=np.load('../data/census_table.npz')
L=T['L']; tau=T['tau'].astype(float); src=T['src']; key=T['key']; wg=T['wg'].astype(float); lo=T['loose']
sel=np.where(np.isin(src,['cat','bas']) & (L<U+0.021))[0]
lev=defaultdict(list)
for k in sel: lev[round(L[k],6)].append(k)
CORN=((0,2),(1,2),(0,3),(1,3))
for Lv in sorted(lev):
    ks=lev[Lv]
    # variants: distinct (sorted rounded tilts of non-loose squares)
    var=defaultdict(list)
    for k in ks:
        nl=tuple(sorted(np.round(tau[k][~lo[k]]).astype(int).tolist(),reverse=True)[:9])
        var[nl].append(k)
    for nl,kk in var.items():
        k=kk[0]
        cor=[]
        for a,b in CORN:
            ch=np.maximum(wg[k,a],wg[k,b]); j=np.argmin(ch); cor.append('%d@%.2f'%(round(tau[k,j]),ch[j]))
        wa=[int(((wg[k,w]<=0.05)&(tau[k]<=5)).sum()) for w in range(4)]
        print('%.6f n=%3d nonloose-steep %s | loose %s | corners %s | wallAx(W,E,S,N) %s'%(Lv,len(kk),[t for t in nl if t>3],
              np.round(tau[k][lo[k]],1).tolist(),cor,wa))
