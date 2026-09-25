"""Non-author admission wiring test (snredock-codecheck), <= 1 CPU-min.

Replay: python own_wiring_v1.py   (from this directory)
Drives the ACTUAL admission CLI ../snredock/sn_admit_v1.py (the command the controller runs) on:
  ENGINE-ID : a real engine record (node sn_redock_v1.js start, arm 'identity', search side 4.675599, tiny caps);
              expected SUCCESS with exact side <= V, S3 false.
  LIE-W     : W's poses (doubles) in the search container 4.675599, record flag rigid_zero_overlap set TRUE (a lie);
  LIE-SACm  : SAC17 choice minus, same lie;   LIE-SACp : SAC17 choice plus, same lie;
              expected: decision != SUCCESS (exact path rejects), S3 false.
  NOLIE-W   : W with the flag false: expected FAILURE_NO_RIGID_ZERO (engine gate).
Every output goes to work/wiring/.  Writes own_wiring_v1.json.
"""
import hashlib
import json
import math
import os
import subprocess
import sys
import time
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
SN = os.path.join(os.path.dirname(HERE), 'snredock')
WORK = os.path.join(HERE, 'work', 'wiring')
SEARCH_L = '4.675599'
V = F(11689, 2500)
INPUTS = {
    'W': ('inputs/WITNESS_SIMPLE.json', '1436aff5aa0165546fa591204e3eb72493163b4f9a5721b28a2d8dadb5811628'),
    'SACm': ('inputs/sac17_choice_minus.json', 'fd44a492783a7b32074b899b0e5d1e1ace74f402c13a783bf6760a5350bbf79b'),
    'SACp': ('inputs/sac17_choice_plus.json', '30899520363c2a1499e4868b086f1a29286e996ba52141a749f9c398ff6d2326'),
}


def floats(rel, sha):
    raw = open(os.path.join(SN, *rel.split('/')), 'rb').read()
    if hashlib.sha256(raw).hexdigest() != sha:
        raise ValueError('changed ' + rel)
    d = json.loads(raw)
    return [[repr(float(F(r['x']))), repr(float(F(r['y']))), repr(math.atan2(float(F(r['sin'])), float(F(r['cos']))))] for r in d['squares']]


def record(rid, poses, flag):
    return {'schema': 'sn_redock_record_v1', 'synthetic_control': True, 'note': 'codecheck wiring test (lying flag)' if flag else 'codecheck',
            'job': {'id': rid, 'stage': 'codecheck', 'arm': 'synthetic', 'L': SEARCH_L, 'seed_source': 'none'},
            'rigid_zero_overlap': flag, 'best': {'expanded': poses},
            'config_for_admission': {'L': SEARCH_L, 'squares': [{'x': x, 'y': y, 'theta': t} for x, y, t in poses]}}


def admit(rec_path):
    t0 = time.monotonic()
    p = subprocess.run([sys.executable, os.path.join(SN, 'sn_admit_v1.py'), rec_path, WORK], capture_output=True, text=True)
    rid = json.load(open(rec_path))['job']['id']
    d = json.load(open(os.path.join(WORK, f'{rid}_sn_decision.json')))
    return p.returncode, d, time.monotonic() - t0


def main():
    os.makedirs(WORK, exist_ok=True)
    res = {}
    t_all = time.monotonic()
    # real engine record, identity arm
    job = {'id': 'CC-ENGINE-ID', 'stage': 'codecheck', 'arm': 'identity', 'index': 0, 'seedA': 9001, 'seedB': 0,
           'seed_source': 'codecheck', 'pieces': 'pieces_E1V_v1.json',
           'pieces_sha256': '5680533e18131de46699247736d1cd36b7b7a621f41bb2c288f4756ac7bec212', 'L': SEARCH_L,
           'caps': {'max_evals': 50, 'max_steps': 2, 'max_local_iter': 10}}
    jp, rp = os.path.join(WORK, 'CC-ENGINE-ID_job.json'), os.path.join(WORK, 'CC-ENGINE-ID_record.json')
    with open(jp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(job, f)
    subprocess.run(['node', os.path.join(SN, 'sn_redock_v1.js'), 'start', jp, rp], check=True, capture_output=True)
    cases = [('CC-ENGINE-ID', rp)]
    for key, (rel, sha) in INPUTS.items():
        for flag in ((True, False) if key == 'W' else (True,)):
            rid = ('LIE-' if flag else 'NOLIE-') + key
            p = os.path.join(WORK, rid + '_record.json')
            with open(p, 'w', encoding='utf-8', newline='\n') as f:
                json.dump(record(rid, floats(rel, sha), flag), f, indent=1)
            cases.append((rid, p))
    ok = True
    for rid, p in cases:
        code, d, wall = admit(p)
        ea = d.get('exact_admit_V') or {}
        summ = {'exit': code, 'decision': d['decision'], 'rigid_gate': d['rigid_gate'], 'L_exact': d.get('L_exact'),
                'L_exact_le_V': d.get('L_exact_le_V'), 'S3': d['S3'], 'S4': d['S4'], 'S4_reasons': d['S4_reasons'],
                'raw_feasible': (ea.get('raw') or {}).get('own_feasible'), 'raw_worst_pair': (ea.get('raw') or {}).get('own_worst_pair'),
                'dilated_feasible': (ea.get('dilated') or {}).get('own_feasible'), 'dilated_L': (ea.get('dilated') or {}).get('L'),
                'master_geometry': (d.get('master_verifier') or {}).get('geometry'),
                'master_cmp_U': (d.get('master_verifier') or {}).get('comparison_to_reference_U'),
                'tight_route': bool(d.get('tight_route')), 'k_exact': (d.get('classification_exact') or {}).get('k'),
                'wall_s': round(wall, 2), 'error': d.get('error')}
        if rid == 'CC-ENGINE-ID':
            good = code == 0 and d['decision'] == 'SUCCESS' and F(d['L_exact']) <= V and not d['S3']
        elif rid.startswith('NOLIE'):
            good = code == 0 and d['decision'] == 'FAILURE_NO_RIGID_ZERO' and not d['S3']
        else:
            good = code == 0 and d['decision'] != 'SUCCESS' and d['decision'] != 'FAILURE_ADMISSION_ERROR' and not d['S3']
        summ['as_expected'] = good
        ok &= good
        res[rid] = summ
    out = {'tool': 'own_wiring_v1.py (snredock-codecheck, non-author)', 'cases': res, 'PASS': ok,
           'total_wall_s': round(time.monotonic() - t_all, 2)}
    with open(os.path.join(HERE, 'own_wiring_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1)
        f.write('\n')
    print(json.dumps(out, indent=1))
    return 0 if ok else 1


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('never run with -O')
    sys.exit(main())
