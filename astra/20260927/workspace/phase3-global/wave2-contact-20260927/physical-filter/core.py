"""Exact physical-wrench outer cover and Farkas checker; stdlib only."""
if not __debug__:
    raise SystemExit('Use normal Python; inherited interval validation requires assertions.')
from pathlib import Path
from fractions import Fraction as F
import importlib.util,json,hashlib,time
P=Path(__file__).resolve().parent
FREEZE=json.loads((P/'FREEZE.json').read_text())
for item in FREEZE['sources'].values():
    if hashlib.sha256(Path(item['path']).read_bytes()).hexdigest()!=item['sha256']:
        raise ValueError('Changed frozen source '+item['path'])
if hashlib.sha256((P/'vendor/wave1_checker.py').read_bytes()).hexdigest()!=FREEZE['sources']['wave1_checker']['sha256']:
    raise ValueError('Changed copied interval geometry')
spec=importlib.util.spec_from_file_location('frozen_interval_geometry',P/'vendor/wave1_checker.py')
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
I,trig,dot=old.I,old.trig,old.dot

def binding(box):
    return {'family_sha256':FREEZE['sources']['family']['sha256'],
            'box_sha256':hashlib.sha256(json.dumps(box,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
            'theorem_sha256':FREEZE['sources']['physical_theorem']['sha256'],
            'core_sha256':hashlib.sha256((P/'core.py').read_bytes()).hexdigest()}

def load():
    raw=(P/'FAMILY.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=FREEZE['sources']['family']['sha256']:raise ValueError('Changed local family')
    f=json.loads(raw);boxes=f['boxes']
    expected=FREEZE['primary_ids']+FREEZE['control_ids']
    if [b['id'] for b in boxes]!=expected:raise ValueError('family order/coverage mismatch')
    return boxes

def prepare(box):
    start=time.process_time();base,rows=old.geom(box);old_time=time.process_time()-start
    start=time.process_time();poses=[]
    for q in box['sq']:
        c,s=trig(I(*q['t']));u,v=(c,s),(-s,c)
        vertices=[tuple((a*u[j]+b*v[j])*F(1,2) for j in (0,1)) for a,b in [(1,1),(-1,1),(-1,-1),(1,-1)]]
        poses.append(((I(*q['x']),I(*q['y'])),(u,v,(-c,-s),(s,-c)),vertices))
    kept=[];removed=[]
    for desc,gradient in rows:
        if desc[0]=='wall':kept.append((desc,gradient));continue
        _,a,b,edge,k=desc;ca,_,va=poses[a];cb,faces,_=poses[b]
        r=tuple(ca[h]-cb[h]+va[k][h] for h in (0,1))
        failures=[(j,dot(n,r)) for j,n in enumerate(faces) if dot(n,r).lo>F(1,2)]
        if failures:
            j,val=failures[0];removed.append({'row':desc,'B_face':j,'projection':val.arr(),'strict_lower_excess':str(val.lo-F(1,2))})
        else:kept.append((desc,gradient))
    if sum(d[0]=='wall' for d,_ in rows)!=sum(d[0]=='wall' for d,_ in kept):raise ValueError('wall lost')
    return {'base':base,'old_union':rows,'physical':kept,'removed':removed,
            'geometry_cpu_s':old_time,'filter_cpu_s':time.process_time()-start}

def verify(model,box,certificate):
    stage=certificate.get('stage')
    if stage not in ('old_union','physical'):return False,{'reason':'bad stage'}
    if certificate.get('id')!=box['id'] or certificate.get('binding')!=binding(box):return False,{'reason':'box/source binding mismatch'}
    kind=certificate.get('kind')
    if kind=='OPEN':return True,{'reason':'no exclusion claimed'}
    if kind=='EMPTY':return model['base']['kind']=='EMPTY',{'reason':'recomputed interval infeasibility'}
    if kind!='NO_MINIMIZER_CONE':return False,{'reason':'bad certificate kind'}
    if model['base']['kind']=='EMPTY':return False,{'reason':'mislabelled empty box'}
    try:v=[F(x) for x in certificate['v']]
    except Exception:return False,{'reason':'nonrational vector'}
    if len(v)!=3*len(box['sq'])+1 or v[-1]!=-1:return False,{'reason':'dimension or L normalization'}
    bounds=[];row_bounds=[]
    for desc,g in model[stage]:
        z=sum((coeff*v[j] for j,coeff in g.items()),I(0))
        if z.lo<0:return False,{'reason':'negative wrench dot lower bound','row':desc,'bound':z.arr()}
        bounds.append(z.lo);row_bounds.append({'row':desc,'dot':z.arr()})
    return True,{'reason':'eL outside nonnegative physical-wrench outer cone','rows':len(bounds),
                 'minimum_dot_lower':str(min(bounds)) if bounds else None,'zero_dot_rows':sum(x==0 for x in bounds),
                 'strict_dot_rows':sum(x>0 for x in bounds),'direct_descent_claimed':False,'dot_bounds':row_bounds}
