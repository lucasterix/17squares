"""retro-check item 2: determinism replay of randomly chosen campaign starts (plus the n = 28 HIT start).

The random choice uses secrets (OS entropy) once; the chosen starts are written to determinism_choice_v1.json BEFORE
any run and reused on a rerun (so the choice is not re-drawn). Each start is replayed with the pinned runner
../retro/retro_search_v1.js and the preregistered parameters (same argument formatting as campaign_v1.py) into
replay/<inst>_<family>_k<k>/ (this directory only). Comparison: the replayed starts.jsonl record equals the campaign
record in every field except the timing fields ms and cpu_ms (parsed-JSON equality; doubles round-trip exactly),
and every retained FROZEN/NEAR file is byte-identical.
usage (from retro-check/): python determinism_v1.py -> writes determinism_result_v1.json
"""
import hashlib
import json
import os
import secrets
import subprocess
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
RETRO = os.path.normpath(os.path.join(HERE, '..', 'retro'))
CHOICE = os.path.join(HERE, 'determinism_choice_v1.json')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def choose():
    if os.path.exists(CHOICE):
        return json.load(open(CHOICE, encoding='utf-8'))
    picks = set()
    while len(picks) < 3:
        picks.add((['uniform', 'grid', 'insert'][secrets.randbelow(3)], secrets.randbelow(100)))
    ch = {'method': 'secrets.randbelow (OS entropy), drawn once', 'n28_random': sorted([list(p) for p in picks]),
          'n28_hit_start': ['uniform', 11]}
    with open(CHOICE, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(ch, f, indent=1)
    return ch


def replay(inst, fam, k):
    pre = json.load(open(os.path.join(RETRO, 'prereg.json'), encoding='utf-8'))
    I = pre['instances'][inst]
    P = I['params']
    seed = {f['family']: f['seed'] for f in I['families']}[fam]
    od = os.path.join(HERE, 'replay', f'{inst}_{fam}_k{k}')
    if os.path.exists(os.path.join(od, 'starts.jsonl')):
        raise SystemExit(f'{od} exists; remove it to replay again')
    cmd = ['node', os.path.join(RETRO, 'retro_search_v1.js'), '--n', str(I['n']), '--seed', str(seed), '--family', fam,
           '--first', str(k), '--starts', '1', '--L0', repr(P['L0']), '--polishBelow', repr(P['polishBelow']), '--slpBelow', repr(P['slpBelow']),
           '--retainThr', repr(P['retainThr']), '--maxMin', str(P['maxMin']), '--maxEvals', repr(P['maxEvals']), '--out', od, '--quiet']
    subprocess.run(cmd, capture_output=True, text=True, timeout=900, check=True)
    new = json.loads(open(os.path.join(od, 'starts.jsonl'), encoding='utf-8').readline())
    old = None
    for line in open(os.path.join(RETRO, 'runs', inst, fam, 'starts.jsonl'), encoding='utf-8'):
        r = json.loads(line)
        if r['start'] == k:
            old = r
    strip = lambda r: {a: b for a, b in r.items() if a not in ('ms', 'cpu_ms')}
    same_rec = strip(new) == strip(old)
    diff = sorted(a for a in set(strip(new)) | set(strip(old)) if strip(new).get(a) != strip(old).get(a))
    ret = []
    for item in new.get('retained', []):
        a = os.path.join(od, 'retained', item['file'])
        b = os.path.join(RETRO, 'runs', inst, fam, 'retained', item['file'])
        ret.append({'file': item['file'], 'byte_identical': os.path.exists(b) and open(a, 'rb').read() == open(b, 'rb').read()})
    fs = new['L_slp'] if 'L_slp' in new else new.get('L_repaired')
    return {'instance': inst, 'family': fam, 'start': k, 'seed': seed, 'record_identical_except_timing': same_rec, 'differing_fields': diff,
            'retained_old': old.get('retained'), 'retained_new': new.get('retained'), 'retained_files': ret, 'final_float_side': fs,
            'evals': new['evals'], 'cpu_ms_replay': new['cpu_ms'], 'cpu_ms_campaign': old['cpu_ms']}


def main():
    ch = choose()
    jobs = [('n28', f, k) for f, k in ch['n28_random']] + [('n28', ch['n28_hit_start'][0], ch['n28_hit_start'][1])]
    with ThreadPoolExecutor(max_workers=3) as ex:
        rows = list(ex.map(lambda j: replay(*j), jobs))
    ok = all(r['record_identical_except_timing'] and all(x['byte_identical'] for x in r['retained_files'])
             and len(r['retained_files']) == len(r['retained_old'] or []) for r in rows)
    res = {'check': 'retro-check determinism replay', 'runner_sha256': sha(os.path.join(RETRO, 'retro_search_v1.js')),
           'node': subprocess.run(['node', '--version'], capture_output=True, text=True).stdout.strip(), 'choice': ch, 'rows': rows, 'ALL_OK': ok}
    with open(os.path.join(HERE, 'determinism_result_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
