"""NUMERISCH: vollständige Lage-LPs für einzelne unabhängige Neigungsvektoren.

Keine globale Winkelüberdeckung. Dient zur Diagnose offener Unterpackungen.
"""
import argparse,itertools,json,time
from fractions import Fraction as Q
from pathlib import Path
import numpy as np,highspy
from poly_core import Jet,walls,pair_rows
from axis_pair_normalform import T,sha
def main():
    ap=argparse.ArgumentParser();ap.add_argument('seed');ap.add_argument('--tag',required=True);ap.add_argument('--samples',type=int,default=80);ap.add_argument('--budget',type=float,default=80);a=ap.parse_args();start=time.process_time();d=json.loads(Path(a.seed).read_text());n=d['n'];c0=list(map(Q,d['center']));r0=list(map(Q,d['radii']));angles=[i for i in range(2,3*n,3) if r0[i]];rng=np.random.default_rng(171104);checks=[];found=None
    samples=[[Q(0)]*len(angles)]+list(itertools.product([-1,1],repeat=len(angles)))+[[Q(int(x),1024) for x in rng.integers(-1024,1025,len(angles))] for k in range(a.samples)]
    for k,signs in enumerate(samples):
        if time.process_time()-start>a.budget:break
        c=c0[:];r=r0[:]
        for i,s in zip(angles,signs):c[i]+=Q(s)*r[i];r[i]=Q(0)
        wall=[Jet(p,c,r) for i in range(n) for p in walls(i,T)];pairs=[]
        for rec in d['selected_pairs']:
            i,j=rec['pair'];choices=[]
            for o in rec['allowed']:
                jets=[Jet(p,c,r) for p in pair_rows(i,j,o)]
                if all(p.upper(r)>=0 for p in jets):choices.append((o,jets))
            pairs.append((i,j,choices))
        tested=0
        for choice in itertools.product(*[p[2] for p in pairs]):
            if time.process_time()-start>a.budget:break
            rows=wall+[row for o,jets in choice for row in jets];h=highspy.Highs();h.setOptionValue('threads',1);h.setOptionValue('output_flag',False);h.setOptionValue('solver','simplex');m=3*n
            h.addCols(m,np.zeros(m),-np.array(list(map(float,r))),np.array(list(map(float,r))),0,np.zeros(m+1,dtype=np.int32),np.zeros(0,dtype=np.int32),np.zeros(0))
            for row in rows:
                assert row.error(r)==0
                ids=np.array(list(row.a),dtype=np.int32);vs=np.array([float(row.a[i]) for i in ids]);h.addRow(-float(row.c),highspy.kHighsInf,len(ids),ids,vs)
            h.run();tested+=1
            if h.getModelStatus()==highspy.HighsModelStatus.kOptimal:
                z=h.getSolution().col_value;pose=[float(c[i])+z[i] for i in range(m)];found=dict(sample=k,signs=list(map(str,signs)),angles=[str(c[i]) for i in range(2,m,3)],poses=np.array(pose).reshape(n,3).tolist(),choices=[dict(pair=[i,j],option=ch[0]) for (i,j,opts),ch in zip(pairs,choice)]);break
        checks.append(dict(sample=k,location_lps=tested));print(json.dumps(checks[-1]),flush=True)
        if found:break
    out=dict(evidence='NUMERISCH',source=a.seed,source_sha256=sha(a.seed),samples=len(checks),location_lps=sum(x['location_lps'] for x in checks),found=found,cpu=time.process_time()-start,whole_angle_domain_closed=False,whole_test_node_closed=False)
    Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2)+'\n');print('RESULT '+json.dumps(out),flush=True)
if __name__=='__main__':main()
