import time, math, numpy as np
from charts import *
from nlp import solve
t=time.time()
for ch,nm in [(iso(WORD,1e-3,math.radians(0.05)),'word tiny'),(iso(POCKET,0.02,math.radians(0.5)),'pocket .02/.5'),(iso(WORD,0.05,math.radians(1)),'word .05/1')]:
    r=solve(REF,LB+0.0005,ch,verbose=False)
    print(nm,'L-LB=%.3e'%(r['L']-LB),'ok',r['ok'],'cont %.1e worst %.1e'%(r['cont'],r['worst']),'viol %.1e'%r['chart_viol'],'hist',[(h[0],h[1],round(h[2]-LB,9)) for h in r['hist']],'%.1fs'%(time.time()-t))
