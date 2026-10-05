"""Endliche notwendige Posebedingungen als CNF; Geometrie weiterhin FLOAT.
Globale Quellzeilen werden rational nach außen gerundet, durch vollständige
Boolesche Addierer summiert und mit dem Budget verglichen. Keine Posefallliste.
"""
import argparse,json,time,math
from pathlib import Path
from fractions import Fraction as F
import numpy as np,highspy
from scipy.sparse import csc_array
from conditional_core_capacity import sha,bitmask

class Encoder:
    def __init__(self,path,variables):self.f=open(path,'w');self.variables=variables;self.clauses=0
    def new(self):self.variables+=1;return self.variables
    def clause(self,*ls):
        if None in ls:return
        ls=set(int(x) for x in ls if x!=0)
        if any(-x in ls for x in ls):return
        self.f.write(' '.join(map(str,sorted(ls,key=lambda x:(abs(x),x))))+' 0\n');self.clauses+=1
    @staticmethod
    def neg(x):return 0 if x is None else None if x==0 else -x
    def And(self,a,b):
        if a==0 or b==0:return 0
        if a is None:return b
        if b is None:return a
        if a==b:return a
        if a==-b:return 0
        z=self.new();self.clause(-z,a);self.clause(-z,b);self.clause(z,-a,-b);return z
    def Xor(self,a,b):
        if a==0:return b
        if b==0:return a
        if a is None:return self.neg(b)
        if b is None:return self.neg(a)
        if a==b:return 0
        if a==-b:return None
        z=self.new();self.clause(a,b,-z);self.clause(-a,-b,-z);self.clause(a,-b,z);self.clause(-a,b,z);return z
    def full(self,a,b,c):
        vals=[x for x in [a,b,c] if x is not None and x!=0];true=sum(x is None for x in [a,b,c])
        if len(vals)==0:return (None if true%2 else 0),(None if true>=2 else 0)
        if len(vals)==1:
            x=vals[0]
            return (x,0) if true==0 else (self.neg(x),x) if true==1 else (x,None)
        if len(vals)==2:
            x,y=vals
            return (self.Xor(x,y),self.And(x,y)) if true==0 else (self.neg(self.Xor(x,y)),self.neg(self.And(-x,-y)))
        s=self.Xor(self.Xor(a,b),c);t=self.new()
        for x,y in [(a,b),(a,c),(b,c)]:self.clause(self.neg(x),self.neg(y),t);self.clause(x,y,-t)
        return s,t
    def word(self,literals,weights):
        columns=[]
        for x,w in zip(literals,weights):
            j=0
            while w:
                if j==len(columns):columns.append([])
                if w&1:columns[j].append(x)
                w>>=1;j+=1
        j=0
        while j<len(columns):
            while len(columns[j])>2:
                a,b,c=[columns[j].pop() for _ in range(3)];s,t=self.full(a,b,c);columns[j].append(s)
                if j+1==len(columns):columns.append([])
                columns[j+1].append(t)
            j+=1
        result=[];carry=0
        for v in columns:
            v=v+[0]*(2-len(v));s,carry=self.full(v[0],v[1],carry);result.append(s)
        if carry!=0:result.append(carry)
        return result
    def compare(self,word,bound,exact=False):
        assert isinstance(bound,int)
        if bound<0:self.clause();return
        width=max(len(word),bound.bit_length());word=word+[0]*(width-len(word));equal=None
        for j in range(width-1,-1,-1):
            z=word[j];b=(bound>>j)&1
            if exact:self.clause(z if b else self.neg(z));continue
            if not b:self.clause(self.neg(equal),self.neg(z))
            equal=self.And(equal,z if b else self.neg(z))
    def sum(self,literals,weights,bound,exact=False):self.compare(self.word(literals,weights),int(bound),exact)

