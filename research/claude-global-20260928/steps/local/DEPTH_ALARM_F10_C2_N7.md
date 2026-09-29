# Meldung nach CLOUD_DECISION Nachtrag 7: f10_c2 trotz Fix wieder über Tiefe 80

Zeit: 2026-09-29 17:26:36 UTC. Lauf: Hetzner, EARLY_SPLIT=0.05, capped_lp mit Fix (Nachtrag 7), tbnb_names (Nachtrag 5); prune_it0 am 29.09. 16:55 UTC;
Teilbaum ab r.3.5.2.7.5.7.7.6.6.5.5.5.5.5.5.5.4.4.4.4.2.2.2.2.1.1.1.1.1.1.1.1.1.3.1.1.1.1.1.1.1.1.2.1.1.0 (Tiefe 46) am 29.09. 16:10 UTC verworfen.

Stand: max. Tiefe 81; Knoten, fertig, error, tiefste ID: 2806 1286 0 r.3.5.2.7.5.7.7.6.6.5.5.5.5.5.5.5.4.4.4.4.2.2.2.2.1.1.1.1.1.1.1.1.1.3.1.1.1.1.1.1.1.1.2.1.1.1.1.1.0.1.0.1.1.0.0.0.1.1.0.1.0.0.0.0.2.0.0.1.0.1.0.0.0.0.0.0.2.0.0.0.0

Daten: tbnb_f10_c2/{root.json,events.jsonl,lib/}, log_tbnb_f10_c2.txt. Der Lauf läuft unverändert weiter.

## Detail
- Tiefster Knoten: Tiefe 81, zweigt in Tiefe 45 vom am 16:10 UTC verworfenen Teilbaum ab (Nachbarast, nicht mitverworfen).
- Verworfener Teilbaum (Wurzel d=46) neu gerechnet: 1 Knoten, max. Tiefe 46.
- Ergebnisse seit Neustart mit Fix (Nachtrag 7): 136, davon in Tiefe ≥ 62: 136.

Pfad des tiefsten Knotens (jede 3. Ebene ab Tiefe 43):

| Tiefe | Status | M | need | Teilung | secs | gerechnet |
|---:|---|---:|---:|---|---:|---|
| 43 | split | 3.2751 | 3 | [0, 't', 621] | 77 | vor Fix |
| 46 | split | 3.1146 | 3 | [8, 't', 386] | 53 | vor Fix |
| 49 | split | 3.0580 | 3 | [11, 't', 290] | 46 | vor Fix |
| 52 | split | 3.0642 | 3 | [1, 'y', '339/256'] | 47 | vor Fix |
| 55 | split | 3.0664 | 3 | [0, 'y', '205/512'] | 51 | vor Fix |
| 58 | split | 3.0737 | 3 | [2, 'x', '205/512'] | 69 | vor Fix |
| 61 | split | 3.0544 | 3 | [3, 'y', '307/512'] | 76 | vor Fix |
| 64 | split | 3.0507 | 3 | [11, 't', 310] | 68 | nach Fix (N7) |
| 67 | split | 3.0516 | 3 | [6, 't', 123] | 90 | nach Fix (N7) |
| 70 | split | 3.0554 | 3 | [4, 'x', '347/256'] | 86 | nach Fix (N7) |
| 73 | split | 3.0531 | 3 | [9, 'y', '205/512'] | 99 | nach Fix (N7) |
| 76 | split | 3.0501 | 3 | [11, 'y', '147/256'] | 96 | nach Fix (N7) |
| 79 | split | 2.0527 | 2 | [6, 'x', '549/256'] | 81 | nach Fix (N7) |

Lauf mit capped_lp-Fix aus Nachtrag 7 (früher Abbruch nur bei Optimal), EARLY_SPLIT=0.05, it-0-Teilbäume am 29.09. 16:55 UTC entfernt.
