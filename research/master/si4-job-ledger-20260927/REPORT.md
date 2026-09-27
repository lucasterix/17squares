# RR-20260927-119: an exact conditional SI4 job-dependency ledger

27 September 2026. Baseline c6a9be978eab0156f89c67bef438db8145314e23.
No new released A/B commits. A030 and B016 remain unchanged and their starts
are unconfirmed. This is the bounded master step earmarked in RR118.
**Category: Absicherung / technical dependency reconciliation. No new
packing exclusion, SI4 admission, or scalar improvement.**

## New checked information

The admitted twelve SI4 types give 364 unsigned three-type multisets.
Assigning all eight signs and identifying repeated signed multisets yields
exactly 2600 targets. The new checker verifies equality of these two ways
of generating the target domain, so repeated types and opposite signs are
not accidentally discarded.

The round-2 records at cff8876fbd67862d0ec15985aa9881faf0eb2a80 contain
24 single, 152 pair and 73 triple jobs in the decoupled SI4 stream. Their
reported complete records comprise 6 singles, 140 pairs and 70 triples.
Taking those reports as provisional premises leaves exactly seven signed
targets, identical to the original non-author closure audit's residual set.
Adding the ten released round-3 PASS records at
1be0956d81204ec5c2e43305dadb2a8391a5b620 gives a covering key for every target.

An explicit deterministic assignment, preferring a smaller number of slots
and then a non-derived record, selects **204 distinct direct jobs**:
6 single, 132 pair and 66 triple jobs. Only seven of the ten new triple
files are needed; the three derived slot-permutation copies are not selected.
This is a particular checked sufficient selection, not a claim of optimal
set-cover size. Every target and its assigned job is recorded in
DEPENDENCY_LEDGER.json.

The key extra dependency is retained: a pair/triple job certifies only the
product of its signed single F-domains. Therefore the 18 other partial single
certificates and their exact partitions are still needed. The full input
ledger has **222 jobs: 24 singles, 132 pairs, 66 triples**, with 215 from
round 2 and seven new round-3 jobs. Partial singles are not silently promoted
to complete single exclusions.

## Why the conditional consumer is correct

For an actual packing, the admitted interface assigns the three tilted
squares one of these signed type multisets. Each square's angle is in the
closed single domain. If it is outside the corresponding residual F-set,
the valid single certificate and exact partition would already exclude it.
Otherwise all three angles lie in their F-sets. Take the ledger's assigned
nonempty signed submultiset. Accepted slot covariance permits a bijection
onto the corresponding job slots, including repeated types. Valid complete
coverage and arithmetic for that job would exclude its F-product. This
proves the implication from validity of the listed inputs to SI4 exclusion.
It does not establish those unadmitted input premises.

## Evidence and provenance, without promotion

The producer and independent closure implementations were read in full.
The new ledger imports neither one. It reads only extracted JSON execution
records, pinned manifests, the admitted type interface and a small cached
triple summary. The extraction retains all 411 relevant rows, including
supplementary records, with immutable source commits, full-blob digests,
original line numbers and raw-line digests. Each extracted record was
checked against its original line before publication.

The source stream matters. The coupled log also contains seeded pair records.
The final checker deliberately follows the original closure's designated
source: kA_out for singles/pairs, kc_out for triples, with last-record
semantics only within that stream. It does not let later reading of the
coupled log overwrite a pair record and silently grant it a stronger input
binding. This was caught and corrected while developing the new ledger;
the frozen historical records and their mathematical verdicts are unchanged.

The ledger distinguishes the following evidence levels:

- 66 selected triple execution records contain certificate digests, and these
  agree with the corresponding immutable expected manifests. The 132 selected
  pair and 24 single records do not themselves contain that input digest.
- Only 12 of the 66 selected triple summary bodies are in the previously
  cached round-3 summary and can currently be compared with their execution
  record's summary digest. The other 54 bodies remain to be located and bound.
  An initial overly broad assumption that this cached summary contained all
  old triples was rejected by a missing-key check. The final ledger records
  that missing evidence rather than treating it as checked.
- 31 of the 222 selected certificate digests match members of the release
  whose bytes were already master-bound: 24 singles and seven new triples.
  These old byte checks are inherited, not repeated. The other 191 certificate
  input bindings are not supplied by that particular release.
- The old non-author audit reports agreement of kernels A and B. This ledger
  does not yet bind individual B records for the 222-input consumer and does
  not turn the aggregate historical statement into fresh master acceptance.

No certificate tree is executed here, no floating reported margin is used
as a proof, and no 293 MB archive or previous root partition is rechecked.
The exact new metadata/consumer check passes in under one second. Data that
carry no input digest remain marked accordingly, even if their verdict is PASS.

## Next bounded step and strategic relevance

Before another geometric run, locate the pinned missing round-2 summaries
and individual B evidence using their existing manifest paths and digests.
Begin with the required eight-leaf job

    mpairs_04_0e111e12-0e111e12_mm

whose expected certificate SHA-256 is
125ceba2393b6b32d5a53dc77b8dd1a2dad67b1e81fa7b6a30917bbfec7e248d.
Its designated A record is line 2510 of kA_out/mpairs.jsonl at the round-2
pin, with one box and one target. First reconcile source bytes, summary,
single F-inputs and the individual B record. If these are available, one
small fresh input-bound replay is a reasonable next admission step. A fresh
run of all 222 jobs is not authorized by this ledger. The ledger identifies
which historical jobs this particular consumer actually uses.

O4 / P0, P2, P8: a formerly broad dependency gap is now an exact list with
per-target coverage and per-input evidence levels. Full SI4/C14 admission,
k7 and OPT remain open. The conditional 189/190 number remains conditional.
Bounds are unchanged: 23099/5000 < s17 <= U.

A007 remains closed; revision 20 cites this master checkpoint only. A030 and
B016, all earlier pending/deferred reviews and construction STOP gates are
unchanged. No additional spawner or duplicated worker is needed.
