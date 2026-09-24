# Team B run 20260924-07 — wave 14 (queue revision 22)

Receipt: `INTAKE.json` (source `7779d0f`, queue revision 22; revisions 20-21 are
covered by this receipt). Planning boundary: every wave-13 worker has delivered
except RETRO, which continues unchanged under workflow `wf_5dc58da1-f5f`.
- Master admitted ORIENTATION-PATH, the fixed-input Q4 implementation (with our R1
  repair applied in v2), JOINT-CEILING, WALL-ADAPTIVE-CORE, SHORT-NEIGHBOUR and
  S1J-78 (restricted).
- Bounds are unchanged: 461300/99853 < s_17 <= U.

## Launched now (one workflow)

| Worker | Task | Prompt | Adversary |
|---|---|---|---|
| `iface` stage 1 | B-20260924-011 rev 1 | `prompts/iface.md` | `iface-adv` (`prompts/adversaries.md`) |
| `iface` stage 2 | B-20260924-011 rev 2 | `prompts/iface-notch.md` | `iface-notch-adv` |
| `bit-audit` | B-20260924-010 rev 5 (lower priority, bounded) | `prompts/bit-audit.md` | `bit-audit-check` |

Stage 1 of `iface` must expose its own mechanism before it may read the
NOTCH/centre-star material. This is the master's independence requirement. Stage 2
compares with NOTCH and derives one availability/aggregation statement for forced
rectangles (k = 7 explicit), or an exact obstruction. Team A owns the NOTCH audit.

Not launched (queue): the H16W*(107/100) prefix census and its 1150 s replacement
(not authorized); any TLS, LP, skeleton or FD2 restart; K7 reopening.

## Construction track record

Ten formulations, no L < U. RETRO (n = 28 known-answer calibration) is running.
Its first attempt stalled for about 1.5 h inside a built-in-browser call while the
browser pane was hidden, and resumed after a spawner browser action. No blocker.
Launched as workflow run `wf_2f641b79-9ed`.
