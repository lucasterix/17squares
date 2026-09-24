"""Check pinned H16W admission records and exact C14 cuts; not a leaf replay.

Full replay commands are in REPLAYS.json and REPORT.md. No network or caches.
"""
import ast
from collections import Counter
from fractions import Fraction as F
import gzip
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CERT_SHA = 'f8f5c465de87acb48c1de8fa2024731e46e202509a9e29b7b8fd58c355a64df5'
COUNTS = {'E': 58907, 'G': 14517, 'K': 477, 'O': 6975,
          'OQ': 940, 'S': 1872, 'V1': 33, 'V2': 30202}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check():
    for row in json.loads((HERE / 'PROVENANCE.json').read_text())['files']:
        need(digest(ROOT / row['path']) == row['sha256'], row['path'])
    cert = HERE / 'inputs/producer/cert/cert_w1050.json.gz'
    need(digest(cert) == CERT_SHA, 'certificate identity')
    d = json.loads(gzip.decompress(cert.read_bytes()), parse_float=F)
    for key, val in {'w1': F(21, 20), 'L': F(11689, 2500),
                     'HM': F(4143, 10000), 'H1': F(25677, 1000000)}.items():
        need(F(*d[key]) == val, 'wrong ' + key)
    need((d['NS'], d['NL'], d['NT']) == (16, 64, 4), 'sampling header')
    need(d['n_fail'] == 0 and d['timeout'] is False and d['fails'] == [], 'residuals')
    codes = d['codes']
    need(len(codes) == 227845 and set(codes) <= set('abcdel'), 'tree alphabet')
    pending = 1
    for c in codes:
        need(pending > 0, 'extra code after a complete tree')
        pending += -1 if c == 'l' else 1
    need(pending == 0, 'incomplete tree')
    need(codes.count('l') == len(d['witnesses']) == 113923, 'leaf count')
    need(dict(Counter(w[0] for w in d['witnesses'])) == COUNTS, 'histogram')

    runs = json.loads((HERE / 'REPLAYS.json').read_text())
    for row in runs['invocations']:
        need(row['exit_code'] == 0 and row['fresh'] is True, 'invocation did not succeed freshly')
        need(digest(HERE / row['log']) == row['log_sha256'], 'log identity')
        for f in row['executed_files']:
            need(digest(HERE / f['path']) == f['sha256'], 'executed source identity')
    p = (HERE / 'master_producer_replay.log').read_text().splitlines()
    a = (HERE / 'master_independent_replay.log').read_text().splitlines()
    need(p[-1] == 'H16W CERTIFICATE PASS', 'producer full result')
    need(ast.literal_eval(p[0].split('verified ', 1)[1]) == COUNTS, 'producer counts')
    need(a[-1] == 'OWN H16W VERIFY PASS', 'independent full result')
    line = next(x for x in a if x.startswith('  checked '))
    need(line.startswith('  checked 113923 leaves: '), 'independent leaf count')
    need(ast.literal_eval(line.split('leaves: ', 1)[1]) ==
         dict(COUNTS, C=348212, F=71360, quartic=60864), 'independent counts')
    controls = (HERE / 'master_selftest.log').read_text()
    need(controls.rstrip().endswith('OWN SELFTEST PASS'), 'self-test result')
    need(controls.count('    rejected: ') == 19, 'nineteen specified negative controls')
    need((HERE / 'master_constants.log').read_text().rstrip().endswith('OWN H16W CONSTANTS PASS'),
         'angle enclosure check')

    def width(m):
        return (1 - m*m + 2*m) / (1 + m*m)
    r3 = F(110276394, 2**32)
    r2 = F(54310919, 2**30)
    M = F(41422, 100000)
    need(F(1, 128) < r3 < r2 < M, 'cut ordering')
    need(width(r3) < F(21, 20) < width(r3 + F(1, 2**32)), 'third width bracket')
    need(width(r2) < F(5479, 5000), 'second width cut')
    need(M*M + 2*M - 1 > 0 and r2*r2 + 2*r2 - 1 < 0, 'angle coverage')
    result = dict(status='H16W_ADMISSION_RECORDS_AND_RATIONAL_CUTS_PASS',
                  certificate_sha256=CERT_SHA, fresh_full_master_replays=2,
                  leaves_each=113923, independent_quartic_checks=60864,
                  negative_controls=19, r3=str(r3), r2=str(r2), M=str(M),
                  this_check_replays_all_geometric_leaves=False)
    print(json.dumps(result, indent=2))
    return result


if __name__ == '__main__':
    check()
