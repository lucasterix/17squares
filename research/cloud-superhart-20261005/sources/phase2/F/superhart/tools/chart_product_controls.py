"""Positive und beschädigte unabhängige Rezept-/Zeugen-Replays."""
import copy,json,subprocess,time,os,sys
from pathlib import Path
from fractions import Fraction as F
from poly_core import local_jets,box_product_jet,aggregate_combination
from verify_poly_chart import verify
def main():
    order2='--order2' in sys.argv;prefix='product2' if order2 else 'product';start=time.process_time();source=Path('data/aggregate_control_B0_n8.json');d=json.loads(source.read_text());old=d['nodes']['r'];assert old['kind']=='closed' and not old['steps'];w=list(map(F,old['weights']));openchart=copy.deepcopy(d);openchart['nodes']['r']=dict(kind='open');openchart.update(closed_leaves=0,open_leaves=1,chart_closed=False);temp=Path('data/'+prefix+'_control_open_source.json');temp.write_text(json.dumps(openchart));tasks=[];verify(temp,on_open=lambda name,rows,used,c,r,pairs:tasks.append((rows,c,r)));rows,c,r=tasks[0];local=local_jets(rows,c,r);recipe=dict(row=0,factors=[[2,1],[5,-1]],normalized=True) if order2 else [0,2,1];extra=box_product_jet(recipe,local,c,r)
    for power in range(8,50):
        eta=F(1,2**power);ww=w+[eta];b=aggregate_combination(local+[extra],ww,r)
        if b<0:break
    assert b<0;d['nodes']['r']=dict(kind='local_product_closed',bound_method='aggregate_monomials_v1',products=[recipe],weights=list(map(str,ww)),upper=str(b));p=Path('data/'+prefix+'_semantics_control.json');p.write_text(json.dumps(d,indent=2));positive=verify(p);js=subprocess.run(['node','tools/verify_poly_chart.js',str(p)],capture_output=True,text=True);assert js.returncode==0,js.stderr;j=json.loads(js.stdout);assert positive['certificate_sha256']==j['certificate_sha256'];negative=[]
    for label in ['invalid_row','invalid_axis','invalid_sign','missing_weight','wrong_upper']+(['invalid_factor_count','invalid_normalization'] if order2 else []):
        bad=copy.deepcopy(d);node=bad['nodes']['r']
        if label=='invalid_row':
            if order2:node['products'][0]['row']=len(local)
            else:node['products'][0][0]=len(local)
        if label=='invalid_axis':
            if order2:node['products'][0]['factors'][0][0]=len(c)
            else:node['products'][0][1]=len(c)
        if label=='invalid_sign':
            if order2:node['products'][0]['factors'][0][1]=0
            else:node['products'][0][2]=0
        if label=='missing_weight':node['weights'].pop()
        if label=='wrong_upper':node['upper']='-999999'
        if label=='invalid_factor_count':node['products'][0]['factors'].append([8,1])
        if label=='invalid_normalization':node['products'][0]['normalized']='true'
        q=Path('data/'+prefix+'_control_'+label+'.json');q.write_text(json.dumps(bad));pyreject=False
        try:verify(q)
        except AssertionError:pyreject=True
        js=subprocess.run(['node','tools/verify_poly_chart.js',str(q)],capture_output=True,text=True);assert pyreject and js.returncode!=0;negative.append(dict(case=label,python_rejected=True,js_rejected=True))
    out=dict(status='PASS_EXACT_PRODUCT_SEMANTICS_CONTROLS',positive=positive,negative=negative,cpu=time.process_time()-start,whole_test_node_closed=False);Path('data/'+prefix+'_semantics_controls.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
if __name__=='__main__':main()
