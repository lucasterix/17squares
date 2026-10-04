#!/usr/bin/env python3
"""repro_wp2_v1.py -- own minimal reproduction of objection WP-2 on the PINNED v1 checker.

Builds, independently of the master's script, the forged DONE record for the false
certificate '1 10 1 0' (L = 5, W0 = 1, no points), checks that it coincides with the
master's literal record (master_controls.json 'cache_record'), and runs the unchanged
wp_adv_check.py (sha256 0759458b...) fresh and with --progress/--resume in a temporary
directory.  Expected (the defect): fresh exit 1 NOT VERIFIED; resumed exit 0 VERIFIED
with 'to run 0'.  The same record is then given to wp_adv_check_v2.py for comparison.
Writes tests_v2/results/repro_wp2_v1.json.  Usage: python tests_v2/repro_wp2_v1.py
Exit 0 iff the defect is reproduced on v1 and v2 does not print VERIFIED.
"""
import json
import os
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wp2_common as C   # noqa: E402


def main():
    v1_sha = C.sha256_file(C.V1)
    if v1_sha != C.V1_SHA256:
        raise RuntimeError(f'pinned v1 changed: {v1_sha}')
    mine = C.forged_wp2_line(v1_sha, v2_format=False)
    master = C.master_record()
    same = json.dumps(mine, sort_keys=True) == json.dumps(master, sort_keys=True)
    res = {'v1_sha256': v1_sha, 'v2_sha256': C.sha256_file(C.V2),
           'own_record_equals_master_record': same, 'record': mine}
    with tempfile.TemporaryDirectory(prefix='wp2-repro-') as tmp:
        cert = C.write_bytes(os.path.join(tmp, 'empty.txt'), C.EMPTY_CERT)
        cache = C.write_jsonl(os.path.join(tmp, 'forged.jsonl'), [mine])
        args = C.TINY + ['--procs', '1']
        fresh = C.run(C.V1, cert, args, timeout=120)
        resumed = C.run(C.V1, cert, args + ['--progress', cache, '--resume'], timeout=120)
        cache2 = C.write_jsonl(os.path.join(tmp, 'forged_v1sig_for_v2.jsonl'), [mine])
        v2_same_record = C.run(C.V2, cert, args + ['--progress', cache2, '--resume'], timeout=120)
        cache3 = C.write_jsonl(os.path.join(tmp, 'forged_v2sig.jsonl'),
                               [C.forged_wp2_line(C.sha256_file(C.V2))])
        v2_resigned = C.run(C.V2, cert, args + ['--progress', cache3, '--resume'], timeout=120)
        for r in (fresh, resumed, v2_same_record, v2_resigned):
            r['stdout'] = r['stdout'].replace(tmp, '<tmp>')
    res['v1_fresh'] = fresh
    res['v1_resumed_forged'] = resumed
    res['v2_resumed_same_v1_record'] = v2_same_record
    res['v2_resumed_record_resigned_for_v2'] = v2_resigned
    reproduced = (same and fresh['exit_code'] == 1 and not C.unconditional_verified(fresh)
                  and resumed['exit_code'] == 0 and C.unconditional_verified(resumed)
                  and 'to run 0' in resumed['stdout'])
    v2_ok = (not C.unconditional_verified(v2_same_record) and v2_same_record['exit_code'] == 1
             and not C.unconditional_verified(v2_resigned) and v2_resigned['exit_code'] == 4)
    res['WP2_reproduced_on_v1'] = reproduced
    res['v2_never_VERIFIED_on_forged'] = v2_ok
    C.dump_json(os.path.join(C.HERE, 'results', 'repro_wp2_v1.json'), res)
    print('v1 fresh   :', fresh['exit_code'], C.last_line(fresh))
    print('v1 resumed :', resumed['exit_code'], C.last_line(resumed))
    print('v2 resumed (same v1-signed record):', v2_same_record['exit_code'], C.last_line(v2_same_record))
    print('v2 resumed (record re-signed for v2):', v2_resigned['exit_code'], C.last_line(v2_resigned))
    print('own record == master record:', same)
    print('WP-2 REPRODUCED ON v1' if reproduced else 'WP-2 NOT REPRODUCED',
          '| v2 never VERIFIED on forged cache' if v2_ok else '| v2 UNEXPECTED')
    return 0 if (reproduced and v2_ok) else 1


if __name__ == '__main__':
    sys.exit(main())
