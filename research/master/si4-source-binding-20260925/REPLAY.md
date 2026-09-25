# Reproduction of the bounded source/domain checks

No mathematical tree replay is performed by this package. The large pinned
release is intentionally not committed. Download it once into a master-owned
cache, independently verify the complete SHA-256 and every member hash against
ASSET_BINDING.json, and safely extract only the 51 regular members preserving
their paths. Expected whole asset size: 293509120 bytes.

Repository release: team-a-c14r3-si4-20260925
Asset: team-a-c14r3-si4-20260925.tar (GitHub asset id 586419847)
SHA-256: 3597551435b1337eaf9ad9a4e8820097c56ef17a28379f748869ad41ed964920

With this task's current local cache already present, no download is needed:

```
python3 research/master/si4-source-binding-20260925/check_domains.py --out /tmp/si4-domain-checks.json
```

For another extracted cache pass `--cache /absolute/path/to/members`.
Compare the resulting JSON with DOMAIN_CHECKS.json. Do not run python -O.
The checker rehashes the source files it actually consumes, including all ten
new compressed triples and all 24 singles. ASSET_BINDING.json records the
separate completed whole-archive and all-member digest check.

The older non-author scripts use worker-relative paths and dependencies; they
were read as source and were not executed against the master's mutable tree.
