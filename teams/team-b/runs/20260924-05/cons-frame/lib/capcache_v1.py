"""cons-frame permutation-safe capacity cache and canonical-labelling classification, version capcache_v1
(own code; Python stdlib only).  CLASSIFICATION ONLY (floats with stated tolerances); proves nothing, excludes nothing.

Repairs the census_v1 CAPCACHE defect (non-author check teams/team-b/runs/20260924-05/cons-check-cons-frame/CHECK.md,
finding N1).  census_v1.py keyed its capacity cache on the SORTED squares rounded to 1e-3 (a label-free key), but the
cached block stores ORDER-DEPENDENT square indices (interior_axis, relocatable_tilted, core_after_relocation) of the
labelling that happened to be computed first.  A relabelled configuration therefore received indices that name
different physical squares (V2a-S971 inherited S971P's core and dropped the wrong square).  The 1e-3 rounding also
merged physically different configurations (V2a-S971 and S971P differ by up to 1e-8), so even the label-free part of a
cached block could come from a neighbouring configuration.

capcache_v1 (frame_geom_v1.py is NOT changed; it was used by the completed census):
  1. Canonical labelling.  perm = argsort of the squares by the exact float key (x, y, remainder(theta, pi/2), theta);
     canon[k] = sqs[perm[k]].  If two squares have identical keys the labelling is AMBIGUOUS: the result is computed on
     the caller's labelling, flagged 'ambiguous', and never cached.
  2. Every classification (capacity_classify_float and classify_float of frame_geom_v1) is computed on the canonical
     labelling, so index-order tie-breaks inside frame_geom_v1 ('first relocatable t in index order', 'lowest index
     among equally near relocations') are decided by the physical configuration, not by the caller's labels.
  3. Cache key = (L, canon) with EXACT floats (no rounding).  A hit happens only for an exact relabelling or an exact
     duplicate; physically different configurations never share an entry.
  4. The cached block stores canonical indices together with the canonical squares and L.  Every use maps the indices
     back through perm after VERIFYING L and sqs[perm[k]] == canon[k] exactly for every k; any mismatch raises
     PermutationMismatch (a wrong permutation, or a cache entry that does not belong to this configuration).
  5. The set of result keys is checked against the known label-free / index-valued fields; an unknown field raises
     (so a future change of frame_geom cannot add an unmapped index field silently).
"""
import hashlib
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frame_geom_v1 as G  # noqa: E402

VERSION = 'capcache_v1'

# capacity_classify_float result fields
CAP_INDEX_LIST_FIELDS = ('interior_axis', 'relocatable_tilted', 'core_after_relocation')
CAP_LABEL_FREE_FIELDS = ('n_tilted', 'n_axis', 'G_T', 'frame_complete', 'f_min', 'vectors', 'f_max', 'representative', 'tilt_deg')
# classify_float result fields
CL_LABEL_FREE_FIELDS = ('f', 'k', 'axis_total', 'counts', 'corners', 'words', 'core_fold_deg', 'f_reloc_greedy')
CL_INDEX_FIELDS = ('frame', 'word_squares', 'reloc_single', 'reloc_greedy', 'reloc_cfg')


class PermutationMismatch(Exception):
    """Raised when a permutation does not map the caller's squares onto the cached canonical squares exactly."""


def sq_key(s):
    x, y, t = s
    return (x, y, math.remainder(t, math.pi / 2), t)


def canonical_perm(sqs):
    """Returns (perm, ambiguous).  canon[k] = sqs[perm[k]]."""
    keys = [sq_key(s) for s in sqs]
    perm = sorted(range(len(sqs)), key=lambda i: (keys[i], i))
    ambiguous = any(keys[perm[k]] == keys[perm[k + 1]] for k in range(len(perm) - 1))
    return perm, ambiguous


def key_digest(L, canon):
    h = hashlib.sha256()
    h.update(repr((L,) + tuple(tuple(s) for s in canon)).encode())
    return h.hexdigest()


def verify_perm(L, sqs, perm, L_c, canon):
    """Exact check that perm maps the caller's configuration onto the canonical one; raises PermutationMismatch."""
    if len(perm) != len(sqs) or sorted(perm) != list(range(len(sqs))):
        raise PermutationMismatch('not a permutation of range(%d)' % len(sqs))
    if L != L_c:
        raise PermutationMismatch('side differs: %r != %r' % (L, L_c))
    for k, i in enumerate(perm):
        if tuple(sqs[i]) != tuple(canon[k]):
            raise PermutationMismatch('square %d (canonical slot %d) differs: %r != %r' % (i, k, tuple(sqs[i]), tuple(canon[k])))


