# Meldung nach CLOUD_DECISION Nachtrag 6: f10_c2 wieder über Tiefe 80

Zeit: 2026-09-29 16:36:54 UTC. Lauf: Hetzner, EARLY_SPLIT=0.25, tbnb.py mit tbnb_names (Nachtrag 5),
Teilbaum ab r.3.5.2.7.5.7.7.6.6.5.5.5.5.5.5.5.4.4.4.4.2.2.2.2.1.1.1.1.1.1.1.1.1.3.1.1.1.1.1.1.1.1.2.1.1.0 (Tiefe 46) am 29.09. 16:10 UTC verworfen.

Stand: max. Tiefe 91; Knoten, fertig, error, tiefste ID: 2888 1358 0 r.3.5.2.7.5.7.7.6.6.5.5.5.5.5.5.5.4.4.4.4.2.2.2.2.1.1.1.1.1.1.1.1.1.3.1.1.1.1.1.1.1.1.2.1.1.1.1.1.0.1.0.1.1.1.1.1.0.0.0.0.3.2.1.0.1.1.0.0.2.0.0.0.1.0.1.0.1.3.1.1.0.1.1.0.0.0.1.1.1.1.0

Daten: tbnb_f10_c2/{root.json,events.jsonl,lib/}, log_tbnb_f10_c2.txt. Der Lauf läuft unverändert weiter.

## Detail
- Tiefster Knoten: Tiefe 91, zweigt in Tiefe 45 vom am 16:10 UTC verworfenen Teilbaum ab (Nachbarast, nicht mitverworfen).
- Verworfener Teilbaum (Wurzel d=46) neu gerechnet: 1 Knoten, max. Tiefe 46.
- Ergebnisse seit Neustart (EARLY_SPLIT=0.25): 270, davon in Tiefe ≥ 62: 261.

Pfad des tiefsten Knotens (jede 3. Ebene ab Tiefe 43):

| Tiefe | Status | M | need | Teilung | secs | gerechnet |
|---:|---|---:|---:|---|---:|---|
| 43 | split | 3.2751 | 3 | [0, 't', 621] | 77 | vor Neustart |
| 46 | split | 3.1146 | 3 | [8, 't', 386] | 53 | vor Neustart |
| 49 | split | 3.0580 | 3 | [11, 't', 290] | 46 | vor Neustart |
| 52 | split | 3.0642 | 3 | [1, 'y', '339/256'] | 47 | vor Neustart |
| 55 | split | 3.0743 | 3 | [12, 't', 123] | 79 | vor Neustart |
| 58 | split | 3.0564 | 3 | [9, 'y', '611/512'] | 60 | vor Neustart |
| 61 | split | 3.0636 | 3 | [3, 'x', '1/2'] | 404 | EARLY_SPLIT=0.25 |
| 64 | split | 7.6667 | 3 | [2, 'x', '1089/512'] | 11 | EARLY_SPLIT=0.25 |
| 67 | split | 8.0000 | 3 | [8, 'y', '205/512'] | 13 | EARLY_SPLIT=0.25 |
| 70 | split | 8.0000 | 3 | [1, 'y', '205/512'] | 12 | EARLY_SPLIT=0.25 |
| 73 | split | 8.0000 | 3 | [4, 'y', '67/256'] | 11 | EARLY_SPLIT=0.25 |
| 76 | split | 8.0000 | 3 | [4, 'y', '1267/1024'] | 12 | EARLY_SPLIT=0.25 |
| 79 | split | 4.0000 | 3 | [0, 'x', '17/16'] | 13 | EARLY_SPLIT=0.25 |
| 82 | split | 4.0000 | 3 | [9, 'x', '219/128'] | 12 | EARLY_SPLIT=0.25 |
| 85 | split | 5.0000 | 3 | [3, 'x', '661/512'] | 62 | EARLY_SPLIT=0.25 |
| 88 | split | 6.0000 | 3 | [0, 'x', '923/512'] | 15 | EARLY_SPLIT=0.25 |
| 91 | offen | - |  | None | 0 |  |

**Befund:** Auch mit EARLY_SPLIT=0.25 springt M ab Tiefe ≈ 62 auf glatte Werte weit über need (z. B. 5,0 / 8,0 bei need 3), Knoten in ≈ 10 s geteilt. Da M ≫ need + 0,25, greift der frühe Abbruch trotzdem sofort. Das stützt Nachtrag 5, Möglichkeit (b): Relaxation in dieser Region zu schwach, sobald die Knoten in Einzelklassen zerfallen; V1 war eher Beschleuniger als Ursache.

**Achtung:** Mit tbnb_names (Nachtrag 5) stoppt kein Dateinamen-Fehler mehr den Ast – er kann unbegrenzt weiter abtauchen und bindet zunehmend Worker von c2. Entscheidung nötig: weiterlaufen lassen, Teilbaum erneut verwerfen, c2 pausieren oder andere Behandlung der Region.
