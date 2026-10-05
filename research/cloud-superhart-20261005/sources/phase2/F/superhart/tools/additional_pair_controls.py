"""Kontrolle der vollständigen Ergänzung bisher ausgelassener geometrischer Paare."""
import copy,json,os,subprocess,hashlib,itertools
from pathlib import Path
from fractions import Fraction as F
from verify_poly_chart import verify
from poly_core import Jet,aggregate_combination,pair_rows

def main():
    p=Path('data/aggregate_control_B0_n8.json');d=json.loads(p.read_text());q=copy.deepcopy(d);original=d['nodes']['r'];assert original['kind']=='closed' and not original['steps'];q['nodes']['r']={'kind':'open'};q.update(closed_leaves=0,open_leaves=1,chart_closed=False);tmp=Path('data/additional_pair_rows_control.json');tmp.write_text(json.dumps(q));tasks=[];verify(tmp,on_open=lambda name,rows,used,c,r,pairs:tasks.append((rows,c,r,pairs)))
    rows,c,r,pairs=tasks[0];key=next(k for k in itertools.combinations(range(d['n']),2) if k not in pairs);control=copy.deepcopy(d);children=['r.a'+str(o) for o in range(8)];control['nodes']={'r':dict(kind='additional_pair_split',pair=list(key),options=list(range(8)),children=children)}
    for o,child in enumerate(children):
        extra=[Jet(p,c,r) for p in pair_rows(*key,o)];weights=original['weights']+['0']*4;b=aggregate_combination(rows+extra,list(map(F,weights)),r);assert b<0;control['nodes'][child]=dict(kind='local_closed',bound_method='aggregate_monomials_v1',weights=weights,upper=str(b))
    control.update(closed_leaves=8,open_leaves=0,chart_closed=True,full_test_node_closed=False);base=Path('data/additional_pair_semantics_control.json');base.write_text(json.dumps(control,indent=2));result=[]
    for case in ['valid','missing_option','invalid_pair','existing_pair','wrong_weight_count']:
        z=copy.deepcopy(control)
        if case=='missing_option':z['nodes']['r']['options']=z['nodes']['r']['options'][:-1];z['nodes']['r']['children']=z['nodes']['r']['children'][:-1]
        elif case=='invalid_pair':z['nodes']['r']['pair']=[0,d['n']]
        elif case=='existing_pair':z['nodes']['r']['pair']=list(next(iter(pairs)))
        elif case=='wrong_weight_count':z['nodes']['r.a0']['weights']=z['nodes']['r.a0']['weights'][:-1]
        target=base if case=='valid' else Path('data/additional_pair_control_'+case+'.json');target.write_text(json.dumps(z,indent=2));rec={'case':case}
        for lang,cmd in [('python',[os.environ['PY'],'tools/verify_poly_chart.py']),('js',['node','tools/verify_poly_chart.js'])]:
            pr=subprocess.run(cmd+[str(target)],capture_output=True,text=True);rec[lang]={'exit_code':pr.returncode,'passed_expected':(pr.returncode==0)==(case=='valid')};Path('logs/additional_pair_control_'+case+'_'+lang+'.log').write_text(pr.stdout+pr.stderr)
        assert all(rec[lang]['passed_expected'] for lang in ['python','js']);result.append(rec)
    out=dict(status='PASS_ADDITIONAL_PAIR_CONTROLS',cases=result,pair=list(key),certificate_sha256=hashlib.sha256(base.read_bytes()).hexdigest(),full_test_node_closed=False);Path('data/additional_pair_controls.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
if __name__=='__main__':main()
