"""Small immutable-input replays and exact controls; no search or downloads."""
from pathlib import Path
from fractions import Fraction as F
from itertools import combinations
import hashlib, json, subprocess, sys, tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
out = {"scope": "finite exact controls; analytic proofs are separate"}
prov = json.loads((HERE / 'PROVENANCE.json').read_text())
for row in prov['copies']:
    assert hashlib.sha256((HERE / row['copy']).read_bytes()).hexdigest() == row['sha256']
out['input_copies_verified'] = len(prov['copies'])
for name in ('rig-eq-branches/check_closed.py', 'rig-cap/six_square_control.py',
             'eta-estimate/check_eta.py'):
    run = subprocess.run([sys.executable, str(HERE / 'inputs/a' / name)],
                         cwd=ROOT, capture_output=True, text=True, check=True)
    if name.startswith('eta-'):
        assert 'False' not in run.stdout
        assert 'violations: 0' in run.stdout
    else:
        expected = (HERE / 'inputs/a' / name.replace('.py','.out')).read_text()
        lines = expected.splitlines(keepends=True)
        assert [s.split()[0] for s in lines[-3:]] == ['real','user','sys']
        assert run.stdout == ''.join(lines[:-3])
    out[name] = run.stdout
out['decimal_control_note'] = ('check_closed uses old decimal E1 coordinates as exact '
    'rationals only for a finite diagnostic; this does not certify E1 geometry.')

# Preserve the B source unchanged, including its relative input/output paths.
with tempfile.TemporaryDirectory(prefix='master-capcut-replay-') as tmp:
    tmp = Path(tmp)
    src = tmp / 'teams/team-b/runs/replay/capcut'
    src.mkdir(parents=True)
    inp = tmp / 'teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'
    inp.parent.mkdir(parents=True)
    raw = (ROOT / 'research/master/spatial-structure-20260924/inputs/e1v.json').read_bytes()
    inp.write_bytes(raw)
    (src / 'calibrate_v1.py').write_bytes((HERE / 'inputs/b/calibrate_v1.py').read_bytes())
    run = subprocess.run([sys.executable, str(src / 'calibrate_v1.py')],
                         cwd=tmp, capture_output=True, text=True, check=True)
    cal = json.loads((src / 'CALIBRATION.json').read_text())
    expected_cal = json.loads((HERE / 'inputs/b/CALIBRATION.json').read_text())
    differences = [k for k in set(cal) | set(expected_cal) if cal.get(k) != expected_cal.get(k)]
    display = 'orientation_class_angles_deg_float_info_only'
    assert set(differences) <= {display}, differences
    out['B_display_only_difference'] = {k:{'producer':expected_cal[k],'replay':cal[k]}
                                      for k in differences}
    out['B_all_exact_fields_agree'] = True
    assert not cal['cocircular_polygons']
    out['B_calibration_unchanged'] = run.stdout
    adv = tmp / 'teams/team-b/runs/replay/capcut-adv'
    adv.mkdir()
    (adv/'adv_calibrate.py').write_bytes((HERE/'inputs/b-final/capcut-adv/adv_calibrate.py').read_bytes())
    run = subprocess.run([sys.executable,str(adv/'adv_calibrate.py')],
                         cwd=tmp,capture_output=True,text=True,check=True)
    adv_cal=json.loads((adv/'adv_calibration.json').read_text())
    assert adv_cal == json.loads((HERE/'inputs/b-final/capcut-adv/adv_calibration.json').read_text())
    assert adv_cal['triangles'] == sorted(sorted(t) for t in cal['triangles_ccw'])
    assert adv_cal['caps'] == cal['deleted_caps'] == []
    out['B_independent_calibration_replay']='Exact output agrees with frozen audit; both triangle sets agree'

data = json.loads(raw)
frames = [(F(s['cos']), F(s['sin'])) for s in data['squares']]
points = [(F(s['x']), F(s['y'])) for s in data['squares']]
cross = lambda u, v: u[0]*v[1]-u[1]*v[0]
sub = lambda u, v: (u[0]-v[0],u[1]-v[1])
dot = lambda u, v: u[0]*v[0]+u[1]*v[1]
orient = lambda a,b,c: cross(sub(b,a),sub(c,a))
tris = cal['triangles_ccw']
def tri_sep(a,b):
    for t,s in ((a,b),(b,a)):
        for i,j in zip(t,t[1:]+t[:1]):
            if all(orient(points[i],points[j],points[k]) <= 0 for k in s):
                return True
    return False
