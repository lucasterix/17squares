"""NUMERISCH: Bepreisung der geometrischen Kette mit echten Endpunkten."""
import argparse,json,pickle,time,math
from pathlib import Path
import numpy as np
T=4.675530093604551
def q(theta,D):
    a=abs(theta)%(math.pi/2);a=min(a,math.pi/2-a);h=(math.cos(a)+math.sin(a))/2
    return (1-math.sin(a)*(D-h))/(2*math.cos(a))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('state');ap.add_argument('--tag',required=True);a=ap.parse_args();start=time.process_time();st=pickle.load(open(a.state,'rb'));names=[x['name'] for x in st['classes']];assert sum(x['n'] for x in st['classes'] if x['name'].startswith('corner')) in [3,4]
    hug='hugL' if 'hugL' in names else ('hugR' if 'hugR' in names else None);missing=0 if hug=='hugL' else 1
    depths=[.8]*4
    if hug:depths[3 if hug=='hugL' else 1]=1.2
    prices=np.zeros(4);oldprices=np.zeros(4);masses=np.zeros(len(names))
    for mu,(ci,p,b) in zip(st['vertex']['mu'],st['placements']):
        if mu<=1e-9:continue
        name=names[ci];x,y,t=p;masses[ci]+=mu
        if name.startswith('mid'):
            wall=int(name[3:]);g=2*q(t,depths[wall]);prices[wall]+=mu*g;oldprices[wall]+=mu*g
        elif name.startswith('corner') or name==hug:
            k=int(name[6:]) if name.startswith('corner') else missing
            walls=[k,(k-1)%4]
            for wall in walls:
                # K=0 BL,1 BR,2 TR,3 TL; walls=bottom,right,top,left.
                end=([x,T-x,T-x,x][k] if wall%2==0 else [y,y,T-y,T-y][k])
                g=q(t,depths[wall]);prices[wall]+=mu*(end+g)
                hh=(math.cos(abs(t))+math.sin(abs(t)))/2
                oldprices[wall]+=mu*(hh+g)
    out=dict(type='physical_wall_chain_dual_price_v1',evidence='NUMERISCH',source=a.state,classes=names,masses=masses.tolist(),depths=depths,budget=T,endpoint_prices=prices.tolist(),endpoint_excess=(prices-T).tolist(),support_endpoint_prices=oldprices.tolist(),cpu=time.process_time()-start,whole_test_node_closed=False)
    Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
if __name__=='__main__':main()
