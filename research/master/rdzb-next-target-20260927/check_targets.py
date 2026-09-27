"""Bounded metadata and conditional arithmetic only; no geometry/archive replay."""
from pathlib import Path
from fractions import Fraction as F
import hashlib,json,re,resource,subprocess
resource.setrlimit(resource.RLIMIT_CPU,(10,11))
root=Path(__file__).resolve().parents[3]
rows=[
 ('jobs','1822393ebf0bd9fa5365e570bb87e5dd5a0d91fb','teams/team-a/runs/20260923-04/xaudit-rd-zone-2/jobs_P2.txt','7e1ab53de1669f2eb906dcf60d7629d72020d331e5faeeeaec6e9514d97ed295'),
 ('spec','1822393ebf0bd9fa5365e570bb87e5dd5a0d91fb','teams/team-a/runs/20260923-03/rd-zone-2/r04/spec_ZB.json','8030db1ba65e079927eca7f166ba8409374fa4770b083426043ffe434d7dee9b'),
 ('dependencies','f9b8e19719a855a7e1ca627dd58aebbb8deb9841','teams/team-a/runs/20260924-06/zb-consolidate/ZB_DEPENDENCIES.md','61d1d7e722ff5361392dff43b12068b9e624c08bce3c69ef117a90a5dd91cb86'),
 ('run_log','f9b8e19719a855a7e1ca627dd58aebbb8deb9841','teams/team-a/runs/20260923-04/xaudit-rd-zone-2/run_P2.log','4e350bd597fbbcfd4beadf057c04ba3ed2ab0e8d91f336ea05d6f2e7013469f9')]
data={}
for name,commit,path,sha in rows:
 b=subprocess.check_output(['git','show',commit+':'+path],cwd=root);assert hashlib.sha256(b).hexdigest()==sha;data[name]=b.decode()
spec=json.loads(data['spec'])['orthants']
# Read the published table as cost/threshold metadata, not as admitted inequalities.
wb=data['dependencies'].split('WB (`3b9cc85e`), 18 bins, covering [0,20]:')[1].split('WB totals:')[0]
counts={}
for a,b,th,p,c in re.findall(r'\| \[([\d.]+),([\d.]+)\] \| ([\d/]+) \| (\d+) / (\d+) \|',wb):
 counts[(F(a),F(b),F(th))]=int(c)
assert len(counts)==18
jobs=[]
for line in data['jobs'].splitlines():
 x=line.split()
 if x and 'WB_95x8_10.json' in x[0]:
  assert len(x)==5
  a,b,theta=map(F,x[1:4]);jobs.append((a,b,theta,x[4],counts[a,b,theta]))
assert len(jobs)==18
remaining=[x for x in jobs if x[0]>=F(19,2)]
small=remaining[:2];large=remaining[:8]
assert [(a,b,t) for a,b,t,_,_ in small]==[(F(19,2),F(39,4),F(869,1000)),(F(39,4),F(99,10),F(853,1000))]
assert large[0][0]==F(19,2) and large[-1][1]==12
assert all(large[i][1]==large[i+1][0] for i in range(7))
assert min(x[2] for x in large)==F(333,500)
# All bins remain hypothetical here. WB95's base integral447/500 is admitted.
b0=F(53,500); b99=F(147,1000)
assert b99+8*b0==F(199,200)<1
assert 3*b99+5*b0==F(971,1000)<1
assert F(167,500)+6*b0==F(97,100)<1
for i in (39,40,41):
 x=spec[i];assert x['weight']=='WB' and max(map(F,x['gen']))==F(99,10)
assert spec[41]['gen']==['99/10'] and spec[41]['tail']=='19/2'
assert spec[34]['gen']==['12']+['19/2']*6 and spec[34]['tail']=='1/64rad'
# Negative controls for the proposed threshold budget, NOT geometric counterexamples.
assert 9*b99==F(1323,1000)>1
assert 2*F(131,1000)+7*b0==F(251,250)>1
# General conditional integer cut, j=0 because9.9<12.5:
# 106*min(k,9)+41*min(r,9)>=1000, r=#{tilts>9.5}.
min_r={}
for k in range(18):
 valid=[r for r in range(k+1) if 106*min(k,9)+41*min(r,9)>=1000]
 min_r[str(k)]=min(valid) if valid else None
assert all(min_r[str(k)] is None for k in range(7))
assert min_r['7']==7 and min_r['8']==4 and all(min_r[str(k)]==2 for k in range(9,18))
# Historical cumulative logs can include resumed work. These are estimates only.
assert '[9,19/2] 447/500 (863s elapsed)' in data['run_log']
assert '[19/2,39/4] 869/1000 (944s elapsed)' in data['run_log']
assert '[39/4,99/10] 853/1000 (1000s elapsed)' in data['run_log']
assert '[21/2,11] 149/200 (1151s elapsed)' in data['run_log']
assert '[23/2,12] 333/500 (21s elapsed)' in data['run_log']
def target(js):return [{'a':str(a),'b':str(b),'theta':str(t),'original_output':fn,'reported_leaves':c} for a,b,t,fn,c in js]
print(json.dumps({'status':'PASS_CONDITIONAL_METADATA_ONLY','geometry_calls':0,'archives_read':0,
 'sources':[dict(name=n,commit=c,path=p,sha256=h) for n,c,p,h in rows],
 'small_target':{'new_bins':target(small),'fresh_roots_if_run':1024,'reported_leaves':sum(x[4] for x in small),'historical_elapsed_increment_seconds':1000-863,'conditional_profile_indices':[39,40,41],'any_k_one_outlier_deficit':'199/200','conditional_minimum_r':min_r},
 'larger_comparator':{'new_bins':target(large),'fresh_roots_if_run':4096,'reported_leaves':sum(x[4] for x in large),'historical_elapsed_increment_seconds':1151-863+21,'conditional_profile_index':34,'k_at_most7_one_outlier_deficit':'97/100'},
 'nonexclusion_controls':{'all_nine_at_9_9_deficit':'1323/1000','two_at_9_75_plus_seven_at_9_5_deficit':'251/250'},
 'new_admitted_packing_exclusion':False,'numerical_authorization':'NONE; separate explicit P8 required; no automatic continuation'},indent=2))
