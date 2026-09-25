#!/usr/bin/env python3
"""Bounded N=3 interface controls and first-root replay, NOT SI4 admission.

Imports unchanged pinned verifier copies. No network and no team worktree.
45-second whole-script elapsed cap; only one released root is replayed.
"""
from pathlib import Path
from fractions import Fraction as F
from itertools import permutations
import gzip,hashlib,importlib.util,io,json,signal,time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
OUT={'status':'RUNNING','scope':'N=3 decoupled slot controls and first root only','full_job':False,'full_SI4_admission':False}
start=time.monotonic();cpu=time.process_time()
class Cap(Exception):pass
def alarm(*args):raise Cap('45-second whole-script elapsed cap')
signal.signal(signal.SIGALRM,alarm);signal.alarm(45)
def require(x,m):
    if not x:raise ArithmeticError(m)
def mod(name,file):
    spec=importlib.util.spec_from_file_location(name,HERE/'inputs'/file)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def reorder(seq,perm):
    out=[None]*3
    for i,j in enumerate(perm):out[j]=seq[i]
    return out
def var(j,perm):return 2*perm[j//2]+j%2
def rename(name,perm):
    p=name.split(':')
    if p[0] in ['pk','tc']:p[1]=str(perm[int(p[1])])
    elif p[0]=='tt':
        i,j=map(int,p[1:3]);ii,jj=perm[i],perm[j];sg=1 if ii<jj else -1
        p[1:3]=map(str,sorted((ii,jj)))
        if len(p)==4:
            o,k,g=int(p[3][0]),p[3][1],int(p[3][2:])
            p[3]=f'{perm[o]}{k}{sg*g:+d}'
    else:raise ArithmeticError('unsupported row kind')
    return ':'.join(p)
def rows(inst):
    ds=[f'tt:{i}:{j}' for i in range(3) for j in range(i+1,3)]
    keys=inst.st.cores if hasattr(inst.st,'cores') else inst.st['cores']
    for i in range(3):
        ds.extend(f'tc:{i}:{k}' for k in keys)
        for side in 'LRBT':
            endpoint=inst.end(i,side) if hasattr(inst,'end') else inst.valid_end(i,side)
            if endpoint is not None:ds.append(f'pk:{i}:{side}')
    return ds
try:
    OUT['phase']='bind selected source bytes'
    folder=ROOT/'.git/master-cache/si4-20260925/members/teams/team-a/runs/20260924-06/c14r3-moving/work4/certs'
    job='mtriples_04_0e111e11-0e111e22-0e111e22_ppp'
    raw=(folder/(job+'.jsonl.gz')).read_bytes()
    digest=hashlib.sha256(raw).hexdigest()
    require(digest=='259dfb56000810830ab23e78418f72769c9cde097b2460b12abeaf5eb7aff197','wrong certificate bytes')
    with gzip.GzipFile(fileobj=io.BytesIO(raw)) as fh:line=fh.readline()
    rec=json.loads(line);(HERE/'inputs/first-root.json').write_bytes(line)
    summary=(folder/'mtriples_summary.json').read_bytes()
    require(hashlib.sha256(summary).hexdigest()=='5926d2f03d5f15f1cef2787f90cbc974d6e3b73de5772cbc76436a0605543d21','wrong summary bytes')
    js=next(x for x in json.loads(summary) if x['job']==job)
    (HERE/'inputs/job.json').write_text(json.dumps(js,indent=2)+'\n')
    OUT.update(job=job,certificate_sha256=digest,first_line_sha256=hashlib.sha256(line).hexdigest(),first_box=rec['box'],reported_total_roots=js['boxes'],reported_total_leaves=js['farkas_leaves'])
    A=mod('slot_xa','xa_lib.py');B=mod('slot_b','c14x_verify.py')
    OUT['phase']='selected moving-pattern index comparison'
    ka=A.moving_patterns()[js['si']];kb=B.moving_patterns()[js['si']]
    require(ka==kb,'selected index differs');OUT['selected_pattern_key']=ka
    sa=A.pattern_struct(ka);sb=B.pattern_structure(kb)
    regs=[tuple(r) for r in js['regions']];box=rec['box'];signs=js['signs']
    OUT['phase']='slot covariance'
    OUT['covariance']={}
    for name,M,st in [('A',A,sa),('B',B,sb)]:
        one=M.Inst(st,regs,box,signs)
        require(one.N==3 and len(one.lo)==6,'not three decoupled slots')
        require(not one.empty,'first root unexpectedly empty')
        ds=rows(one);nrows=noptions=0
        for perm in permutations(range(3)):
            two=M.Inst(st,reorder(regs,perm),reorder(box,perm),reorder(signs,perm))
            require(all(two.lo[var(j,perm)]==one.lo[j] and two.hi[var(j,perm)]==one.hi[j] for j in range(6)),'bounds do not permute')
            for dn in ds:
                opts=one.options(dn);opts2=two.options(rename(dn,perm))
                wanted={tuple(sorted(rename(r,perm) for r in rs)) for rs in opts.values()}
                got={tuple(sorted(rs)) for rs in opts2.values()}
                require(wanted==got,'incomplete renamed options');noptions+=len(opts)
                for rs in opts.values():
                    for row in rs:
                        c,h=one.row(row);c2,h2=two.row(rename(row,perm))
                        require({var(j,perm):v for j,v in c.items()}==c2 and h==h2,'row covariance fails '+row)
                        nrows+=1
            # Space splits also travel with the original square's coordinate.
            for j in range(6):
                mid=(one.lo[j]+one.hi[j])/2
                for side in ['lo','hi']:
                    kw='splits' if name=='A' else 'zsplits'
                    u=M.Inst(st,regs,box,signs,**{kw:((j,mid,side),)})
                    v=M.Inst(st,reorder(regs,perm),reorder(box,perm),reorder(signs,perm),**{kw:((var(j,perm),mid,side),)})
                    require(all(u.lo[k]==v.lo[var(k,perm)] and u.hi[k]==v.hi[var(k,perm)] for k in range(6)),'split does not commute')
        OUT['covariance'][name]={'permutations':6,'row_checks':nrows,'option_checks':noptions,'spatial_split_checks':72}
    OUT['phase']='first geometric root, kernel A'
    stats={'leaves':0,'splits':0,'minmarg':None};OUT['A_first_root']=stats
    A.check_tree(A.Inst(sa,regs,box,signs),rec['tree'],frozenset(),stats)
    OUT['A_first_root_complete']=True
    OUT['phase']='first geometric root, kernel B'
    stats={'leaves':0,'minmarg':F(10**9),'boxes':0};OUT['B_first_root']=stats
    B.check_tree(B.Inst(sb,regs,box,signs),rec['tree'],set(),stats)
    OUT['B_first_root_complete']=True
    require(OUT['A_first_root']['leaves']==OUT['B_first_root']['leaves'],'leaf counts differ')
    OUT['status']='PASS_SCOPED_CONTROLS_AND_FIRST_ROOT'
except Cap as e:OUT['status']='INCOMPLETE_CAP';OUT['reason']=str(e)
except Exception as e:OUT['status']='FAILED';OUT['reason']=repr(e);raise
finally:
    signal.alarm(0);OUT['elapsed_seconds']=round(time.monotonic()-start,3);OUT['cpu_seconds']=round(time.process_time()-cpu,3)
    (HERE/'SLOT_CHECKS.json').write_text(json.dumps(OUT,default=str,indent=2)+'\n')
    print(json.dumps(OUT,default=str,indent=2))
