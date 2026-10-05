"""NUMERISCH: neue bewiesene Innenwand-Zeilen am vorhandenen Dualsupport."""
import os,sys,json,pickle,time,math
from pathlib import Path
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
T=4675530093604551/10**15;site=999999999/10**9
STATES=['f10_c3_r.2.4.3_I0','f10_c3_r.1.5_PR9','f9_c4_r.0.5.3.1_PR7','f10_c3_r.0.5_I0','f10_c2_r.4.4.3_I0']
def q(alpha,D):return (1-math.sin(alpha)*(D-(math.cos(alpha)+math.sin(alpha))/2))/(2*math.cos(alpha))
def main():
    start=time.process_time();out=[]
    for index,stem in enumerate(STATES):
        st=pickle.load(open(S/'state'/(stem+'.pkl'),'rb'));cl=[st['classes'][ci] for ci in st['order']];anchors=sum(c['n'] for c in cl if c['name'].startswith(('corner','hug')))
        rec=dict(index=index,source=stem,old_gap=float(st['vertex']['M']-cl[0]['n']),anchors=anchors,whole_test_node_closed=False)
        if anchors!=4:rec.update(status='NOT_APPLICABLE_ANCHOR_COUNT');out.append(rec);continue
        mass=0.;interior=0.;resources={D:0. for D in [1.2,1.25]};byclass={}
        for mu,(ci,p,b) in zip(st['vertex']['mu'],st['placements']):
            if mu<=1e-12 or cl[ci]['name'].startswith(('corner','hug')):continue
            x,y,theta=p;depth=[y,T-x,T-y,x];n=sum(v<.96-1e-8 for v in depth);v=float(mu)*n;mass+=v;byclass[cl[ci]['name']]=byclass.get(cl[ci]['name'],0.)+v
            if cl[ci]['name'].startswith('int'):interior+=v
            for D in resources:resources[D]+=float(mu)*2*q(abs(theta),D)*sum(v<D-1e-8 for v in depth)
        m=sum(c['n'] for c in cl if c['name']=='mid');rec.update(status='FINITE_SUPPORT_PRICE_ONLY',shallow_mass=mass,shallow_budget=8,shallow_price=mass-8,interior_shallow_mass=interior,interior_shallow_budget=8-m,interior_shallow_price=interior-(8-m),classes=byclass,resource_rows=[dict(D=D,mass=mass,budget=4*(T-2*site),price=mass-4*(T-2*site)) for D,mass in resources.items()]);out.append(rec);print(json.dumps(rec),flush=True)
    d=dict(type='widened_wall_capacity_finite_support_price_v1',evidence='NUMERISCH',tests=out,cpu=time.process_time()-start,whole_test_nodes_closed=0)
    (S/'data/wall_inner_price.json').write_text(json.dumps(d,indent=2));print('RESULT '+json.dumps(d),flush=True)
if __name__=='__main__':main()
