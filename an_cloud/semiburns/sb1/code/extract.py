"""extract the best configuration of a run group into a verify_ub input JSON"""
import sys, json, math
run,rp,ra,b0,b1,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),sys.argv[6]
raf=float(sys.argv[7]) if len(sys.argv)>7 else None
best=None
for l in open('../runs/%s.jsonl'%run):
    r=json.loads(l); b=r['beta'] if isinstance(r['beta'],list) else [r['beta'],r['beta']]
    if abs(r['rp']-rp)<1e-9 and abs(r['ra']-ra)<1e-6 and abs(b[0]-b0)<1e-9 and abs(b[1]-b1)<1e-9 and r['ok'] and r['viol']<1e-7:
        if best is None or r['L']<best['L']: best=r
json.dump(dict(name='%s rp=%g ra=%g beta=[%g,%g]'%(run,rp,ra,b0,b1),X=best['X'],L=best['L'],kappa=2e-9,
   chart=dict(rp=rp,ra_deg=ra,raf_deg=raf,beta_deg=[b0,b1],s14=[-0.15,0.05],s4=[-0.26,0.05],s16=[-0.08,0.05])),open(out,'w'))
print(out,'L-U=%.6e'%(best['L']-4.675530093604551),best['start'])
