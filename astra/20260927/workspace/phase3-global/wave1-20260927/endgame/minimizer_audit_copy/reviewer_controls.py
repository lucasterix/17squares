"""Independent rational dual-number derivative and admission controls."""
from fractions import Fraction as F
from pathlib import Path
import checker as c
import json,copy,time
P=Path(__file__).resolve().parent
class D:
 def __init__(self,x,d=0):self.x=F(x);self.d=F(d)
 def __add__(a,b):
  b=cast(b);return D(a.x+b.x,a.d+b.d)
 __radd__=__add__
 def __neg__(a):return D(-a.x,-a.d)
 def __sub__(a,b):return a+-cast(b)
 def __rsub__(a,b):return cast(b)+-a
 def __mul__(a,b):
  b=cast(b);return D(a.x*b.x,a.d*b.x+a.x*b.d)
 __rmul__=__mul__
 def __truediv__(a,b):
  b=cast(b);return D(a.x/b.x,(a.d*b.x-a.x*b.d)/(b.x*b.x))
def cast(x):return x if isinstance(x,D) else D(x)
def dualrows(point,v,desc):
 n=len(point['sq']);poses=[]
 for i,sq in enumerate(point['sq']):
  x=D(sq['x'],v[3*i]);y=D(sq['y'],v[3*i+1]);t=F(sq['t']);T=D(t,(1+t*t)*v[3*i+2]/2)
  co=(1-T*T)/(1+T*T);sn=2*T/(1+T*T)
  axes=((co,sn),(-sn,co),(-co,-sn),(sn,-co))
  verts=[(co*a-sn*b,sn*a+co*b) for a,b in [(F(1,2),F(1,2)),(-F(1,2),F(1,2)),(-F(1,2),-F(1,2)),(F(1,2),-F(1,2))]]
  poses.append(((x,y),axes,verts))
 if desc[0]=='wall':
  _,i,k,ax,right=desc;z=poses[i][0][ax]+poses[i][2][k][ax];g=D(point['L'],v[-1])-z if right else z
 else:
  _,a,b,edge,k=desc;pa=poses[a];pb=poses[b];normal=pb[1][edge]
  r=[pa[0][i]-pb[0][i]+pa[2][k][i] for i in range(2)];g=normal[0]*r[0]+normal[1]*r[1]-F(1,2)
 return g.d

def main():
 start=time.process_time();adchecks=0;control=[]
 for tc in [F(-1),F(-1,3),F(0),F(1,3),F(1)]:
  co=(1-tc*tc)/(1+tc*tc);sn=2*tc/(1+tc*tc)
  width=F(1,1000);tlo=max(-1,tc-width);thi=min(1,tc+width)
  box={'L':['5','5'],'sq':[{'x':['1999/1000','2001/1000'],'y':['1999/1000','2001/1000'],'t':[str(tlo),str(thi)]},{'x':[str(2+co-width),str(2+co+width)],'y':[str(2+sn-width),str(2+sn+width)],'t':[str(tlo),str(thi)]}]}
  base,rows=c.geom(box);assert base['kind']=='OPEN' and rows
  v=[F((-1)**i*(i+1),7) for i in range(6)]+[F(-1)]
  for bit in range(8):
   point={'L':F(5),'sq':[{key:F(sq[key][(bit>>j)&1]) for j,key in enumerate(('x','y','t'))} for sq in box['sq']]}
   for desc,grad in rows:
    z=dualrows(point,v,desc);pred=sum((g*v[i] for i,g in grad.items()),c.I(0));assert pred.lo<=z<=pred.hi,(desc,z,pred.arr());adchecks+=1
  control.append({'angle_t':str(tc),'protected_rows':len(rows),'AD_corners':8,'all_derivatives_enclosed':True})
 # Actual angle chart edges may be crossed by a geometrically valid descent.
 for t in ('-1','1'):
  box={'L':['2','2'],'sq':[{'x':['1','1'],'y':['1','1'],'t':[t,t]}]}
  ok,detail=c.verify(box,{'kind':'NO_MINIMIZER','v':['0','0','1','-1']});assert ok
  control.append({'angle_chart_edge':t,'accepted_free_geometric_descent':ok,'rows':detail['rows']})
 fam=json.loads((P/'FAMILY.json').read_text());certs=[json.loads(s) for s in (P/'certificates.jsonl').read_text().splitlines()];boxes={b['id']:b for b in fam['boxes']}
 cert=next(x for x in certs if x['kind']=='NO_MINIMIZER' and len(boxes[x['id']]['sq'])<17);box=boxes[cert['id']];neg=[]
 mutations=[('Ldot_zero',lambda z:z['v'].__setitem__(-1,'0')),('all_pose_velocities_zero',lambda z:z.update(v=['0']*(len(z['v'])-1)+['-1'])),('short_direction',lambda z:z['v'].pop()),('nonrational',lambda z:z['v'].__setitem__(0,'NaN')),('wrong_kind',lambda z:z.update(kind='UNSAT'))]
 for name,fn in mutations:
  z=copy.deepcopy(cert);fn(z);ok,detail=c.verify(box,z);assert not ok,name;neg.append({'name':name,'rejected':True,'detail':detail})
 bad=copy.deepcopy(box);bad['sq'][0]['x']=['2','1']
 try:c.verify(bad,cert)
 except (AssertionError,ValueError):neg.append({'name':'inverted_interval','rejected':True})
 else:raise AssertionError('inverted accepted')
 bad=copy.deepcopy(box);bad['sq'][0]['t']=['1','2']
 try:c.verify(bad,cert)
 except (AssertionError,ValueError):neg.append({'name':'t_outside_chart','rejected':True})
 else:raise AssertionError('outoft accepted')
 result={'status':'PASS_REVIEWER_AD_AND_CONTROLS','AD_directional_derivative_checks':adchecks,'controls':control,'malformed_or_false_certificates':neg,'cpu_s':time.process_time()-start,'scope':'independent rational AD on checker-protected rows; analytic review covers completeness; no independent full geometric checker'}
 (P/'REVIEWER_CONTROLS.json').write_text(json.dumps(result,indent=2));print(json.dumps({k:result[k] for k in ['status','AD_directional_derivative_checks','cpu_s']}))
if __name__=='__main__':main()
