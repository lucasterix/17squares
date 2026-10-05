"""Positive Box-/Kontraktorkontrolle und unabhängige Verwerfkontrollen."""
import copy,hashlib,json,os,subprocess,time
from pathlib import Path
from fractions import Fraction as F
from poly_core import Jet,walls,combination,aggregate_combination
from verify_poly_chart import verify
from poly_refine import down,up

def main():
    p=Path('data/aggregate_control_B0_n8.json');d=json.loads(p.read_text());assert d['nodes']['r']['kind']=='closed' and not d['nodes']['r']['steps'];tasks=[]
    # Der genaue ursprüngliche Zeilenbestand wird durch den Replay gewonnen:
    # ein offenes Kontrollblatt dient ausschließlich dem Rückruf, kein Ausschluss.
    q=copy.deepcopy(d);q['nodes']['r']={'kind':'open'};q['closed_leaves']=0;q['open_leaves']=1;q['chart_closed']=False;tmp=Path('data/chart_refine_rows_control.json');tmp.write_text(json.dumps(q));verify(tmp,on_open=lambda name,rows,used,c,r,pairs:tasks.append((rows,c,r)))
    rows,c,r=tasks[0];original=d['nodes']['r']['weights'];T=F(d['T']);found=None
    for k in range(len(r)):
        if k%3==2:continue
        for ri,row in enumerate(rows):
            aa=row.a.get(k,F(0))
            if aa<=0 or ri>=16*d['n']:continue
            ww=[F(0)]*len(rows);ww[ri]=1/aa;zero=[F(0)]*len(rows)
            b0=combination(rows,ww,r,(k,-1));b1=combination(rows,zero,r,(k,1));lo=max(c[k]-r[k],c[k]-b0);hi=min(c[k]+r[k],c[k]+b1)
            if lo<=hi and hi-lo<F(9,10)*2*r[k]:found=(k,ww,zero,b0,b1,lo,hi);break
        if found:break
    assert found;k,w0,w1,b0,b1,lo,hi=found;lo=max(c[k]-r[k],down(lo));hi=min(c[k]+r[k],up(hi));cc=list(c);rr=list(r);cc[k]=(lo+hi)/2;rr[k]=(hi-lo)/2
    split_axis=None;leaf_bounds=None
    for axis in range(len(r)):
        if not rr[axis]:continue
        bs=[]
        for side in [-1,1]:
            nc=list(cc);nr=list(rr);nr[axis]/=2;nc[axis]+=side*nr[axis];local=[Jet(j.original,nc,nr) for j in rows];bs.append(aggregate_combination(local,list(map(F,original)),nr))
        if max(bs)<0:split_axis=axis;leaf_bounds=bs;break
    assert split_axis is not None
    control=copy.deepcopy(d);control['nodes']={'r':dict(kind='coordinate_contract',axis=k,bound_method='separate_taylor_v1',weights=[list(map(str,w0)),list(map(str,w1))],upper=list(map(str,[b0,b1])),new_bounds=list(map(str,[lo,hi])),child='r.k'),'r.k':dict(kind='pose_box_split',axis=split_axis,cut=str(cc[split_axis]),children=['r.k.b0','r.k.b1'])}
    for j,b in enumerate(leaf_bounds):control['nodes']['r.k.b'+str(j)]=dict(kind='local_closed',bound_method='aggregate_monomials_v1',weights=original,upper=str(b))
    control.update(closed_leaves=2,open_leaves=0,chart_closed=True,full_test_node_closed=False);base=Path('data/chart_refine_semantics_control.json');base.write_text(json.dumps(control,indent=2));verify(base)
    result=[]
    for case in ['valid','false_contract','false_cut','missing_child','unknown_method']:
        z=copy.deepcopy(control)
        if case=='false_contract':z['nodes']['r']['new_bounds'][0]=str(F(z['nodes']['r']['new_bounds'][0])+F(1,10))
        elif case=='false_cut':z['nodes']['r.k']['cut']='99999'
        elif case=='missing_child':z['nodes']['r.k']['children']=z['nodes']['r.k']['children'][:1]
        elif case=='unknown_method':z['nodes']['r.k.b0']['bound_method']='unproved_method'
        target=base if case=='valid' else Path('data/chart_refine_control_'+case+'.json');target.write_text(json.dumps(z,indent=2));rec={'case':case}
        for lang,cmd in [('python',[os.environ['PY'],'tools/verify_poly_chart.py']),('js',['node','tools/verify_poly_chart.js'])]:
            pr=subprocess.run(cmd+[str(target)],capture_output=True,text=True);rec[lang]={'exit_code':pr.returncode,'passed_expected':(pr.returncode==0)==(case=='valid')};Path('logs/chart_refine_control_'+case+'_'+lang+'.log').write_text(pr.stdout+pr.stderr)
        assert all(rec[lang]['passed_expected'] for lang in ['python','js']);result.append(rec)
    out=dict(status='PASS_CHART_REFINE_CONTROLS',cases=result,certificate_sha256=hashlib.sha256(base.read_bytes()).hexdigest(),contract_axis=k,split_axis=split_axis,full_test_node_closed=False);Path('data/chart_refine_controls.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
if __name__=='__main__':main()
