"""Soundness controls for the new complete-root replay adapter.

Small real root partitions avoid re-running the expensive geometry decks.
Every corrupted certificate must be rejected by both independent replays.
"""
import copy
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

S = Path(os.environ['S'])
sys.path[:0] = [str(S/'code'), str(S/'tools')]
import tbnb_certify as tc
from verify_geometric_subtree import verify


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    outdir = Path('data/root_replay_controls')
    outdir.mkdir(exist_ok=True)
    source = Path('data/focus_sources/root_f10_c4_r.0.json')
    classes = json.loads(source.read_text())['cases'][0]
    base = dict(type='tied_partial_subtree_v1', fam='f10_c4', root='r',
                original_node_id='r.0', original_source_snapshot=str(source),
                original_source_sha256=sha(source), original_source_kind='root_case',
                original_root_case_index=0,
                nodes={'r':dict(id='r', classes=classes, status='pending')},
                whole_original_node_closed=False)
    records = []

    def check(name, tree, expected):
        p = outdir/(name+'.json')
        p.write_text(json.dumps(tree, indent=2)+'\n')
        try:
            verify(p)
            py = True
            detail = None
        except (AssertionError, KeyError, ValueError, IndexError) as e:
            py = False
            detail = type(e).__name__+': '+str(e)
        log = Path('logs/root_control_'+name+'_js.log')
        with log.open('w') as f:
            q = subprocess.run(['/opt/homebrew/bin/node',
                                'tools/verify_geometric_subtree.js',str(p)],
                               stdout=f, stderr=subprocess.STDOUT)
        js = q.returncode == 0
        assert py == js == expected, (name, py, js, expected, detail, str(log))
        records.append(dict(name=name, expected_acceptance=expected,
                            python_accepted=py, js_accepted=js,
                            certificate=str(p), sha256=sha(p), python_rejection=detail,
                            js_log=str(log)))

    check('root_pending', base, True)
    for dim, cut in [('q', None), ('a','6/5'), ('x','2'), ('y','2'), ('t',1200)]:
        d = copy.deepcopy(base)
        spl = [0,dim,cut]
        children = tc.split_children_tied(classes,spl)
        d['nodes']['r'].update(status='split',split=spl,
                               children=['r.'+str(i) for i in range(len(children))])
        for i,c in enumerate(children):
            d['nodes']['r.'+str(i)] = dict(id='r.'+str(i),
                                          classes=json.loads(json.dumps(c,default=str)),
                                          status='pending')
        check(dim+'_complete',d,True)
        missing = copy.deepcopy(d)
        del missing['nodes']['r.0']
        check(dim+'_missing_child',missing,False)
        wrong = copy.deepcopy(d)
        wrong['nodes']['r.0']['classes'][0]['k1'] -= 1
        check(dim+'_wrong_child',wrong,False)
    for name, change in [
        ('false_empty',lambda d:d['nodes']['r'].update(status='empty')),
        ('false_whole_claim',lambda d:d.update(whole_original_node_closed=True)),
        ('wrong_source_sha',lambda d:d.update(original_source_sha256='0'*64)),
        ('wrong_root_case',lambda d:d.update(original_root_case_index=-1)),
    ]:
        d=copy.deepcopy(base)
        change(d)
        check(name,d,False)
    out=dict(status='PASS_ROOT_REPLAY_SOUNDNESS_CONTROLS',records=records,
             positive_controls=sum(r['expected_acceptance'] for r in records),
             rejected_mutations=sum(not r['expected_acceptance'] for r in records),
             whole_roots_closed=False)
    Path('data/root_replay_controls.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k!='records'}))


if __name__=='__main__':
    main()
