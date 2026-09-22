# anglebox2 -- certified excluded angle box of nonzero width

STATUS: IN PROGRESS (checkpoint created in first actions; updated after every result)

WORKDIR: /Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/anglebox2

## Plan (initial)
1. Lemma SAT: exact separating-axis form of the pair disjunction (8 branches, single
   scalar threshold rho_ij = (1 + w(theta_j - theta_i))/2).
2. Lemma BOX: box-robust multiplier bound (steering note B) sharpened with
   angle-dependent centre half-widths.
3. Branch coverage: proof by cases over the disjunction tree; min over LEAVES of
   per-leaf LOWER BOUNDS (never a min of constraint functions, never an intersection).
4. Validation V1: n=2, complete cover of the whole angle square, target s_2 = 2.
5. Validation V2: axis-parallel corner vs the proved 1 + 4/w(delta).
6. Main: explicit 17-dim angle box of nonzero width + complete branch coverage.
7. Ceiling: how large c(B) can be for a certificate using only k of the 17 squares.

## Log
- [start] workdir created; steering B and candidate data read.
