import sys, json, time; sys.path.insert(0,'code')
import numpy as np
from passes import to_X, match, side, BAS, U, run
bas=json.load(open(BAS))
def get(l,v=0):
    c=sorted([b for b in bas if abs(b['L']-l)<2e-6], key=lambda b:b['L']); return to_X(c[min(v,len(c)-1)]['sq'])
A=get(4.678926); B0=get(4.675530); cost,B=match(A,B0)
t0=time.process_time()
r=run(A,B,K=32,log=print,tmax=200)
print('ok',r['ok'],'pass-U %.6f base-U %.6f barrier %.6f highest %s dip %.2e cpu %.0f'%(r['lam_minus_U'], r['base']-U, r['barrier_above_base'], r['highest_image'], r['dense_dip_E'], time.process_time()-t0))
