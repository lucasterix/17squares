"""Build a conditional SI4 dependency ledger from immutable execution records.

No team module imports or certificate execution. PASS records are evidence
to locate and audit, not newly accepted geometric facts.
"""
from pathlib import Path
from itertools import combinations_with_replacement, combinations, product
from collections import Counter
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def subsets(target):
    return {tuple(target[i] for i in ix) for n in (1, 2, 3)
            for ix in combinations(range(3), n)}


def signed_key(record):
    if 'regions' in record:
        regs, signs = record['regions'], record['signs']
    else:
        regs, signs = [record['region']], [record['sign']]
    need(len(regs) == len(signs), 'region/sign arity')
    need(all(s in (-1, 1) for s in signs), 'sign domain')
    return tuple(sorted((tuple(c), s) for c, s in zip(regs, signs)))


def text_key(key):
    return ' '.join(('p' if s == 1 else 'm') + ''.join(map(str, c)) for c, s in key)


def parse_key(text):
    result = []
    for t in text.split():
        need(len(t) == 9 and t[0] in 'mp', 'historical signed type')
        result.append(((int(t[1]), t[2:5], int(t[5]), t[6:9]), 1 if t[0] == 'p' else -1))
    return tuple(sorted(result))


def main():
    prov = json.loads((HERE / 'PROVENANCE.json').read_text())
    for row in prov['copies']:
        need(sha((HERE / row['copy']).read_bytes()) == row['sha256'], row['copy'])
    for row in prov['reused_sources']:
        need(sha((ROOT / row['path']).read_bytes()) == row['sha256'], row['path'])
    manifest = json.loads((HERE / 'inputs/MERGED_R2_CERT_MANIFEST.json').read_text())['certs']['files']
    extract = json.loads((HERE / 'inputs/SI4_EXECUTION_RECORDS.json').read_text())
    rows = extract['records']
    # Use the original closure's designated stream for each level, then its
    # last-record semantics WITHIN that stream. The coupled log also contains
    # seeded pair records; it must not silently overwrite kA_out/mpairs.
    stages = {'r2': {}, 'r3': {}}
    for index, row in enumerate(rows):
        path = extract['sources'][row['source_index']]['path']
        level = row['record']['job'].split('_')[0]
        if row['stage'] == 'r2':
            suffix = {'msingles': 'kA_out/msingles.jsonl', 'mpairs': 'kA_out/mpairs.jsonl',
                      'mtriples': 'kc/kc_out/merged/coupled.jsonl'}[level]
            if not path.endswith(suffix):
                continue
        stages[row['stage']][row['record']['job']] = index
    r2 = stages['r2']
    need(Counter(j.split('_')[0] for j in r2) == {'msingles': 24, 'mpairs': 152, 'mtriples': 73}, 'round-2 census')
    interface = json.loads((ROOT / 'research/master/si4-pattern-interface-20260927/INTERFACE_CHECK.json').read_text())
    cells = {tuple(c) for c in interface['SI4_cells']}
    asset = json.loads((ROOT / 'research/master/si4-source-binding-20260925/ASSET_BINDING.json').read_text())
    released = {Path(x['member']).name: x for x in asset['members']}
    summaries = {r['job']: r for r in json.loads((HERE / 'inputs/mtriples_summary.json').read_text())}

    def complete(index):
        r = rows[index]['record']
        return r.get('verdict') == 'PASS' or bool(r.get('checked') and r.get('complete') and 'FAIL' not in r)

    def inspect(j, index):
        entry = rows[index]
        r = entry['record']
        key = signed_key(r)
        need(len(key) == {'msingles': 1, 'mpairs': 2, 'mtriples': 3}[j.split('_')[0]], 'job arity')
        need(r['si'] == 4, 'structure index')
        need(all(c in cells for c, s in key), 'unknown typed cell')
        need(j.split('_')[-1] == ''.join('p' if s > 0 else 'm' for s in r.get('signs', [r.get('sign')])), 'name/sign mismatch')
        original_regions = r.get('regions') or [r['region']]
        need(j.split('_')[2] == '-'.join(''.join(map(str, c)) for c in original_regions), 'name/region mismatch')
        filename = j + '.jsonl.gz'
        digest = manifest[filename]['sha256'] if entry['stage'] == 'r2' else released[filename]['sha256']
        if 'cert_sha256' in r:
            need(r['cert_sha256'] == digest, 'certificate digest mismatch')
        summary_checked = False
        if len(key) == 3 and j in summaries:
            rec = summaries[j]
            need(signed_key(rec) == key and not rec['open'], 'triple summary scope')
            need(sha(json.dumps(rec, sort_keys=True).encode()) == r['summary_entry_sha256'], 'triple summary digest')
            summary_checked = True
        if entry['stage'] == 'r3':
            need(summary_checked, 'missing new round-3 summary')
        return {'job': j, 'stage': entry['stage'], 'signed_key': key,
                'execution_record_index': index, 'source_index': entry['source_index'],
                'source_line': entry['line_number'], 'certificate_sha256': digest,
                'A_record_binds_certificate': 'cert_sha256' in r,
                'summary_digest_in_record': r.get('summary_entry_sha256'),
                'summary_body_checked_against_record': summary_checked,
                'prior_master_release_byte_binding': filename in released and released[filename]['sha256'] == digest,
                'derived': bool(summaries.get(j, {}).get('derived')) if entry['stage'] == 'r3' else False,
                'geometric_admission': 'pending; this ledger does not execute or admit the certificate'}

    old = {j: inspect(j, ix) for j, ix in r2.items() if complete(ix)}
    need(Counter(j.split('_')[0] for j in old) == {'msingles': 6, 'mpairs': 140, 'mtriples': 70}, 'complete round-2 census')
    all_jobs = dict(old)
    for j, ix in stages['r3'].items():
        need(complete(ix), 'round-3 non-PASS')
        if j in r2:
            need(not complete(r2[j]), 'would replace a complete round-2 job')
        all_jobs[j] = inspect(j, ix)
    universe = list(combinations_with_replacement(sorted(product(cells, (-1, 1))), 3))
    need(len(universe) == 2600, 'signed multiset count')
    # Check this is exactly the admitted 364 unsigned multisets with all
    # eight sign assignments, after merging duplicate signed multisets.
    expanded = {tuple(sorted(zip(ms, sg))) for ms in combinations_with_replacement(sorted(cells), 3)
                for sg in product((-1, 1), repeat=3)}
    need(expanded == set(universe), 'unsigned/signed universe correspondence')
    old_keys = {r['signed_key'] for r in old.values()}
    missing = [u for u in universe if not subsets(u) & old_keys]
    audit = json.loads((HERE / 'inputs/cc_closure.json').read_text())
    reported = {parse_key(s) for values in audit['r2_open_AND']['D'].values() for s in values}
    need(set(missing) == reported and len(missing) == 7, 'historical seven residuals')
    bykey = {}
    for r in all_jobs.values():
        bykey.setdefault(r['signed_key'], []).append(r)
    representative = {k: min(rs, key=lambda r: (r['derived'], r['job'])) for k, rs in bykey.items()}
    selected, assignments = {}, []
    for target in universe:
        hits = [representative[k] for k in subsets(target) if k in representative]
        need(hits, 'conditional uncovered signed type multiset')
        r = min(hits, key=lambda r: (len(r['signed_key']), r['derived'], r['job']))
        selected[r['job']] = r
        assignments.append({'target': text_key(target), 'job': r['job']})
    need(len(selected) == 204, 'selected direct job count')
    need(Counter(j.split('_')[0] for j in selected) == {'msingles': 6, 'mpairs': 132, 'mtriples': 66}, 'direct census')
    # A complete pair/triple job excludes only its product of residual single
    # F-domains. Include every signed single's partial certificate and partition.
    dependencies = dict(selected)
    for j, ix in r2.items():
        if j.startswith('msingles_'):
            r = inspect(j, ix)
            r['role'] = 'full single exclusion' if complete(ix) else 'partial single certificate and exact F partition'
            dependencies[j] = r
    need(len(dependencies) == 222, 'complete input dependency count')
    need(Counter(r['stage'] for r in dependencies.values()) == {'r2': 215, 'r3': 7}, 'stage split')
    need(not any(r['derived'] for r in dependencies.values()), 'unnecessary derived round-3 job')
    out = {'status': 'CONDITIONAL_LEDGER_VERIFIED_NOT_GEOMETRIC_ADMISSION',
           'signed_type_multisets': 2600, 'unsigned_type_multisets': 364,
           'round2_residual_signed_keys': [text_key(u) for u in missing],
           'direct_jobs': 204, 'dependencies_including_partial_singles': 222,
           'dependency_levels': dict(Counter(j.split('_')[0] for j in dependencies)),
           'dependency_stages': dict(Counter(r['stage'] for r in dependencies.values())),
           'prior_master_release_byte_bindings': sum(r['prior_master_release_byte_binding'] for r in dependencies.values()),
           'A_records_with_certificate_digest': sum(r['A_record_binds_certificate'] for r in dependencies.values()),
           'triple_summary_bodies_checked': sum(r['summary_body_checked_against_record'] for r in dependencies.values()),
           'dependencies': [dependencies[j] for j in sorted(dependencies)],
           'assignments': assignments,
           'remaining_gap': 'Individual geometric/arithmetic admission, partial single validity, all exact products and root tilings, and individual B evidence/input binding. Aggregate historical agreement is not individual master acceptance.'}
    (HERE / 'DEPENDENCY_LEDGER.json').write_text(json.dumps(out, indent=2) + '\n')
    print('PASS: 2600 signed targets -> 204 direct keys; 222 inputs including 24 single partitions.')
    print('Round-2 215, new non-derived round-3 7; prior released byte bindings:', out['prior_master_release_byte_bindings'])
    print('No certificate tree executed; no SI4 admission or scalar improvement.')


if __name__ == '__main__':
    main()
