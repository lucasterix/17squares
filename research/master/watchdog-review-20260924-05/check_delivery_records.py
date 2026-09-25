"""Bounded record reconciliation; not a full si4 tree or GM-v2 replay."""
from fractions import Fraction as F
from pathlib import Path
import ast,json
HERE=Path(__file__).resolve().parent
RUNS=HERE/'inputs/teams/team-a/runs'


def atan_bounds(x,n=90):
    z=sum(((-1)**k*x**(2*k+1)/F(2*k+1)) for k in range(n))
    nxt=(-1)**n*x**(2*n+1)/F(2*n+1)
    return min(z,z+nxt),max(z,z+nxt)


def trig_bounds(x,cosine):
    term=F(1) if cosine else x
    total=term
    start=0 if cosine else 1
    for k in range(1,16):
        term=-term*x*x/((2*k+start-1)*(2*k+start))
        total+=term
    nxt=-term*x*x/((32+start-1)*(32+start))
    return min(total,total+nxt),max(total,total+nxt)


def main():
    folder=RUNS/'20260924-10/si4-verify'
    a={q['job']:q for q in map(json.loads,(folder/'kernels/kc/kc_out/si4/coupled.jsonl').read_text().splitlines())}
    b={}
    for item in json.loads((folder/'kB_verdicts_si4.json').read_text()).values():
        assert item['fail']==[]
        b.update(item['triple'])
    audit=json.loads((RUNS/'20260924-10/si4-closure-check/cc_verdicts.json').read_text())
    release={}
    for line in (folder/'RELEASE_SI4_FILES.txt').read_text().splitlines():
        fields=line.split()
        if len(fields)>=4 and fields[3]=='verified-triple':
            release[Path(fields[2]).name.removesuffix('.jsonl.gz')]=fields[0]
    assert len(a)==len(b)==len(release)==10 and set(a)==set(b)==set(release)==set(audit['jobs'])
    for key,x in a.items():
        y=b[key];z=audit['jobs'][key]
        assert x['verdict']==z['A']=='PASS' and y['complete'] and y['fdomain'] and y['checked']
        assert x['leaves']==y['leaves']==z['leaves']
        assert x['records']==y['boxes']==z['records']
        assert x['cert_sha256']==release[key]
    total=sum(x['leaves'] for x in a.values())
    assert total==audit['total_leaves']==15399321
    closure=json.loads((RUNS/'20260924-10/si4-closure-check/cc_closure.json').read_text())
    assert closure['r3_open_AND']=={'D':{},'C':{}}
    assert len(closure['cover_of_former_residual_D'])==7
    # Execute ONLY the two inspected arithmetic consumer functions, no I/O code.
    source=(RUNS/'20260924-11/global-map-v2/gm_check_v2.py').read_text()
    funcs=[x for x in ast.parse(source).body if isinstance(x,ast.FunctionDef)
           and x.name in ('fc1_rank_bound','fc1_rank_rejects')]
    assert len(funcs)==2
    env={};exec(compile(ast.Module(body=funcs,type_ignores=[]),'<pinned FC1 consumer>','exec'),env)
    widths=[F(1)]*14+[F(6,5),F(5,4),F(4,3)]
    expected=2+F(5,6)+F(4,5)+F(3,4)
    assert env['fc1_rank_bound'](widths)==expected
    assert env['fc1_rank_bound'](list(reversed(widths)))==expected
    assert not env['fc1_rank_rejects'](expected,widths)
    assert env['fc1_rank_rejects'](expected-F(1,10**30),widths)
    # Independent exact derivation/check of the erratum's endpoint bracket.
    L0=F(461300,99853);A1=F(2289,2000)
    assert L0<2+3/A1
    w3=3/(L0-2)
    lo1,hi1=atan_bounds(F(1,2));lo2,hi2=atan_bounds(F(1,3))
    plo,phi=4*(lo1+lo2),4*(hi1+hi2)
    def w_interval(deg):
        lo,hi=deg*plo/180,deg*phi/180
        return (trig_bounds(hi,True)[0]+trig_bounds(lo,False)[0],
                trig_bounds(lo,True)[1]+trig_bounds(hi,False)[1])
    assert w_interval(F(906,100))[1]<w3<w_interval(F(907,100))[0]
    output={'status':'BOUNDED_DELIVERY_RECORD_CHECK_PASS',
            'si4_jobs':10,'si4_reported_leaves_reconciled':total,
            'si4_old_wrong_total':15488548,'si4_former_sign_classes':7,
            'si4_full_certificate_bytes_read':False,'si4_full_tree_replayed':False,
            'si4_geometric_admission':False,'GM_fc1_consumer_selected_controls':'PASS',
            'GM_full_map_replayed':False,'GM_correct_L0_tilt3_bracket_degrees':['9.06','9.07'],
            'GM_endpoint_width':str(w3),'bounds_changed':False}
    (HERE/'DELIVERY_RECORD_CHECKS.json').write_text(json.dumps(output,indent=2)+'\n')
    print('DELIVERY RECORD PASS: si4 10 matching job records; corrected total 15399321; GM consumer and (9.06,9.07) bracket')


if __name__=='__main__':
    main()
