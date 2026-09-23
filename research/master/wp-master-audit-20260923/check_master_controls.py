"""Exact WP-1 repair controls and WP-2 checkpoint counterexample.

No producer files are modified. A successful test means the documented defect
was reproduced, not that the invalid empty certificate is accepted by master.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PRODUCER = HERE / 'inputs/producer/wp_verify_v2.py'
ADVERSARY = HERE / 'inputs/adversary/wp_adv_check.py'


def run(script, certificate, *args):
    p = subprocess.run([sys.executable, str(script), str(certificate), *args],
                       capture_output=True, text=True, timeout=45)
    return {'exit_code': p.returncode, 'stdout': p.stdout, 'stderr': p.stderr}


def main():
    if not __debug__:
        raise RuntimeError('Assertions must remain enabled.')
    records = {}
    with tempfile.TemporaryDirectory(prefix='wp-master-controls-') as tmp:
        p = Path(tmp)
        raw = b'1 10 1 0\n'  # L=5, W0=1, no weighted points.
        cert = p/'empty.txt'
        cert.write_bytes(raw)
        for option, value in (('--grid', '0'), ('--grid', '-1'),
                              ('--tgrid', '0'), ('--maxfail', '0')):
            key = option+' '+value
            r = run(PRODUCER, cert, option, value, '--procs', '1')
            assert r['exit_code'] == 2 and 'invalid-option' in r['stdout'], r
            records['WP1 '+key] = r
        r = run(PRODUCER, cert, '--grid', '1', '--tgrid', '1',
                '--minw', '1', '--procs', '1')
        assert r['exit_code'] == 1 and 'failing-box' in r['stdout'], r
        records['producer rejects actual empty certificate'] = r

        # This is input data, not a code mutant. All hashes match the actual
        # unchanged checker and certificate, but no geometric task was run.
        S, T = 1+30, 16+28
        H = 10 << (S-1-1)
        tmax = 27146 << (T-16)
        volume = H*H*tmax
        sig = {'cert_sha256': hashlib.sha256(raw).hexdigest(),
               'checker_sha256': hashlib.sha256(ADVERSARY.read_bytes()).hexdigest(),
               'grid': 1, 'tgrid': 1, 'maxdepth': 3}
        record = {'id': 0, 'status': 'DONE', 'nodes': 1, 'closed': 1,
                  'empty': 0, 'irrelevant': 0, 'maxdepth': 0,
                  'vol_top': str(volume), 'vol_closed': str(volume),
                  'vol_empty': '0', 'vol_irrel': '0', 'vol_clipped': '0',
                  'balanced': True, 'min_excess': 0}
        cache = p/'unsupported_summary.jsonl'
        cache.write_text(json.dumps({'sig': sig, 'rec': record})+'\n')
        args = ('--grid', '1', '--tgrid', '1', '--maxdepth', '3', '--procs', '1')
        fresh = run(ADVERSARY, cert, *args)
        assert fresh['exit_code'] != 0, fresh
        resumed = run(ADVERSARY, cert, *args, '--progress', str(cache), '--resume')
        assert resumed['exit_code'] == 0 and 'VERIFIED: every closed unit square' in resumed['stdout'], resumed
        assert 'to run 0' in resumed['stdout'], resumed
        # Remove temporary paths so the committed result is reproducible.
        for r in (fresh, resumed):
            r['stdout'] = r['stdout'].replace(str(p), '<temporary-directory>')
        records['WP2 fresh rejects'] = fresh
        records['WP2 unsupported cache falsely accepts'] = resumed
        output = {'status': 'WP1_REPAIR_CONFIRMED_AND_WP2_REPRODUCED',
                  'counterexample': {'certificate_ascii': raw.decode(),
                    'side': '5', 'threshold': 1, 'point_count': 0,
                    'contained_square': '[0,1] x [0,1]', 'actual_weight': 0},
                  'cache_record': {'sig': sig, 'rec': record},
                  'records': records,
                  'scope': 'WP2 refutes unconditional resumed-run acceptance. It does not refute fresh WP147 traversal or the 147/32 bound.'}
        (HERE/'master_controls.json').write_text(json.dumps(output, indent=2)+'\n')
    print(output['status'])


if __name__ == '__main__':
    main()
