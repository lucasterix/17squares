#!/usr/bin/env bash
# Builds g4b's C++17 bisector checkers with EXACTLY g4b's flags:  -std=c++17 -O2 -ffp-contract=off
#   (verified: with Apple clang 21.0.0 / arm64 these flags reproduce g4b's binaries checker/check_l3_bf_far and
#    checker/check_l3_bf bit for bit, SHA-256 415d8d8a... and cdc0547d...).
# Rounding: the checkers never call fesetround; they round outward with nextafter() on round-to-nearest results and
#   refuse to run (exit 9) unless fegetround() == FE_TONEAREST; kappa constants and a trig self-test are checked at start.
#   -> no -frounding-math (g4b did not use it). -ffp-contract=off forbids FMA contraction (clang's default on arm64 is 'on').
#   Do not add or change flags (no -O3, no -ffast-math, no -march=native).
# The compiler is run inside build/ with a relative output name: on macOS an absolute -o path changes the Mach-O
#   metadata (UUID / ad-hoc signature), not the code; this way the binaries are bit-identical to g4b's on the same toolchain.
# usage:  build.sh                     -> build/check_l3_bf_far  (1-deg far cells of [10,80]^2; source unchanged)
#         build.sh local NAME T G NT NG -> build/check_l3_bf_NAME (quarter slabs [T/4,(T+NT)/4] x [G/4,(G+NG)/4] x 32
#                                          frame orthants; compile-time domain via -D, as g4b's source provides)
# env: CXX (default: clang++ if present, else g++, else c++)
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="$ROOT/code/checker"
OUT="$ROOT/build"
mkdir -p "$OUT/.tmp"
export TMPDIR="$OUT/.tmp"      # compiler temporaries stay inside build/ (no effect on the binary)
if [ -z "${CXX:-}" ]; then
  for c in clang++ g++ c++; do if command -v "$c" >/dev/null 2>&1; then CXX="$c"; break; fi; done
fi
[ -n "${CXX:-}" ] || { echo "no C++ compiler found (need a C++17 compiler: clang++ or g++)" >&2; exit 2; }
FLAGS=(-std=c++17 -O2 -ffp-contract=off)
hash256() { python3 -c 'import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$1" 2>/dev/null \
            || shasum -a 256 "$1" 2>/dev/null | cut -d" " -f1 || sha256sum "$1" | cut -d" " -f1; }
info() { echo "$1 | CXX=$CXX | $("$CXX" --version 2>&1 | head -n 1) | flags ${FLAGS[*]} $2 | sha256 $(hash256 "$OUT/$1")" >> "$OUT/BUILD_INFO.txt"; }
mode="${1:-far}"
case "$mode" in
  far)
    ( cd "$OUT" && "$CXX" "${FLAGS[@]}" -o check_l3_bf_far "$SRC/check_l3_bf_far.cpp" )
    info check_l3_bf_far ""
    echo "built $OUT/check_l3_bf_far"
    ;;
  local)
    [ $# -eq 6 ] || { echo "usage: build.sh local NAME T_LO_Q4 G_LO_Q4 NT_V NG_V" >&2; exit 2; }
    name="$2"; D=(-DT_LO_Q4="$3" -DG_LO_Q4="$4" -DNT_V="$5" -DNG_V="$6")
    ( cd "$OUT" && "$CXX" "${FLAGS[@]}" "${D[@]}" -o "check_l3_bf_$name" "$SRC/check_l3_bf.cpp" )
    info "check_l3_bf_$name" "${D[*]}"
    echo "built $OUT/check_l3_bf_$name (t in [$3/4, ($3+$5)/4], g in [$4/4, ($4+$6)/4])"
    ;;
  *) echo "usage: build.sh [far | local NAME T G NT NG]" >&2; exit 2 ;;
esac
