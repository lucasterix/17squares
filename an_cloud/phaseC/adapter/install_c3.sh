#!/bin/sh
# install_c3.sh CODE_DIR [--with-bnb2-hook]
# Copies leaf_ext.py and vendor/ into CODE_DIR (= research/claude-global-20260928/steps/code) and applies
# bnb_certify_ext.patch (and optionally bnb2_ext.patch) after checking the SHA-256 of the base files.
# Nothing else is touched.  Exit 0 on success.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
CODE=$1
HOOK=${2:-}
sha() { (command -v sha256sum >/dev/null 2>&1 && sha256sum "$1" || shasum -a 256 "$1") | cut -c1-64; }
BASE_CERT=3098d0a274a53a94acde3ddbda079aee9ce3dd29a2492be91550d7cb4a5980d9
NEW_CERT=389b0a932a2aa3d9981703f539f960f4187c5874cdfba17d5d242548a7454a21
BASE_BNB2=1a15bc0c3c4fca6ccbc349fb2adc73871423469742c836d780a6d8d9f7ebafbd
NEW_BNB2=285809230afebcf9c0539de9254b2539d4514f4d04ec35ae24dce2b5eac89317
[ "$(sha "$CODE/bnb_certify.py")" = "$BASE_CERT" ] || { echo "bnb_certify.py is not the expected base ($BASE_CERT)"; exit 2; }
if [ "$HOOK" = "--with-bnb2-hook" ]; then
  [ "$(sha "$CODE/bnb2.py")" = "$BASE_BNB2" ] || { echo "bnb2.py is not the expected base ($BASE_BNB2)"; exit 2; }
fi
[ ! -e "$CODE/vendor" ] || { echo "$CODE/vendor exists already"; exit 2; }
cp "$HERE/leaf_ext.py" "$CODE/leaf_ext.py"
cp -R "$HERE/vendor" "$CODE/vendor"
(cd "$CODE" && patch -p1 < "$HERE/bnb_certify_ext.patch")
[ "$(sha "$CODE/bnb_certify.py")" = "$NEW_CERT" ] || { echo "patched bnb_certify.py has an unexpected hash"; exit 3; }
if [ "$HOOK" = "--with-bnb2-hook" ]; then
  (cd "$CODE" && patch -p1 < "$HERE/bnb2_ext.patch")
  [ "$(sha "$CODE/bnb2.py")" = "$NEW_BNB2" ] || { echo "patched bnb2.py has an unexpected hash"; exit 3; }
fi
echo "c3-adapter installed in $CODE (set C3_CHECK_PY to a Python with python-flint>=0.9, mpmath, sympy[, numpy, highspy])"
