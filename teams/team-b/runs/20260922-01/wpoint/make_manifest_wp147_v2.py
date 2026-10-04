#!/usr/bin/env python3
"""make_manifest_wp147_v2.py -- writes / checks MANIFEST_WP147_v2.json.

Team B worker `wpoint`, 2026-09-23 (assignment prompts/wpoint-wp147-wording.md; revised
for prompts/wpoint-wp147-v2-fix.md after Team A's check 86881f7, findings F1, F2, M1).
The v2 manifest lists the files that are new in the wording/liveness follow-ups, with
sha256 of their LF bytes (= committed bytes, core.autocrlf=input), and refers to the pinned
manifest MANIFEST_WP147.json (commit 65d74da) for every other WP147 evidence file.  Not listed:
the manifest itself, checkpoint.json (working state) and report transcriptions added by the
spawner after the manifest was written; none of these is evidence.  --check also verifies
that every file pinned in MANIFEST_WP147.json is still byte-identical to its pinned hash.

Usage (repository root):
    python teams/team-b/runs/20260922-01/wpoint/make_manifest_wp147_v2.py          # write
    python teams/team-b/runs/20260922-01/wpoint/make_manifest_wp147_v2.py --check  # verify
Expected output of --check: MANIFEST V2 OK
"""
import hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
REL = 'teams/team-b/runs/20260922-01/wpoint/'
OUT = os.path.join(HERE, 'MANIFEST_WP147_v2.json')
PINNED_MANIFEST = 'MANIFEST_WP147.json'
PINNED_MANIFEST_SHA = '7c4269b46ec5ab0f5964952ebef7b8ba8b5a5e6e1cdd27a64914e433de894fe9'

NEW = [
    ('WP147_PROOF_v2.tex',
     'standalone English proof, document version 2: wording repairs RW-1..RW-5 (Team A '
     'resolve/wp1-repaired-check-f0, commit 8970130) plus two producer precisions; theorem, '
     'lemmas, proofs and the pinned premise unchanged; cosmetic fixes F1 (title status line '
     'restored) and F2 (precision P2 completed) after Team A check 86881f7'),
    ('wp147_v2_facts.py', 'exact recomputation of the RW-5 inline facts (not used by the proof)'),
    ('wp_verify_v2_1.py',
     'OPTIONAL liveness fix L1 of wp_verify_v2.py; NOT part of the pinned WP147 evidence unless '
     'separately reviewed'),
    ('tests/test_v2_1_liveness.py', 'liveness regression tests for wp_verify_v2_1.py'),
    ('tests/v2_1_liveness_result.json', 'record of the liveness tests (timings vary)'),
    ('tests/v2_1_liveness_output.txt', 'console output of the liveness tests'),
    ('certs/v2_1_replay_WP_L1176_256.json', 'positive replay record of wp_verify_v2_1.py'),
    ('certs/v2_1_replay_WP_L1176_256.txt', 'positive replay console output of wp_verify_v2_1.py'),
    ('REPORT_WORDING_V2.md',
     'report of the wording assignment, transcribed by the Team B spawner from the producer\'s '
     'final reply; not evidence (listed after Team A check 86881f7, finding M1)'),
    ('make_manifest_wp147_v2.py', 'this script'),
]


def entry(rel):
    with open(os.path.join(HERE, rel), 'rb') as f:
        raw = f.read()
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(), 'lf_only': b'\r' not in raw}


def pinned_check():
    with open(os.path.join(HERE, PINNED_MANIFEST), 'rb') as f:
        raw = f.read()
    bad = []
    if hashlib.sha256(raw).hexdigest() != PINNED_MANIFEST_SHA:
        bad.append(PINNED_MANIFEST)
    for e in json.loads(raw.decode('utf-8'))['files']:
        with open(os.path.join(REPO, e['path']), 'rb') as f:
            if hashlib.sha256(f.read()).hexdigest() != e['sha256']:
                bad.append(e['path'])
    return bad


def build():
    return {
        'claim': 'WP147: s_17 >= 147/32 (unchanged)',
        'worker': 'wpoint',
        'assignment': 'teams/team-b/runs/20260923-01/prompts/wpoint-wp147-wording.md',
        'revision': {'assignment': 'teams/team-b/runs/20260923-01/prompts/wpoint-wp147-v2-fix.md',
                     'review': {'branch': 'origin/codex/team-a', 'commit': '86881f7',
                                'path': 'teams/team-a/runs/20260923-03/wp147-v2-check/',
                                'findings': 'F1, F2, M1 (cosmetic only)'},
                     'changes': 'WP147_PROOF_v2.tex: F1 title status line restored, F2 precision '
                                'P2 completed; REPORT_WORDING_V2.md listed (M1); note reworded'},
        'note': ('sha256 of LF bytes = committed bytes (core.autocrlf=input). This manifest lists '
                 'the files that are new in the WP147 wording/liveness follow-ups. Not listed: '
                 'this manifest itself, checkpoint.json (working state) and report transcriptions '
                 'added by the spawner after this manifest was written; none of these is evidence. '
                 'Every other WP147 evidence file, in particular WP147_PROOF.tex, wp_verify_v2.py and '
                 'the certificate, is pinned by the manifest below and stays byte-identical.'),
        'pinned_manifest': {'path': REL + PINNED_MANIFEST, 'commit': '65d74da',
                            'sha256': PINNED_MANIFEST_SHA,
                            'evidence_premise': 'pinned wp_verify_v2.py (67d20201...f068) prints '
                                                'VERIFIED and exits 0 on certs/WP_L1176_256.txt '
                                                '(b91dc884...588f)'},
        'wording_source': {'branch': 'origin/codex/team-a', 'commit': '8970130',
                           'path': 'teams/team-a/runs/20260923-03/resolve/wp1-repaired-check-f0/'
                                   'wording_repair.tex'},
        'not_evidence': [REL + 'wp_verify_v2_1.py'],
        'files': [dict({'path': REL + rel, 'role': role}, **entry(rel)) for rel, role in NEW],
    }


def main():
    bad = pinned_check()
    if '--check' in sys.argv:
        with open(OUT, encoding='utf-8') as f:
            man = json.load(f)
        for e in man['files']:
            rel = e['path'][len(REL):]
            if entry(rel) != {k: e[k] for k in ('bytes', 'sha256', 'lf_only')} or not e['lf_only']:
                bad.append(e['path'])
        print('MANIFEST V2 OK' if not bad else f'MANIFEST V2 MISMATCH: {bad}')
        return 0 if not bad else 1
    if bad:
        print(f'refusing to write: pinned files changed: {bad}')
        return 1
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(build(), f, indent=1)
        f.write('\n')
    print(f'wrote {OUT}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
