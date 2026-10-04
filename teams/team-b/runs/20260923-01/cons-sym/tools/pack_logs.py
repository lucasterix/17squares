"""Losslessly compress per-start logs (runs/**/results.jsonl -> results.jsonl.gz).

python tools/pack_logs.py [--min-bytes 1000000]

Each file is gzip-compressed (level 9, mtime 0 for deterministic bytes), the
compressed file is decompressed again and compared byte-for-byte with the
original, and only then is the uncompressed original removed. Read back with
gzip.open(path, 'rt'). summary.json / top.json stay uncompressed.
"""
import gzip
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    min_bytes = int(sys.argv[sys.argv.index('--min-bytes') + 1]) if '--min-bytes' in sys.argv else 1_000_000
    manifest = []
    for f in sorted((ROOT / 'runs').rglob('results.jsonl')):
        raw = f.read_bytes()
        if len(raw) < min_bytes:
            continue
        gz = f.with_name('results.jsonl.gz')
        with open(gz, 'wb') as fh:
            with gzip.GzipFile(filename='', mode='wb', fileobj=fh, compresslevel=9, mtime=0) as z:
                z.write(raw)
        back = gzip.decompress(gz.read_bytes())
        if back != raw:
            gz.unlink()
            raise SystemExit(f'round trip mismatch for {f}')
        manifest.append({'file': str(f.relative_to(ROOT)).replace('\\', '/'), 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
                         'gz_bytes': gz.stat().st_size, 'lines': raw.count(b'\n')})
        f.unlink()
        print(manifest[-1])
    old = []
    mf = ROOT / 'runs' / 'packed_logs_manifest.json'
    if mf.exists():
        old = json.loads(mf.read_text())['files']
    mf.write_text(json.dumps({'tool': 'tools/pack_logs.py', 'note': 'sha256/bytes/lines of the ORIGINAL uncompressed results.jsonl',
                              'files': old + manifest}, indent=1) + '\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
