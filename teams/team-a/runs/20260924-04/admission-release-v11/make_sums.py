"""Write v11/MANIFEST.json (repository paths under --dest) and v11/SHA256SUMS (release v1.1; same method as v1).

Usage: /opt/homebrew/bin/python3 -B make_sums.py [--dest research/master/admission-release-v1.1] [--check]
MANIFEST.json lists every release file except itself and SHA256SUMS; SHA256SUMS lists every
release file except itself (so it covers MANIFEST.json). With --check nothing is written and
the exit code is 0 iff both files are up to date. Standard library only.
"""
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
V1 = HERE/'v11'
RELEASE = 'team-a-admission-v1.1'


def files():
    return sorted(p.name for p in V1.iterdir()
                  if p.is_file() and p.name not in ('SHA256SUMS', 'MANIFEST.json') and not p.name.startswith('.'))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main(argv):
    dest = 'research/master/admission-release-v1.1'
    if '--dest' in argv:
        dest = argv[argv.index('--dest') + 1].rstrip('/')
    names = files()
    manifest = {
        'schema_version': 1,
        'release': RELEASE,
        'source': 'teams/team-a/runs/20260924-04/admission-release-v11/v11',
        'supersedes': {'release': 'team-a-admission-v1', 'source': 'teams/team-a/runs/20260923-04/admission-release/v1',
                       'asset_sha256': '9a0523a8bd75744eebb0386d1fcb9fdce886532a8e26f78b89a1c96363a429c6'},
        'v1_1_changes': ['test_verifier_v1.py: S1 4001-digit numerator over a 1-digit denominator and 4001-digit string integer, with 4000-digit controls (non-author check item 6); S7 argv checks of the repaired R2 and its new pin (O-R2-help)',
                         'admit_indep_R2.py: add_help=False, allow_abbrev=False (objection O-R2-help); re-pinned in crosscheck_v1.py and test_verifier_v1.py',
                         'mutants_v1.py: mutant A7c-num-len-off-by-one added'],
        'status': 'TEAM_A_RELEASE_CANDIDATE_AWAITING_NON_AUTHOR_CHECK_AND_MASTER_ACCEPTANCE',
        'frozen_base': {'commit': '00050cf', 'path': 'research/master/open-search-20260923/verify_rational_packing.py',
                        'sha256': 'f81c4eabb5a64bf99849250db3e05117586bf17b873157c4ab4af9edc6c4904a'},
        'U_definition_sha256': 'f719157810f2b09aaa462dc6b5cebe623538eaaa27a96e00d59f95dc2c7a5eae',
        'files': [{'path': '%s/%s' % (dest, n), 'sha256': sha(V1/n)} for n in names],
    }
    mtext = json.dumps(manifest, indent=2) + '\n'
    all_names = sorted(names + ['MANIFEST.json'])
    sums = ''.join('%s  %s\n' % (sha(V1/n) if n != 'MANIFEST.json' else hashlib.sha256(mtext.encode()).hexdigest(), n)
                   for n in all_names)
    if '--check' in argv:
        ok = ((V1/'MANIFEST.json').is_file() and (V1/'MANIFEST.json').read_text() == mtext
              and (V1/'SHA256SUMS').is_file() and (V1/'SHA256SUMS').read_text() == sums)
        print('SUMS UP TO DATE' if ok else 'SUMS OUT OF DATE')
        return 0 if ok else 1
    (V1/'MANIFEST.json').write_text(mtext)
    (V1/'SHA256SUMS').write_text(sums)
    print('wrote MANIFEST.json (%d files, dest %s) and SHA256SUMS (%d files)' % (len(names), dest, len(all_names)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
