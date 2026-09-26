import json, math, numpy as np
WS='/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
recs=[json.loads(l) for l in open(WS+'/phase1/C/catalogue.jsonl')]
recs.sort(key=lambda r:r['L'])
def show(r):
    X=np.array(r['X']); n=17; L=r['L']
    x,y,t=X[:n],X[n:2*n],X[2*n:]
    d=np.degrees(t)%90; sg=np.where(d>45,d-90,d)
    h=0.5*(np.abs(np.cos(t))+np.abs(np.sin(t)))
    print('L=%.9f tilts'%L, r['tilt_multiset'])
    for i in range(n):
        w=[]
        if abs(x[i]-h[i])<1e-6: w.append('W')
        if abs(L-x[i]-h[i])<1e-6: w.append('E')
        if abs(y[i]-h[i])<1e-6: w.append('S')
        if abs(L-y[i]-h[i])<1e-6: w.append('N')
        print('%2d x=%.4f y=%.4f tilt=%7.3f %s'%(i,x[i],y[i],sg[i],''.join(w)))
show(recs[0])
