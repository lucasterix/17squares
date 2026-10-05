"""Exakte Bernstein-Überdeckung zweier Neigungen für besetzte Eckflügel."""
import argparse,json,time
from pathlib import Path
from fractions import Fraction as F
from math import comb
from poly_core import add,scale,constant as C,variable as V,mul

THI=F(20711,50000);D=F(4,5)
def polys(sa,sb,r):
    a,b=V(0),V(1);aa,bb=mul(a,a),mul(b,b);da,db=add(C(1),aa),add(C(1),bb)
    ca,cb=add(C(1),scale(aa,-1)),add(C(1),scale(bb,-1));xa,xb=scale(a,2),scale(b,2)
    abs_a,abs_b=scale(xa,sa),scale(xb,sb);oa,ob=add(ca,abs_a),add(cb,abs_b)
    dot=add(mul(ca,cb),mul(xa,xb));cross=add(mul(xa,cb),scale(mul(ca,xb),-1));dadb=mul(da,db)
    rb=add(scale(da,r),scale(oa,F(-1,2)));gaps=[add(scale(da,D),scale(oa,F(-1,2))),add(scale(db,D),scale(ob,F(-1,2)))]
    result=[]
    for owner,sgn,cos,sin in [(0,sa,ca,abs_a),(1,sb,cb,abs_b)]:
        for typ in range(2):
            nx,ny=(cos,sin) if typ==0 else (sin,cos)
            nypositive=(sgn>0) if typ==0 else (sgn<0);gindex=0 if nypositive else 1
            fx=mul(db,db) if owner==0 else dadb
            fy=mul(db,db) if owner==0 and gindex==0 else (mul(da,da) if owner==1 and gindex==1 else dadb)
            projection=add(mul(mul(nx,rb),fx),mul(mul(ny,gaps[gindex]),fy))
            result.append([add(projection,scale(mul(add(dadb,dot,scale(cross,s)),dadb),F(-1,2))) for s in [-1,1]])
    return result

def bernstein_upper(p,bounds):
    degrees=[max((dict(k).get(i,0) for k in p),default=0) for i in range(2)];coeff={}
    for key,v in p.items():
        powers=dict(key);n,m=powers.get(0,0),powers.get(1,0);a,b=bounds[0][0],bounds[1][0];wa,wb=bounds[0][1]-a,bounds[1][1]-b
        for i in range(n+1):
            for j in range(m+1):coeff[i,j]=coeff.get((i,j),F(0))+v*comb(n,i)*a**(n-i)*wa**i*comb(m,j)*b**(m-j)*wb**j
    vals=[]
    for i in range(degrees[0]+1):
        for j in range(degrees[1]+1):vals.append(sum((v*F(comb(i,k),comb(degrees[0],k))*F(comb(j,l),comb(degrees[1],l)) for (k,l),v in coeff.items() if k<=i and l<=j),F(0)))
    return max(vals)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--lo',default='0');ap.add_argument('--hi',default=str(THI));ap.add_argument('--radius',default='1499/1000');ap.add_argument('--tag',default='corner_band_0');ap.add_argument('--max-nodes',type=int,default=100000);ap.add_argument('--max-depth',type=int,default=30);a=ap.parse_args();lo,hi,r=map(F,[a.lo,a.hi,a.radius]);assert 0<=lo<hi<=THI and r>=D
    nodes={};roots=[];counter=closed=opened=0;start=time.process_time()
    for sa in [-1,1]:
        for sb in [-1,1]:
            p=polys(sa,sb,r);root='q'+str(len(roots));bounds=[[-THI,F(0)] if sa<0 else [F(0),THI],[-hi,-lo] if sb<0 else [lo,hi]];roots.append(dict(id=root,sa=sa,sb=sb,bounds=[[str(v) for v in b] for b in bounds]))
            def visit(name,bounds):
                nonlocal counter,closed,opened
                counter+=1;upper=[]
                for rows in p:
                    vals=[bernstein_upper(row,bounds) for row in rows];k=min(range(2),key=lambda k:vals[k]);upper.append(dict(sign=[-1,1][k],upper=str(vals[k])))
                if all(F(u['upper'])<0 for u in upper):nodes[name]=dict(kind='closed',upper=upper);closed+=1;return
                if counter>a.max_nodes or name.count('.')>=a.max_depth:nodes[name]=dict(kind='open',upper=upper);opened+=1;return
                dim=max(range(2),key=lambda k:bounds[k][1]-bounds[k][0]);cut=sum(bounds[dim])/2
                left=[list(b) for b in bounds];right=[list(b) for b in bounds];left[dim][1]=cut;right[dim][0]=cut
                nodes[name]=dict(kind='split',dim=dim,cut=str(cut),children=[name+'.0',name+'.1']);visit(name+'.0',left);visit(name+'.1',right)
            visit(root,bounds)
    out=dict(type='occupied_corner_band_exclusion_v1',evidence='NUMERISCH; unabhängiger Bernstein-Replay erforderlich',lo=str(lo),hi=str(hi),corner_half_angle_bound=str(THI),D=str(D),radius=str(r),roots=roots,nodes=nodes,closed_leaves=closed,open_leaves=opened,full_band_excluded=not opened,cpu=time.process_time()-start)
    Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k not in ['roots','nodes']}))
if __name__=='__main__':main()