def main():
    p=argparse.ArgumentParser();p.add_argument('blocks');p.add_argument('--domains',required=True);p.add_argument('--graph',required=True);p.add_argument('--tag',required=True);p.add_argument('--scale',type=int,default=100000);p.add_argument('--count-only',action='store_true');p.add_argument('--charge',action='append',default=[]);a=p.parse_args();start=time.process_time();r=json.load(open(a.blocks));assert r['complete_edge_cover'] and sha(r['blocks_file'])==r['blocks_sha256'];q=np.load(r['blocks_file']);tree=q['tree'];live=q['live_variables'];pairs=q['block_pairs'];d=json.load(open(a.domains));poses=np.asarray(d['pose_classes']);K=len(poses);G=np.load(a.graph)['graph'];oldG=np.load(r['source_graph'])['graph'];assert np.all(oldG<=G) and G.shape==(K,K);domsource=json.load(open(r['source_domains']));assert domsource['pose_classes']==d['pose_classes'] and domsource['class_counts']==d['class_counts']
    h=highspy.Highs();h.setOptionValue('output_flag',False);h.setOptionValue('threads',1);h.readModel(r['source_model']);lp=h.getLp();assert lp.num_col_==K and lp.col_names_==['p'+str(i) for i in range(K)];inactive=set(np.flatnonzero(np.asarray(lp.col_upper_)<.5).tolist())|set(d['empty_indices']);active=np.ones(K,bool);active[list(inactive)]=False
    path=Path('state',a.tag+'.cnf');body=path.with_suffix('.cnf.body');e=Encoder(body,K);col=np.empty(len(tree),np.int32)
    for i,(lo,hi,left,right) in enumerate(tree):col[i]=int(live[lo])+1 if left<0 else e.new()
    for v in inactive:e.clause(-(v+1))
    for i,(lo,hi,left,right) in enumerate(tree):
        if left>=0:e.clause(-int(col[left]),int(col[i]));e.clause(-int(col[right]),int(col[i]));e.clause(-int(col[i]),int(col[left]),int(col[right]))
    for i,j in pairs:e.clause(-int(col[i]),-int(col[j]))
    newi,newj=np.nonzero(np.triu((G!=0)&(oldG==0),1));extra_edges=0
    for i,j in zip(newi,newj):
        if active[i] and active[j]:e.clause(-int(i+1),-int(j+1));extra_edges+=1
    m=lp.a_matrix_;A=csc_array((m.value_,m.index_,m.start_),shape=(lp.num_row_,K)).tocsr();lower=lp.row_lower_;upper=lp.row_upper_;adj=[bitmask(row) for row in G];countrows=chargerows=redundant=0;source_rows=[]
    def inequality(indices,values,bound):
        nonlocal chargerows
        target=F.from_float(float(bound));weights=[];literals=[]
        for j,v in zip(indices,values):
            if not active[j] or v==0:continue
            v=F.from_float(float(v))
            if v<0:target-=v;literals.append(-int(j+1));v=-v
            else:literals.append(int(j+1))
            weights.append((v*a.scale).numerator//(v*a.scale).denominator)
        target*=a.scale;limit=-((-target.numerator)//target.denominator);e.sum(literals,weights,limit);chargerows+=1
    for row in range(lp.num_row_):
        begin,end=A.indptr[row:row+2];ids=A.indices[begin:end];vals=A.data[begin:end];valid=active[ids];ids=ids[valid];vals=vals[valid];lo,hi=lower[row],upper[row]
        allones=np.all(vals==1)
        if allones and lo==hi and math.isfinite(hi) and hi==int(hi):e.sum((ids+1).tolist(),[1]*len(ids),int(hi),True);countrows+=1
        elif allones and lo==-highspy.kHighsInf and math.isfinite(hi) and hi==int(hi):
            mask=sum(1<<int(j) for j in ids)
            if hi==1 and all((mask^(1<<int(j)))&~adj[j]==0 for j in ids):redundant+=1;continue
            e.sum((ids+1).tolist(),[1]*len(ids),int(hi));countrows+=1
        elif not a.count_only:
            if math.isfinite(hi):inequality(ids,vals,hi)
            if math.isfinite(lo):inequality(ids,-vals,-lo)
        source_rows.append(dict(row=row,columns=len(ids),integer_cardinality=bool(allones)))
    addedcharges=[]
    for file in a.charge:
        f=json.load(open(file));assert not f['domain_pieces'] and f['original_class_profile']==d['class_counts'];gam=f['original_class_minima'];lookup={tuple(v['pose']):v['minimum'] for v in f['pose_minima']};ids=np.flatnonzero(active);values=np.asarray([max(0.,lookup[tuple(poses[j])]-gam[poses[j,0]]) for j in ids]);budget=f['cost']-sum(n*g for n,g in zip(d['class_counts'],gam))+f['cost']*1e-5;inequality(ids,values,budget);addedcharges.append(dict(path=file,sha256=sha(file),budget=budget))
    e.f.close()
    with path.open('wb') as final,body.open('rb') as src:
        final.write(('p cnf '+str(e.variables)+' '+str(e.clauses)+'\n').encode())
        while chunk:=src.read(8*1024*1024):final.write(chunk)
    body.unlink();out=dict(type='necessary_pose_sat_model_v1',evidence='NUMERISCH: Geometrie und Quell-Ladungszeilen FLOAT; CNF-Schaltungen mit rationaler Rundung nach außen',source_block_report=a.blocks,source_block_report_sha256=sha(a.blocks),source_domains=a.domains,source_domains_sha256=sha(a.domains),source_graph=a.graph,source_graph_sha256=sha(a.graph),source_model=r['source_model'],source_model_sha256=sha(r['source_model']),pose_variables=K,active_pose_variables=int(active.sum()),inactive_indices=sorted(inactive),variables=e.variables,clauses=e.clauses,full_graph_blocks=len(pairs),extra_graph_edges=extra_edges,count_rows=countrows,charge_rows=chargerows,skipped_graph_implied_cliques=redundant,scale=a.scale,count_only=a.count_only,added_charge_fields=addedcharges,cnf=str(path),cnf_sha256=sha(path),cnf_bytes=path.stat().st_size,cpu=time.process_time()-start,whole_test_node_closed=False);Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps({k:v for k,v in out.items() if k!='inactive_indices'}),flush=True)

if __name__=='__main__':main()
