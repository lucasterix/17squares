"""Portable successor to the frozen SI20 admission entry point (P10).

Only the closure child's relative *pin keys* use POSIX separators. Frozen
source, SHA-256 checks, arithmetic, recorded verdicts and coverage stay intact.
No geometric leaf replay is performed. Use Python without -O.
"""
import hashlib
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "research/master/si20-admission-20260924"
KERNEL_REL = "inputs/teams/team-a/runs/20260924-04/si20-kernel-check/"
SOURCE_PINS = {'check_admission.py': 'c9c0ad58a1b9c63522addd2036b8a68bd7609ad8f4bbb7389acf82e4ea172d08',
 'inputs/teams/team-a/runs/20260924-04/si20-kernel-check/sk_closure.py': '47b9694b255fe828009e8966ea325489cea00bfe0be90b7260885463725e6826',
 'inputs/teams/team-a/runs/20260924-04/si20-kernel-check/sk_verify.py': 'f277572b8f1656da5f8431952d8296d50f72167387606135f3af9c4e487b56dd',
 'inputs/teams/team-a/runs/20260924-04/si20-kernel-check/sk_strong.py': 'bf870c8c082f1f1a5f2922d5e4fdc1c29a858a7e0555294806505ed473ba20fe',
 'inputs/teams/team-a/runs/20260924-04/si20-kernel-check/kernel/kc_coupled.py': '7d1d146aad8ef404e073ca4d19b006e17280f65bfaaf90235fcdc42f050ad112',
 'inputs/teams/team-a/runs/20260924-04/si20-kernel-check/kernel/xa_lib.py': '310460499e07bb528a489c9d316baf0ed386f41ee768a04204149e64f8e57f9b',
 'inputs/teams/team-a/runs/20260924-04/si20-kernel-check/INPUTS_SHA256.txt': '645a766c15237cf00b726da6c79cf6c5fb71a98a41cac9932eb353d5c0096c8f'}


def posix_pin_key(relative):
    """Normalize separators only: case and parent components stay significant."""
    return relative.replace("\\", "/")


def check_sources():
    if not __debug__:
        raise RuntimeError("Keep assertions enabled; do not use python -O.")
    for relative, expected in SOURCE_PINS.items():
        data = (PACKAGE / relative).read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
            raise RuntimeError("frozen SI20 source changed: " + relative)


def load_frozen(name, relative):
    spec = importlib.util.spec_from_file_location(name, PACKAGE / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def closure_main(arguments):
    module = load_frozen("_si20_p10_closure", KERNEL_REL + "sk_closure.py")
    # A module-local facade; never replace os.path.relpath process-wide.
    path_facade = SimpleNamespace(**vars(os.path))
    path_facade.relpath = lambda path, start: posix_pin_key(os.path.relpath(path, start))
    os_facade = SimpleNamespace(**vars(os))
    os_facade.path = path_facade
    module.os = os_facade
    sys.argv = [str(PACKAGE / KERNEL_REL / "sk_closure.py"), *arguments]
    module.main()


def admission_main():
    module = load_frozen("_si20_p10_admission", "check_admission.py")
    expected_script = PACKAGE / KERNEL_REL / "sk_closure.py"

    def run_closure(command, **kwargs):
        if (len(command) < 4 or command[0] != sys.executable
                or Path(command[1]).resolve() != expected_script.resolve()):
            raise RuntimeError("unexpected SI20 admission subprocess")
        return subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), "--closure", *command[2:]],
            **kwargs,
        )

    module.subprocess = SimpleNamespace(run=run_closure)
    module.check()


def main():
    check_sources()
    if len(sys.argv) == 1:
        admission_main()
    elif sys.argv[1] == "--closure" and len(sys.argv) >= 4:
        closure_main(sys.argv[2:])
    else:
        raise SystemExit("usage: si20_admission_portable.py [--closure VERDICTS CLOSURE SHARDS...]")


if __name__ == "__main__":
    main()
