"""Explicit network acquisition only. Offline checks never call this script.

Fetch only eight tar members by HTTP Range through authenticated gh. Derived
offsets are an optimization, not trusted evidence: tar headers, lengths and
every member digest must match the immutable Git manifest. The entire tar
digest is metadata, not independently verified by this selective acquisition.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import gzip
import hashlib
import json
import subprocess
import tarfile

BASE = Path(__file__).resolve().parent
PREFIX = "teams/team-a/runs/20260923-03/c14r2-merge/"
API = "repos/lucasterix/17squares/releases/assets/586008196"


def main():
    manifest = json.loads((BASE / "inputs/merge-manifest.json").read_text())
    files = manifest["certs"]["files"]
    sizes = {v["origin"]: v["bytes"] for v in files.values()}
    sizes.update({PREFIX + "certs/" + k: v["bytes"] for k, v in files.items()})
    order = [line.split("  ", 1) for line in
             (BASE / "inputs/release-files.txt").read_text().splitlines()]
    targets, offset = [], 0
    for digest, name in order:
        if name not in sizes:
            break  # later verifier outputs are outside this acquisition
        info = tarfile.TarInfo(name)
        info.size, info.mtime = sizes[name], 0
        header_length = len(info.tobuf(format=tarfile.PAX_FORMAT))
        if name.endswith("_summary.json"):
            if header_length != 512:
                raise ValueError("Unexpected summary header layout")
            if files[Path(name).name]["sha256"] != digest:
                raise ValueError("Git manifests disagree")
            targets.append((name, offset, sizes[name], digest))
        offset += header_length + 512 * ((sizes[name] + 511) // 512)
    if len(targets) != 8:
        raise ValueError("Expected exactly eight merged summaries")
    out = BASE / "release-inputs"
    out.mkdir(exist_ok=True)

    def acquire(row):
        name, start, size, digest = row
        stop = start + 512 + size - 1
        result = subprocess.run(
            ["gh", "api", API, "-H", "Accept: application/octet-stream",
             "-H", f"Range: bytes={start}-{stop}"],
            capture_output=True, check=True, timeout=55)
        block = result.stdout
        if len(block) != size + 512:
            raise ValueError("Range response has wrong length")
        info = tarfile.TarInfo.frombuf(block[:512], "utf-8", "strict")
        if info.name != name or info.size != size or not info.isfile():
            raise ValueError("Unexpected tar member")
        raw = block[512:]
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("Released member hash mismatch")
        compressed = gzip.compress(raw, mtime=0)
        path = out / (Path(name).name + ".gz")
        path.write_bytes(compressed)
        return dict(member=name, range_start=start, range_end=stop,
                    uncompressed_bytes=size, sha256=digest,
                    local_path=str(path.relative_to(BASE)),
                    compressed_sha256=hashlib.sha256(compressed).hexdigest())

    with ThreadPoolExecutor(max_workers=2) as executor:
        records = list(executor.map(acquire, targets))
    record = dict(asset_api=API,
                  release="team-a-c14r2-20260924",
                  asset_name="team-a-c14r2-certs-20260924.tar",
                  reported_asset_bytes=802375680,
                  reported_asset_sha256="fcc1dd984cc5da7d18c7dddf0048f9c9fd138151953ecc479814b4fea760de86",
                  full_asset_digest_independently_checked=False,
                  all_selected_member_digests_checked=True,
                  fetched_bytes=sum(r["uncompressed_bytes"] + 512 for r in records),
                  members=records)
    (BASE / "ACQUISITION.json").write_text(json.dumps(record, indent=2) + "\n")
    print("Selected release members: 8/8 headers, lengths and hashes PASS")
    print("Fetched bytes:", record["fetched_bytes"])
    print("Full tar digest not checked; no certificate leaf proof replayed here.")


if __name__ == "__main__":
    main()
