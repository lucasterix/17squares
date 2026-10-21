"""open_view.py -- (NEW, information only) list the open triples of si 166/168 from the
producer-side summaries, using status.py's logic.  Evidence is certs/verify.json only."""
import io, contextlib, sys, itertools
sys.argv = [sys.argv[0], "166"]    # status.py computes si 166 on import; output discarded
with contextlib.redirect_stdout(io.StringIO()):
    import status as S
RUN = S.RUN
for si in (166, 168):
    cells = RUN.elabeled_regions(S.pats[si])
    for ms in itertools.combinations_with_replacement(cells, 3):
        if any(S.sc(si, r, 1) and S.sc(si, r, -1) for r in ms):
            continue
        prs = [(ms[a], ms[b]) for a, b in ((0, 1), (0, 2), (1, 2))]
        if any(S.fam(si, p) == "closed" for p in prs) or S.fam(si, ms) == "closed":
            continue
        print(si, " ".join(RUN.reg_code(r) for r in ms), [S.fam(si, p) for p in prs])
