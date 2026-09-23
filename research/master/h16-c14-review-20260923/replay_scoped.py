"""Fresh exact replay of the scoped H16 and C14 results; no resume or network.

Do not use -O: the frozen C14 kernel contains mathematical assertions.
"""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent

def need(ok, message):
    if not ok:
        raise ValueError(message)

def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    out = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(out)
    return out

def main():
    need(__debug__, 'Assertions are mandatory for the frozen C14 kernel.')
    cross = module('h16_cross', HERE/'inputs/h16/cross/own_r3_cover.py')
    ok, why, cover = cross.certify(cross.V, cross.W0, cross.H0)
    need(ok, why)
    need(len(cover.cells)==88 and cover.poly_checks==352, 'Unexpected H16 proof domain')
    ov = module('o20', HERE/'inputs/c14/orbit20/o20_verify.py')
    certs = sorted((HERE/'inputs/c14/orbit20/certs_point').glob('*.json'))
    need(len(certs)==12, 'Expected 12 point certificates')
    records=[]
    for path in certs:
        c=json.loads(path.read_text())
        need(c.get('si',20)==20 and c.get('holes',[[1,1],[2,2]])==[[1,1],[2,2]], 'Wrong structure')
        need(len(c['cells'])==len(c['box'])==len(c['signs'])==2, 'Wrong instance dimension')
        need(c['cells'] in [['0101','0101'],['0202','0202']], 'Wrong cells')
        need(c['strong'] in [['aa'],['wl']], 'Unreviewed strengthening')
        for a,b in c['box']:
            need(ov.MMIN<=ov.Q(a)==ov.Q(b)<=ov.MMAX, 'Not a point tilt in range')
        stats=ov.verify_record([[1,1],[2,2]],c['cells'],c['signs'],c['box'],c['strong'],c['tree'])
        rows=set()
        def visit(t):
            for name,_ in t.get('f',[]): rows.add(name)
            for key in ('lo','hi'):
                if key in t: visit(t[key])
            for sub in t.get('c',{}).values():visit(sub)
        visit(c['tree'])
        need(not any(x.startswith('ta:') for x in rows), 'Unreviewed S2 row')
        aa=sorted(x for x in rows if x.startswith('aa:'))
        need(all(x.startswith('aa:12:21:') for x in aa), 'Unexpected aa pair')
        records.append({'certificate':path.name,'cells':c['cells'],'signs':c['signs'],
                        'box':c['box'],'strong':c['strong'],'leaves':stats['leaves'],
                        'minimum_normalized_margin':str(stats['minmarg']),
                        'aa_rows':aa})
    cmd=[sys.executable,str(HERE/'inputs/c14/orbit20/o20_controls.py'),
         str(HERE/'inputs/c14/orbit20/witness_in'),str(HERE/'inputs/c14/orbit20/certs_point/pt_0101_pp_aa.json')]
    result=subprocess.run(cmd,capture_output=True,text=True)
    need(result.returncode==0 and result.stdout.count('WITNESS OK')==8 and
         'negative controls rejected: [True, True, True]' in result.stdout and
         result.stdout.rstrip().endswith('O20 CONTROLS PASS'),'C14 controls failed')
    report={'status':'SCOPED_REPLAY_PASS','h16':{'cells':88,'quartic_checks':352},
            'c14':{'certificates':records,'total_leaves':sum(x['leaves'] for x in records),
                   'original_witnesses_confirmed_and_killed':8,'mutations_rejected':3},
            'scope':'No full C14 angle coverage is claimed; point certificates allow all centre variables.'}
    (HERE/'results/scoped_replay.json').write_text(json.dumps(report,indent=2)+'\n')
    print('SCOPED REPLAY PASS:',len(records),'C14 point certificates;',report['c14']['total_leaves'],'leaves; H16 88 cells / 352 quartics.')

if __name__=='__main__':
    main()
