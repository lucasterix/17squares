#!/usr/bin/env python3
"""Offline extraction, hash verification and filename-only runtime relocation."""
import argparse
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import shlex
import shutil
import sys
import tarfile

PACKAGE = Path(__file__).resolve().parents[1]

def sha(path):
    with open(path, 'rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

class Parts(io.RawIOBase):
    def __init__(self, paths):
        self.paths = iter(paths)
        self.current = None
    def read(self, size=-1):
        out = bytearray()
        while size < 0 or len(out) < size:
            if self.current is None:
                try: self.current = open(next(self.paths), 'rb')
                except StopIteration: break
            piece = self.current.read(-1 if size < 0 else size - len(out))
            out.extend(piece)
            if not piece:
                self.current.close(); self.current = None
        return bytes(out)
    def close(self):
        if self.current: self.current.close()
        super().close()

def prepare(work, python):
    manifest = json.loads((PACKAGE/'SNAPSHOT_MANIFEST.json').read_text())
    work = work.resolve()
    runtime = work/'runtime'
    if runtime.exists():
        raise SystemExit('Runtime already exists. Keep your work; reuse env.sh or choose another --work-dir.')
    work.mkdir(parents=True, exist_ok=True)
    required = manifest['uncompressed_bytes'] + 512*1024**2
    if shutil.disk_usage(work).free < required:
        raise SystemExit(f'Need at least {required/1024**3:.2f} GiB free for the complete runtime.')
    for part in manifest['payload_parts']:
        path = PACKAGE/part['path']
        if path.stat().st_size != part['size'] or sha(path) != part['sha256']:
            raise SystemExit(f'Payload integrity failure: {path.name}')
    shutil.copytree(PACKAGE/'sources', runtime)
    stream = Parts([PACKAGE/p['path'] for p in manifest['payload_parts']])
    try:
        with tarfile.open(fileobj=stream, mode='r|gz') as archive:
            for member in archive:
                relative = Path(member.name)
                if not member.isfile() or relative.is_absolute() or '..' in relative.parts:
                    raise ValueError(f'Unsafe archive member: {member.name}')
                target = runtime/relative
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.extractfile(member) as source, open(target, 'wb') as output:
                    shutil.copyfileobj(source, output)
    finally:
        stream.close()
    for item in manifest['files']:
        if item['storage'] == 'supplement-gzip':
            packed = PACKAGE/item['compressed_path']
            if sha(packed) != item['compressed_sha256']:
                raise ValueError(f'Supplement integrity failure: {packed}')
            target = runtime/item['path']; target.parent.mkdir(parents=True, exist_ok=True)
            with gzip.open(packed, 'rb') as source, open(target, 'wb') as output:
                shutil.copyfileobj(source, output)
        target = runtime/item['path']
        if not target.is_file() or target.stat().st_size != item['size'] or sha(target) != item['sha256']:
            raise ValueError(f'Snapshot file integrity failure: {item["path"]}')
    ff = runtime/'phase2/F'
    native = runtime/'external/kleddamag'
    local = '/Users/lucas/s17/17squares/research/claude-global-20260928/steps/local'
    aliases = {
        '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F': str(ff),
        '/Users/lucas/s17/kleddamag': str(native),
        '/root/schranke/kleddamag': str(native),
        '/root/kleddamag': str(native),
        '/root/superhart': str(ff/'superhart'),
        '/root/schranke': str(ff/'schranke'),
        local+'/tbnb_f9_c4': str(ff/'schranke/data/tbnb_f9_c4'),
        local+'/tbnb_f10_c3': str(ff/'schranke/data/tbnb_f10_c3'),
        local: str(ff/'schranke/code'),
    }
    (work/'path_map.json').write_text(json.dumps(aliases, indent=2)+'\n')
    replacements = dict(aliases)
    replacements.update({
        local+'/.venv/bin/python3': python,
        '/root/schranke/.venv/bin/python3': python,
        '/opt/homebrew/bin/node': shutil.which('node') or 'node',
    })
    changes = []
    for path in runtime.rglob('*'):
        if path.suffix not in {'.py','.js','.mjs','.sh'} or not path.is_file(): continue
        original = path.read_text(); text = original
        for old,new in sorted(replacements.items(), key=lambda item:-len(item[0])):
            text = text.replace(old,new)
        if text != original:
            path.write_text(text)
            changes.append(dict(path=str(path.relative_to(runtime)), source_sha256=hashlib.sha256(original.encode()).hexdigest(), runtime_sha256=sha(path)))
    # Same relative links as the target sessions; all point inside this runtime.
    for folder in ['ft_f9_c4','ft_f10_c3r1','ft_f10_c3r2']:
        for name in ['code','tools','data','burns']:
            path = ff/'schranke'/folder/name
            path.symlink_to('../'+name, target_is_directory=True)
    for name in ['tmp','pycache','numba_cache','results']:
        (work/name).mkdir(exist_ok=True)
    compat = PACKAGE/'tools/compat'
    q = shlex.quote
    env = '\n'.join([
        '# Generated cloud environment; source this file before using copied tools.',
        'export CLOUD_WORK='+q(str(work)),
        'export CLOUD_RUNTIME='+q(str(runtime)),
        'export CLOUD_PATH_MAP='+q(str(work/'path_map.json')),
        'export CLOUD_PACKAGE='+q(str(PACKAGE)),
        'export PY='+q(python),
        'export S='+q(str(ff/'superhart')),
        'export KLEDDAMAG_SRC='+q(str(native/'bounds/4.66001/global_src')),
        'export PYTHONPATH='+q(str(compat)+':'+str(native/'bounds/4.66001/global_src'))+'${PYTHONPATH:+:$PYTHONPATH}',
        'export NODE_OPTIONS='+q('--require '+str(compat/'node_paths.cjs'))+'${NODE_OPTIONS:+ $NODE_OPTIONS}',
        'export PYTHONPYCACHEPREFIX='+q(str(work/'pycache')),
        'export NUMBA_CACHE_DIR='+q(str(work/'numba_cache')),
        'export TMPDIR='+q(str(work/'tmp')),
        'export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMBA_NUM_THREADS=1',
        'export LP_SOLVER=simplex CHECK_SAFETY=1e-5 LP_TUNE=1 TB_WIDTHS=1/1500 THM_LIBS=0',
        '# HiGHS additionally needs setOptionValue("threads", 1) in each LP instance.',
        'export EARLY_OPEN=0 EARLY_MARGIN=0 NODE_STRIDES=16,4,1',
        'unset SHADOW_LIB SHADOW_KIND',
        'cloud_use_superhart() { export S="$CLOUD_RUNTIME/phase2/F/superhart"; cd "$S"; }',
        'cloud_use_tree() { case "$1" in ft_f9_c4|ft_f10_c3r1|ft_f10_c3r2) export S="$CLOUD_RUNTIME/phase2/F/schranke/$1"; cd "$S";; *) return 2;; esac; }',
        ''
    ])
    (work/'env.sh').write_text(env)
    report = dict(status='PASS_SNAPSHOT_EXTRACTION_AND_PATH_RELOCATION', mathematical_replay=False, snapshot_manifest_sha256=sha(PACKAGE/'SNAPSHOT_MANIFEST.json'), verified_files=len(manifest['files']), runtime=str(runtime), filename_relocations=changes)
    (work/'PREPARE_REPORT.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ['status','mathematical_replay','verified_files','runtime']}))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--work-dir', type=Path, default=PACKAGE/'work')
    parser.add_argument('--python', default=sys.executable)
    args = parser.parse_args()
    python = args.python if os.path.isabs(args.python) else shutil.which(args.python)
    if not python:
        raise SystemExit('Python interpreter not found')
    prepare(args.work_dir, os.path.abspath(python))
