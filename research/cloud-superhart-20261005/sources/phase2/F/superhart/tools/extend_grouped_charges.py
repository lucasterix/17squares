"""Bestehende Float-Ladungszeilen, konservativ gerundet, nach Kosten gruppiert.
Schaltungs-/Gruppierungssemantik exakt; geometrische Quellen NUMERISCH.
"""
import argparse,json,time,math,collections
from fractions import Fraction as F
from pathlib import Path
import numpy as np,highspy
from scipy.sparse import csc_array
from pose_sat_encode import Encoder
from conditional_core_capacity import sha

def grouped_sum(e,groups,counts,limit):
    bits=[];costs=[]
    for (ci,cost),ids in sorted(groups.items()):
        word=e.word([i+1 for i in ids],[1]*len(ids));cap=counts[ci];e.compare(word,cap)
        # Wegen der Klassenzählung kann diese Gruppe höchstens cap Quadrate
        # enthalten. Die Vergleichszeilen beweisen auch direkt die Nullbits.
        width=cap.bit_length()
        for bit in word[width:]:e.clause(e.neg(bit))
        for j,bit in enumerate(word[:width]):
            if bit!=0:bits.append(bit);costs.append(cost*(1<<j))
    e.sum(bits,costs,limit)

def main():
    p=argparse.ArgumentParser();p.add_argument('base');p.add_argument('--tag',required=True);p.add_argument('--scale',type=int,default=1000);a=p.parse_args();start=time.process_time();b=json.load(open(a.base));assert sha(b['cnf'])==b['cnf_sha256'] and b['whole_test_node_closed'] is False;d=json.load(open(b['source_domains']));ci=np.asarray(d['pose_classes'])[:,0];K=len(ci);active=np.ones(K,bool);active[b['inactive_indices']]=False;counts=d['class_counts'];h=highspy.Highs();h.setOptionValue('threads',1);h.setOptionValue('output_flag',False);h.readModel(b['source_model']);lp=h.getLp();m=lp.a_matrix_;A=csc_array((m.value_,m.index_,m.start_),shape=(lp.num_row_,K)).tocsr();body=Path('state',a.tag+'_extension.body');e=Encoder(body,b['variables']);rows=[]
    for row in range(lp.num_row_):
        s,t=A.indptr[row:row+2];indices=A.indices[s:t];data=A.data[s:t]
        if np.all(data==1):continue
        for sign,bound in [(1,lp.row_upper_[row]),(-1,-lp.row_lower_[row])]:
            if not math.isfinite(bound):continue
            vals=[F(0)]*K
            for j,v in zip(indices,data):vals[j]=sign*F.from_float(float(v))
            gamma=[min(vals[j] for j in range(K) if active[j] and ci[j]==k) for k in range(len(counts))];tolerance=F(1,100000)*max(F(1),abs(F.from_float(float(bound))));target=F.from_float(float(bound))+tolerance-sum(n*g for n,g in zip(counts,gamma));limit=-(-(target*a.scale).numerator//(target*a.scale).denominator);groups=collections.defaultdict(list);forced=[];positive=0
            for j in range(K):
                if not active[j]:continue
                value=vals[j]-gamma[ci[j]];assert value>=0;scaled=value*a.scale;cost=scaled.numerator//scaled.denominator
                if cost>limit:forced.append(j);e.clause(-(j+1))
                elif cost>0:groups[int(ci[j]),cost].append(j);positive+=1
            variables_before=e.variables;clauses_before=e.clauses;grouped_sum(e,groups,counts,limit);rec=dict(source_row=row,sign=sign,source_bound=str(F.from_float(float(bound))),tolerance=str(tolerance),class_minima=[str(g) for g in gamma],target=str(target),integer_limit=limit,positive_literals=positive,forced_false=forced,groups=[dict(class_index=k,weight=w,indices=ids) for (k,w),ids in sorted(groups.items())],new_variables=e.variables-variables_before,new_clauses=e.clauses-clauses_before);rows.append(rec);print('ROW '+json.dumps({k:v for k,v in rec.items() if k not in ['groups','forced_false','class_minima']}|dict(groups=len(groups),forced=len(forced))),flush=True)
    e.f.close();path=Path('state',a.tag+'.cnf');total=b['clauses']+e.clauses
    with open(b['cnf'],'rb') as src,path.open('wb') as dest:
        src.readline();dest.write((f'p cnf {e.variables:12d} {total:12d}\n').encode())
        while chunk:=src.read(8*1024*1024):dest.write(chunk)
        with body.open('rb') as ext:
            while chunk:=ext.read(8*1024*1024):dest.write(chunk)
    out=dict(b,type='necessary_pose_grouped_charge_extension_v1',evidence='NUMERISCH: geometrische Float-Quellzeilen; rationale Rundung und Gruppenschaltungen',grouped_charge_base=a.base,grouped_charge_base_sha256=sha(a.base),grouped_charge_extension_body=str(body),grouped_charge_extension_body_sha256=sha(body),grouped_charge_scale=a.scale,grouped_charge_rows=rows,variables=e.variables,clauses=total,cnf=str(path),cnf_sha256=sha(path),cpu=time.process_time()-start,whole_test_node_closed=False);Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps({k:v for k,v in out.items() if k not in ['inactive_indices','grouped_charge_rows']}|dict(grouped_rows=len(rows),new_variables=e.variables-b['variables'],new_clauses=e.clauses)),flush=True)

if __name__=='__main__':main()
