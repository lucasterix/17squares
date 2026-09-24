"""Replay the 49 frozen construction exports against a pinned reference.

Portable successor of the frozen state-review wrapper (Team B objection P9).
This is a master audit wrapper, not the repaired production admission tool.
The existing geometry kernel is reused; this is not another independent kernel.
"""
from fractions import Fraction
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent / 'state-review-20260923'
ADMISSION = HERE.parent / 'open-search-20260923'
PINS = {
    'reference_U.json': '5442c89227944035f707f2ef763840ab898d64401289fade4b9397d4d817fa47',
    'verify_rational_packing.py': 'f81c4eabb5a64bf99849250db3e05117586bf17b873157c4ab4af9edc6c4904a',
}


def unique_object(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError('Duplicate JSON key: ' + key)
        out[key] = value
    return out


def main():
    for name, digest in PINS.items():
        if hashlib.sha256((ADMISSION / name).read_bytes()).hexdigest() != digest:
            raise ValueError('Audit input changed: ' + name)
    spec = importlib.util.spec_from_file_location('pinned_admission', ADMISSION / 'verify_rational_packing.py')
    kernel = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kernel)
    records = []
    for path in sorted((HERE / 'inputs/b/candidates').rglob('*.json'),
                       key=lambda p: p.relative_to(HERE).as_posix()):
        raw = path.read_bytes()
        data = json.loads(raw, object_pairs_hook=unique_object)
        for row in data['squares']:
            if set(row) != {'x', 'y', 'cos', 'sin'}:
                raise ValueError('Unexpected square fields: ' + str(path))
        result = kernel.verify(data)
        if (result['geometry'] != 'PASS' or result['pairs_checked'] != 136
                or result['vertices_checked'] != 68
                or result['comparison_to_reference_U'] != 'greater'):
            raise ValueError('New finding requires review: ' + str(path))
        records.append({
            'path': path.relative_to(HERE).as_posix(),
            'sha256': hashlib.sha256(raw).hexdigest(),
            'geometry': result['geometry'], 'L': result['L'],
            'comparison_to_U': result['comparison_to_reference_U'],
            'minimum_wall_margin': result['minimum_wall_margin'],
            'minimum_pair_gap': str(min(Fraction(r['gap']) for r in result['pair_witnesses'])),
            'vertices_checked': 68, 'pairs_checked': 136,
        })
    if len(records) != 49:
        raise ValueError('Expected exactly 49 frozen exports.')
    report = {'status': '49_FEASIBLE_ALL_STRICTLY_ABOVE_U', 'pins': PINS,
              'scope': 'Fresh master replay using the existing audited geometry kernel; not an independent implementation or a search-exhaustiveness claim.',
              'records': records}
    (HERE / 'master_candidates_replay.json').write_text(json.dumps(report, indent=2) + '\n')
    print(report['status'])


if __name__ == '__main__':
    main()
