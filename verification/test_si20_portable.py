"""P10 regression: pin-key portability and changed-input rejection, no leaf replay.

One positive recorded-admission/closed-union check (90 s cap), then bounded
negative checks (20 s each) in a disposable copy. No frozen file is edited.
"""
import hashlib
import json
import ntpath
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

import si20_admission_portable as adapter


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def main():
    started = time.monotonic()
    adapter.check_sources()
    package = adapter.PACKAGE
    pins_file = package / adapter.KERNEL_REL / "INPUTS_SHA256.txt"
    pins = {rel: digest for digest, rel in
            (line.split() for line in pins_file.read_text().splitlines())}
    prod = r"C:\MixedCase\17squares\c14-orbit20-2"
    old_misses = 0
    for key, digest in pins.items():
        windows_key = ntpath.relpath(ntpath.join(prod, key), prod)
        old_misses += pins.get(windows_key) != digest
        require(pins[adapter.posix_pin_key(windows_key)] == digest, key)
        require(adapter.posix_pin_key(key) == key, "POSIX key changed")
    require(len(pins) == old_misses == 68, "original Windows mismatch not reproduced")
    require(adapter.posix_pin_key(r"out\MiXeD.json") == "out/MiXeD.json", "case loss")
    require(adapter.posix_pin_key(r"..\out\x") == "../out/x", "parent path hidden")
    require("out/MiXeD.json" != adapter.posix_pin_key(r"out\mixed.json"), "case alias")

    # Same layout as run_checks.py; the wrapper's own root must be this copy.
    with tempfile.TemporaryDirectory(prefix="si20-p10-regression-") as tmp:
        root = Path(tmp)
        copied = root / package.relative_to(adapter.ROOT)
        shutil.copytree(package, copied, ignore=shutil.ignore_patterns("__pycache__"))
        runner = root / "verification/si20_admission_portable.py"
        runner.parent.mkdir(parents=True)
        shutil.copy2(Path(adapter.__file__), runner)
        command = [sys.executable, str(runner)]
        positive = subprocess.run(command, capture_output=True, text=True, timeout=90)
        require(positive.returncode == 0, positive.stdout + positive.stderr)
        result = json.loads(positive.stdout)
        expected = json.loads((package / "CHECKS.json").read_text())
        require(result == expected, "portable admission differs from frozen record")

        checks = []
        closure = [*command, "--closure", str(root / "verdicts.json"),
                   str(root / "closure.json"), str(copied / "master_shard0.jsonl"),
                   str(copied / "master_shard1.jsonl")]
        producer = copied / "inputs/teams/team-a/runs/20260923-04/c14-orbit20-2"
        header = producer / min(k for k in pins if k.endswith(".header.json"))
        mutations = [
            (header, b"\n", closure, "pinned bytes changed:", "changed_header_rejected"),
            (copied / adapter.KERNEL_REL / "INPUTS_SHA256.txt", b"\n", command,
             "frozen SI20 source changed:", "changed_pin_manifest_rejected"),
            (copied / adapter.KERNEL_REL / "sk_closure.py", b"\n", command,
             "frozen SI20 source changed:", "changed_closure_source_rejected"),
        ]
        for path, suffix, cmd, marker, label in mutations:
            original = path.read_bytes()
            try:
                path.write_bytes(original + suffix)
                failed = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
                require(failed.returncode != 0 and marker in failed.stderr, label)
                checks.append(label)
            finally:
                path.write_bytes(original)
        optimized = subprocess.run([sys.executable, "-O", str(runner)],
                                   capture_output=True, text=True, timeout=20)
        require(optimized.returncode != 0 and "Keep assertions enabled" in optimized.stderr,
                "optimized mode accepted")
        checks.append("optimized_mode_rejected")

    # Check hashes again instead of assuming the original tree was untouched.
    frozen = json.loads((package / "MANIFEST.json").read_text())["files"]
    for info in frozen:
        path = adapter.ROOT / info["path"]
        require(hashlib.sha256(path.read_bytes()).hexdigest() == info["sha256"],
                "frozen file changed: " + info["path"])
    print(json.dumps({
        "status": "P10_PORTABLE_REGRESSION_PASS",
        "platform": sys.platform,
        "native_windows_executed": sys.platform == "win32",
        "windows_keys": len(pins), "old_windows_key_failures_reproduced": old_misses,
        "negative_checks": checks,
        "positive_result_equals_frozen": True,
        "recorded_records": result["records"], "closed_angle_unions": result["closed_angle_unions"],
        "fresh_geometric_leaf_replays": 0,
        "frozen_manifest_members": len(frozen),
        "elapsed_seconds": round(time.monotonic() - started, 3),
    }, indent=2))


if __name__ == "__main__":
    main()
