"""Characterise the min-L configuration of each (beta, rp, ra) group of a profile run."""
import sys, json, math, numpy as np, collections
from charts import slide, POCKET, REF, LB
from chart import chart_dist, wrap90
U=4.675530093604550951634
atl=json.load(open('../data/atlas_all.json'))
def nearest_basin(X,L):
    best=(9,None)
    for a in atl:
        P=np.array(a['P'])
        # compare full 17-square poses (rp=1, ra=1 rad -> unnormalised sup)
        v,g,m=chart_dist(P,a['L'],X,list(range(17)),1.0,0.25)
        if v<best[0]: best=(v,a['name'])
    return best
R=[json.loads(l) for l in open('../runs/%s.jsonl'%sys.argv[1])]
grp=collections.defaultdict(list)
for r in R:
    if r['ok'] and r['viol']<1e-7: grp[(tuple(r['beta']) if isinstance(r['beta'],list) else (r['beta'],r['beta']),r['rp'],round(r['ra'],3))].append(r)
for k in sorted(grp,key=lambda k:(k[1],k[2],k[0])):
    rs=sorted(grp[k],key=lambda r:r['L']); b=rs[0]; X=np.array(b['X'])
    ch=slide(b['rp'],math.radians(b['ra']),beta=tuple(math.radians(x) for x in k[0]))
    dth=[math.degrees(wrap90(X[q,2]-REF[q,2])) for q in (14,11,10,4)]
    act=[]
    beta_opt=np.mean(dth)
    for (sq,a,cb,lo,hi) in ch.rows:
        d=X[sq]-REF[sq]; d=np.array([d[0],d[1],wrap90(d[2])]); t=a@d+cb*math.radians(beta_opt) if cb else a@d
        if a[2]==0 and (abs(t-lo)<2e-6 or abs(t-hi)<2e-6): act.append('%d%s'%(sq,'lo' if abs(t-lo)<2e-6 else 'hi'))
    nb=nearest_basin(X,b['L']) if (len(sys.argv)>2) else (0,'-')
    print('beta=%s rp=%.3f ra=%.1f  minL-U=%.4e  n_ok=%d  block dth=%s  pos-active=%s  start=%s  nearest=%s(%.3f)'%(
        k[0],k[1],k[2],b['L']-U,len(rs),' '.join('%.2f'%x for x in dth),','.join(act) or '-',b['start'][:24],nb[1],nb[0]))
