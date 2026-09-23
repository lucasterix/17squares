"""Hash manifest of every executable file and batch log of cons-lpx, plus the batch -> runner-version map
(CONSTRUCTION_RULES_v2 section 2).  python pin_manifest_v2.py  -> PINNED_HASHES.json (new file per call
name given as argv[1], default PINNED_HASHES.json; refuses to overwrite)."""
import json, sys, hashlib, glob, os
from pathlib import Path

HERE = Path(__file__).resolve().parent

BATCHES = [
    # (batch prefix, runner files, budget kind, note)
    ('smoke/smoke2/smoke-axis', ['walk.js', 'lpx.js'], 'wall-clock', 'engine smoke tests (walk.js), 19:1x local; lpx.js may predate the pinned bytes'),
    ('GB-e1v-cold-s101..s103 (gate b)', ['walk.js', 'lpx.js'], 'wall-clock (600 s per process)',
     'lpx.js was modified at 19:17:29 local, about 2 min after gate (b) started: the lpx.js bytes used are NOT preserved'),
    ('E1S-MAP-p0..p2', ['scan.js', 'walkcore.js', 'lpx.js'], 'wall-clock (9 s seeded per point)',
     'scan.js was modified at 19:35:23 local after E1S-MAP (19:27-19:33): the scan.js bytes used are NOT preserved (bestState fix)'),
    ('E1S-COLD-p0..p2, FAM-p0..p2, SA5..SA8-p0..p2, S971/S881-p0..p2, S971-POWER-p0..p2', ['scan.js', 'walkcore.js', 'lpx.js'],
     'wall-clock (seed_time_s / cold_time_s per point)', 'current v1 bytes (mtimes precede every batch start)'),
    ('SMOKE-V2, SMOKE-V2b (controls), NEGCTRL', ['scan_v2.js', 'walkcore_v2.js', 'retain_v2.js', 'lpx.js'], 'deterministic', 'v2 controls'),
    ('V2-S971-p0,p1 (aborted), V2a-S971-p0..p2, V2a-S881-p0..p2', ['scan_v2.js', 'walkcore_v2.js', 'retain_v2.js', 'lpx.js'],
     'deterministic start counts (wall cap only as safety net)', 'v2 production batches'),
]


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else 'PINNED_HASHES.json'
    out = HERE / name
    if out.exists():
        raise SystemExit('refusing to overwrite ' + name)
    files = sorted(set(glob.glob(str(HERE / '*.js')) + glob.glob(str(HERE / '*.py')) + glob.glob(str(HERE / '*.sh'))
                       + glob.glob(str(HERE / 'inputs' / '*'))))
    code = {Path(f).relative_to(HERE).as_posix(): sha(f) for f in files if os.path.isfile(f)}
    logs = {Path(f).relative_to(HERE).as_posix(): sha(f) for f in sorted(glob.glob(str(HERE / 'runs' / '**' / '*.jsonl'), recursive=True))}
    ret = {Path(f).relative_to(HERE).as_posix(): sha(f) for f in sorted(glob.glob(str(HERE / 'FROZEN' / '*.jsonl')) + glob.glob(str(HERE / 'NEAR_U' / '*.jsonl'))
                                                                         + glob.glob(str(HERE / 'controls' / '**' / '*.jsonl'), recursive=True))}
    json.dump({'note': 'sha256 of the working-tree bytes (LF line endings, identical to what Git stores for these text files)',
               'code': code, 'batch_logs': logs, 'retention_files': ret,
               'batch_runner_map': [{'batches': b, 'runner_files': r, 'budget_kind': k, 'note': n} for b, r, k, n in BATCHES]},
              open(out, 'w', encoding='utf-8', newline='\n'), indent=1)
    print(out, len(code), len(logs), len(ret))


if __name__ == '__main__':
    main()
