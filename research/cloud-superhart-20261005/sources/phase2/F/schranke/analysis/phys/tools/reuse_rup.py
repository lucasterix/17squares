"""Nur logisch implizierte RUP-Klauseln aus einem partiellen LRAT.
RAT-Zeilen und davon abhängige Zeilen werden nicht übernommen.
Exakter Unit-Replay mit den originalen, unveränderten CNF-Klauseln.
"""
import argparse,json,time,collections
from pathlib import Path
from conditional_core_capacity import sha

def parse(line):
    t=line.split();i=int(t[0])
    if t[1]==b'd':return i,None,None
    v=list(map(int,t[1:]));z=v.index(0);assert v[-1]==0;return i,v[:z],v[z+1:-1]

def rup(clause,hints,db):
    vals={}
    for lit in clause:
        var=abs(lit);value=lit<0
        if var in vals and vals[var]!=value:return True
        vals[var]=value
    for i in hints:
        assert i in db;row=db[i];unset=[];satisfied=False
        for lit in row:
            v=vals.get(abs(lit))
            if v is None:unset.append(lit)
            elif v==(lit>0):satisfied=True;break
        assert not satisfied and len(unset)<=1,'hint is not unit/conflicting'
        if not unset:return True
        lit=unset[0];vals[abs(lit)]=lit>0
    return False

def main():
    p=argparse.ArgumentParser();p.add_argument('model');p.add_argument('proof');p.add_argument('--tag',required=True);p.add_argument('--retain',type=int,default=5000);p.add_argument('--max-literals',type=int,default=8);a=p.parse_args();start=time.process_time();model=json.load(open(a.model));base=Path(model['cnf']);assert sha(base)==model['cnf_sha256'];N=model['clauses'];V=model['variables'];valid=set();offsets={};chosen=collections.deque(maxlen=a.retain);rat=bad=total=0
    with open(a.proof,'rb') as f:
        while True:
            offset=f.tell();line=f.readline()
            if not line:break
            i,lits,hints=parse(line)
            if lits is None:continue
            total+=1;assert i>N and i not in offsets
            if not all(h>0 for h in hints):rat+=1;continue
            if not all(h<=N or h in valid for h in hints):bad+=1;continue
            assert all(0<abs(l)<=V for l in lits);valid.add(i);offsets[i]=offset
            if 1<=len(lits)<=a.max_literals:chosen.append(i)
    needed=set(chosen);originals=set();stack=list(chosen);records={}
    with open(a.proof,'rb') as f:
        while stack:
            i=stack.pop()
            if i in records:continue
            f.seek(offsets[i]);j,lits,hints=parse(f.readline());assert j==i;records[i]=dict(id=i,literals=lits,hints=hints)
            for h in hints:
                if h<=N:originals.add(h)
                elif h not in records:needed.add(h);stack.append(h)
    db={};original_rows=[];count=0
    with base.open('rb') as f:
        header=f.readline().split();assert header==[b'p',b'cnf',str(V).encode(),str(N).encode()]
        for line in f:
            if line.startswith(b'c') or not line.strip():continue
            count+=1
            if count in originals:
                literals=list(map(int,line.split()));assert literals[-1]==0;db[count]=literals[:-1];original_rows.append(dict(id=count,literals=literals[:-1]))
    assert count==N and len(original_rows)==len(originals)
    ordered=[records[i] for i in sorted(records)]
    for rec in ordered:
        assert all(0<h<rec['id'] for h in rec['hints']);assert rup(rec['literals'],rec['hints'],db);db[rec['id']]=rec['literals']
    out=dict(type='exact_rup_consequence_subset_v1',evidence='VERIFIZIERT-EXAKT: logische Folgerung aus der gespeicherten CNF; Basisgeometrie separat',base_model=a.model,base_model_sha256=sha(a.model),base_cnf=str(base),base_cnf_sha256=sha(base),base_variables=V,base_clauses=N,source_partial_lrat=a.proof,source_partial_lrat_sha256=sha(a.proof),original_clause_subset=original_rows,rup_steps=ordered,retained_ids=list(chosen),partial_proof_additions=total,rat_rejected=rat,dependent_rejected=bad,cpu=time.process_time()-start,whole_test_node_closed=False)
    Path('data',a.tag+'.json').write_text(json.dumps(out));print('RESULT '+json.dumps({k:v for k,v in out.items() if k not in ['original_clause_subset','rup_steps','retained_ids']}|dict(replayed_steps=len(ordered),originals=len(original_rows),retained=len(chosen))),flush=True)

if __name__=='__main__':main()