assert all(tri_sep(a,b) for a,b in combinations(tris,2))
cyc=cal['boundary_centres_ccw']
assert all(orient(points[i],points[j],p)>=0
           for i,j in zip(cyc,cyc[1:]+cyc[:1]) for p in points)
def large_angle(i,j):
    # cos^2(distance modulo pi/2) <= (2+sqrt(2))/4, exactly.
    r=max(dot(frames[i],frames[j])**2,cross(frames[i],frames[j])**2)
    assert F(1,2)<=r<=1
    return (4*r-2)**2 <= 2
large=[t for t in tris if any(large_angle(i,j) for i,j in combinations(t,2))]
out['E1V_new_angle_control']={'qualifying_triangles':large,'count':len(large),
    'conditional_new_E_bound':f'E > {F(len(large),52)}',
    'not_a_global_exclusion':True}

def vertices(p,fr):
    c,s=fr
    return [(p[0]+(i*c-j*s)/2,p[1]+(i*s+j*c)/2)
            for i,j in ((1,1),(-1,1),(-1,-1),(1,-1))]
def packing(ps,frs):
    vv=[vertices(p,fr) for p,fr in zip(ps,frs)]
    for i,j in combinations(range(len(ps)),2):
        good=False
        for c,s in (frs[i],frs[j]):
            for n in ((c,s),(-s,c)):
                a=[dot(v,n) for v in vv[i]];b=[dot(v,n) for v in vv[j]]
                good |= max(a)<=min(b) or max(b)<=min(a)
        assert good, (i,j)
    return vv
ps=[(F(0),F(0)),(F(1),F(-1,2)),(F(-1,2),F(1)),(F(-1),F(-1))]
vv=packing(ps,[(F(1),F(0))]*4)
assert all(0<=z+F(3,2)<=3 for v in vv for p in v for z in p)
assert abs(orient(*ps[:3]))/2 == F(3,8)
# Origin is strictly in triangle (1,2,3); pr is a supporting edge.
assert all(orient(ps[i],ps[j],ps[0])>0 for i,j in ((1,2),(2,3),(3,1)))
assert all(orient(ps[1],ps[2],p)>=0 for p in ps)
out['parallel_cap_control']={'area':'3/8','actual_cap':'1/8',
    'old_strip_cap':'0','interior_apex':True,'container_side':3}
checks=[]
for t in (F(1,10),F(1,100),F(1,1000),F(1,10000)):
    c=(1-t*t)/(1+t*t);s=2*t/(1+t*t);x=(2-t)/(2*(1-t*t));v=F(3,4)
    assert c*c+s*s==1 and F(19,20)<=x<1
    assert x*c+v*s==(1+c+s)/2
    packing([(F(0),F(0)),(x,-v),(-v,x)],[(F(1),F(0)),(c,-s),(c,s)])
    area=(x*x-v*v)/2;cap=(1-x+v)**2/2;defect=(1-x)*(x-v)
    assert 0<area<F(1,2) and 1<=x*x+v*v<2 and 2*(x+v)**2>2
    assert F(1,2)-area-cap==defect>0
    checks.append({'t':str(t),'x':str(x),'defect':str(defect)})
out['mixed_exact_controls']=checks
assert F(707,1000)**2<F(1,2)
assert F(653,500)**2<F(1707,1000)
assert 4*F(1153,1000)**2-1>F(27,13)**2
out['angle_constants_exact']=True
V=F(11689,2500)
assert 2*(V-1)**2 < F(26,5)**2 < 31
assert F(99,140)**2 > F(1,2)
assert F(99,140)+F(13,55)<F(189,200)
assert 256*(1-F(189,200)**2) == F(4*4279,625) > F(26,5)**2
out['strip_constants_exact']=True
out['overall']='PASS; no assertion of continuum proof by sampling'
(HERE/'REPLAY.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if '/' not in k},indent=2))
