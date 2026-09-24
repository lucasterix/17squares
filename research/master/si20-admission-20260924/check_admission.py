"""Bind fresh SI20 verdicts to pinned records and check complete closed coverage.

This consumes recorded leaf traversals; it does not repeat those traversals.
It freshly reruns the exact angle-union and multiset closure.
"""
from fractions import Fraction as F
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
KERNEL = HERE / 'inputs/teams/team-a/runs/20260924-04/si20-kernel-check'
sys.path.insert(0, str(KERNEL))
import sk_verify as SV


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check():
    need(__debug__, 'Keep assertions enabled.')
    for row in json.loads((HERE / 'PROVENANCE.json').read_text())['files']:
        need(sha(ROOT / row['path']) == row['sha256'], row['path'])
    depmap = json.loads((HERE / 'depmap.json').read_text())
    expected = {r['job']: r for r in depmap['jobs']}
    need(len(expected) == 34, '34 expected jobs')
    shards = [HERE / ('master_shard%d.jsonl' % i) for i in range(2)]
    rows = {}
    for i, p in enumerate(shards):
        for line in p.read_text().splitlines():
            r = json.loads(line)
            key = (r['job'], r['i'])
            need(key not in rows and r['i'] % 2 == i, 'duplicate or wrong shard')
            need(r['v'] == 'PASS', 'non-PASS fresh record')
            rows[key] = r
    need(len(rows) == 4854, 'complete 4854-record run')
    pins = SV.pinned()
    jobs = SV.default_jobs(pins)
    need(len(jobs) == 34, 'job input list')
    consumed = set()
    jobs_out = []
    for base in jobs:
        name = Path(base).name
        hp, cp = Path(base + '.header.json'), Path(base + '.jsonl.gz')
        e = expected[name]
        need(sha(hp) == e['header_sha256'] and sha(cp) == e['cert_sha256'], 'job hashes')
        hdr = json.loads(hp.read_text())
        holes, cells, signs, strong, n = SV.check_header(hdr)
        for k in ('cells', 'signs', 'strong'):
            need(hdr[k] == e[k], 'job header ' + k)
        lines = gzip.decompress(cp.read_bytes()).splitlines()
        need(len(lines) == e['records'], 'job record count')
        leaves = 0
        for i, raw in enumerate(lines):
            key = (name, i)
            r = rows[key]
            rec = json.loads(raw)
            need(set(rec) == {'box', 'tree'}, 'record format')
            need(r['sha'] == hashlib.sha256(raw).hexdigest()[:16], 'record identity')
            need(r['box'] == rec['box'], 'fresh verdict box differs from certificate')
            need(len(rec['box']) == n, 'box dimensions')
            for a, b in rec['box']:
                need(F(1,128) <= F(a) <= F(b) <= F(41422,100000), 'angle domain')
            need(r['n'] > 0 and r['e'] == 0, 'unexpected leaf status')
            leaves += r['n']
            consumed.add(key)
        need(leaves == e['leaves'], 'job leaf reconciliation')
        jobs_out.append(dict(job=name, records=len(lines), leaves=leaves,
                             header_sha256=sha(hp), certificate_sha256=sha(cp)))
    need(consumed == set(rows), 'extra records')
    need(sum(j['leaves'] for j in jobs_out) == 7732624, 'leaf total')

    with tempfile.TemporaryDirectory(prefix='si20-closed-union-') as tmp:
        v, c = Path(tmp)/'verdicts.json', Path(tmp)/'closure.json'
        p = subprocess.run([sys.executable, str(KERNEL/'sk_closure.py'), str(v), str(c)] +
                           [str(s) for s in shards], capture_output=True, text=True, check=True)
        vd, cl = json.loads(v.read_text()), json.loads(c.read_text())
    need(vd['totals'] == dict(records=4854, PASS=4854, FAIL=0, UNSUPPORTED=0,
                             MISSING=0, leaves=7732624, empty_leaves=0), 'closure input totals')
    need(cl['records_used'] == 4854 and len(cl['coverage']) == 20, 'closure inputs')
    need(all(x['COMPLETE'] is True for x in cl['coverage'].values()), 'incomplete angle union')
    need(len(cl['closed_single_types']) == 14 and len(cl['closed_pair_types']) == 6, 'closed types')
    need(set(cl['types']) - set(cl['closed_single_types']) ==
         {'0101+', '0101-', '0202+', '0202-'}, 'remaining single types')
    need(cl['multisets_total'] == 1140 and cl['multisets_open'] == 0, 'multiset closure')
    need(len(cl['per_multiset_witness']) == 1140 and
         all(r[1] != 'OPEN' for r in cl['per_multiset_witness']), 'explicit multiset witnesses')
    need(vd == json.loads((HERE/'MASTER_VERDICTS.json').read_text()), 'frozen verdict reconciliation')
    need(cl == json.loads((HERE/'MASTER_CLOSURE.json').read_text()), 'frozen closure reconciliation')

    controls = json.loads((HERE/'master_controls.json').read_text())
    need(controls['status'] == 'MASTER_SI20_NEGATIVE_AND_CONTACT_CONTROLS_PASS', 'controls')
    need(controls['contacts']['fail'] == 0 and controls['contacts']['S2_tests'] == 300, 'contact controls')
    for r in json.loads((HERE/'REPLAYS.json').read_text())['invocations']:
        need(r['exit_code'] == 0 and r['fresh'] is True, 'invocation')
        need(sha(HERE/r['log']) == r['log_sha256'], 'log identity')
        for f in r['executed_files']:
            need(sha(HERE/f['path']) == f['sha256'], 'executed bytes')
        for f in r['output_files']:
            need(sha(HERE/f['path']) == f['sha256'], 'recorded output bytes')
    result = dict(status='SI20_COMPLETE_MASTER_ADMISSION_CHECK_PASS', jobs=34,
                  records=4854, fresh_master_geometric_leaves=7732624,
                  closed_single_types=14, closed_same_cell_pair_types=6,
                  closed_angle_unions=20, multisets=1140, open_multisets=0,
                  fresh_full_geometric_replay_recorded=True,
                  this_check_replays_geometric_leaves=False,
                  this_check_recomputes_exact_closed_domain_union=True,
                  job_details=sorted(jobs_out, key=lambda x:x['job']))
    print(json.dumps(result, indent=2))
    return result


if __name__ == '__main__':
    check()
