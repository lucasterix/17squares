"""Focused rejection controls for the new summary-membership checker."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import tempfile

BASE = Path(__file__).resolve().parent


def main():
    cases = (
        ("outside-cut", "Point outside true cut"),
        ("inside-cut-outside-open", "Point not strictly in an open leaf"),
        ("wrong-box-count", "Classification count differs"),
        ("missing-summary", "All merged summary types present"),
        ("altered-summary", "Local digest"),
    )
    for name, expected in cases:
        with tempfile.TemporaryDirectory(prefix="17squares-summary-mutant-") as tmp:
            dest = Path(tmp) / "package"
            shutil.copytree(BASE, dest, ignore=shutil.ignore_patterns("__pycache__"))
            path = dest / "inputs/cut3-result.json"
            data = json.loads(path.read_text())
            orbit = data["orbits"]["L1:moving:111"]
            first = next(iter(orbit["classes"].values()))
            if name == "outside-cut":
                first["V_singles_only"]["witness_m"][0] = "0"
            elif name == "inside-cut-outside-open":
                first["V_singles_only"]["witness_m"][0] = "1/10"
            elif name == "wrong-box-count":
                next(iter(orbit["jobs"].values()))["removed"] += 1
            elif name == "missing-summary":
                acq_path = dest / "ACQUISITION.json"
                acq = json.loads(acq_path.read_text())
                acq["members"].pop()
                acq_path.write_text(json.dumps(acq))
            else:
                entry = next((dest / "release-inputs").glob("*.gz"))
                entry.write_bytes(entry.read_bytes() + b"tampered")
            path.write_text(json.dumps(data))
            result = subprocess.run([sys.executable, "-B", str(dest / "check_open_membership.py")],
                                    capture_output=True, text=True, timeout=55)
            if result.returncode == 0 or expected not in result.stderr:
                raise RuntimeError("Mutation did not fail as intended: " + name + "\n" + result.stderr)
            print(name + ": rejected (" + expected + ")")
    print("Five targeted mutation controls PASS")


if __name__ == "__main__":
    main()