def _check_fields(res, allowed):
    unknown = set(res) - set(allowed)
    if unknown:
        raise ValueError('unmapped result fields %s' % sorted(unknown))


def map_capacity(block, perm):
    """Canonical-index capacity block -> caller-index block (perm[c] = caller index of canonical square c)."""
    _check_fields(block, CAP_INDEX_LIST_FIELDS + CAP_LABEL_FREE_FIELDS)
    out = {}
    for k, v in block.items():
        if k in CAP_INDEX_LIST_FIELDS:
            # set-valued fields sorted; relocatable_tilted keeps the relocation order (it is a sequence)
            out[k] = None if v is None else ([perm[c] for c in v] if k == 'relocatable_tilted' else sorted(perm[c] for c in v))
        else:
            out[k] = v
    return out


def map_classify(cl, perm):
    """Canonical-index classify_float result -> caller-index result."""
    _check_fields(cl, CL_INDEX_FIELDS + CL_LABEL_FREE_FIELDS)
    out = {k: cl[k] for k in CL_LABEL_FREE_FIELDS}
    out['frame'] = sorted(perm[c] for c in cl['frame'])
    out['word_squares'] = {w: [perm[c] for c in v] for w, v in cl['word_squares'].items()}  # order along the wall kept
    out['reloc_single'] = {str(perm[int(c)]): v for c, v in cl['reloc_single'].items()}
    out['reloc_greedy'] = [dict(m, square=perm[m['square']]) for m in cl['reloc_greedy']]
    cfg = [None] * len(perm)
    for c, s in enumerate(cl['reloc_cfg']):
        cfg[perm[c]] = s
    out['reloc_cfg'] = cfg
    return out


class CapCache:
    """Permutation-safe cache of frame_geom_v1.capacity_classify_float results."""

    def __init__(self):
        self.entries = {}
        self.stats = {'hit': 0, 'miss': 0, 'ambiguous': 0}

    def lookup(self, L, sqs):
        """Returns (block in the caller's labels, info)."""
        sqs = [tuple(s) for s in sqs]
        perm, amb = canonical_perm(sqs)
        if amb:
            self.stats['ambiguous'] += 1
            return G.capacity_classify_float(L, sqs), {'cache': 'ambiguous', 'perm': perm, 'key': None}
        canon = [sqs[i] for i in perm]
        dig = key_digest(L, canon)
        ent = self.entries.get(dig)
        if ent is None:
            ent = {'L': L, 'canon': canon, 'block': G.capacity_classify_float(L, canon)}
            self.entries[dig] = ent
            status = 'miss'
        else:
            status = 'hit'
        verify_perm(L, sqs, perm, ent['L'], ent['canon'])
        self.stats[status] += 1
        return map_capacity(ent['block'], perm), {'cache': status, 'perm': perm, 'key': dig}

    def lookup_with_entry(self, L, sqs, dig, perm):
        """Control helper: map entry `dig` to the caller's labels through `perm` (both chosen by the caller).
        Raises PermutationMismatch unless perm maps sqs exactly onto the entry's canonical squares."""
        ent = self.entries[dig]
        sqs = [tuple(s) for s in sqs]
        verify_perm(L, sqs, perm, ent['L'], ent['canon'])
        return map_capacity(ent['block'], perm)


def classify_canonical(L, sqs):
    """frame_geom_v1.classify_float computed on the canonical labelling and mapped back (not cached)."""
    sqs = [tuple(s) for s in sqs]
    perm, amb = canonical_perm(sqs)
    if amb:
        return G.classify_float(L, sqs), {'ambiguous': True, 'perm': perm}
    canon = [sqs[i] for i in perm]
    cl = G.classify_float(L, canon)
    verify_perm(L, sqs, perm, L, canon)
    return map_classify(cl, perm), {'ambiguous': False, 'perm': perm}


def physical(sqs, idx):
    """Label-free description of a set of squares of a configuration: the sorted tuple of their exact float tuples."""
    if idx is None:
        return None
    return tuple(sorted(tuple(sqs[i]) for i in idx))
