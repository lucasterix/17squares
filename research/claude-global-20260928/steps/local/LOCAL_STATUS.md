# Lokaler Lauf f=10,8 (Mac M5, 4 P-Kerne) – Zwischenstand 2026-09-28 ~17:10

Start 14:55, `cover_driver4.py 4 10,8 4 0`, KEEP=keep_orbits_v1.pkl, Kleddamag 57519bb (sha256 280af3d4… geprüft).

Offen zu Beginn: f=10 65/76, f=8 100/103 (14 bereits durch u12_none_2244 abgedeckt). Eigene Zertifikate bisher: **0**.

| Muster | Ergebnis | Detail |
|---|---|---|
| u10_none_0343 | not_excluded (selbst beendet) | obj 7.00000 ab it 10, Deckel bis 1080, it 95 |
| u10_none_0424 | lokal beendet (Regel: obj ≥ 6.98 flach ≥ 50 it) | obj 7.00000 ab it 10 bis it 100, keine check-Zeilen |
| u10_none_0334 | **not_excluded** nach 95 it, 7756 s | siehe unten |
| u10_none_1234 | läuft | obj 7.2300 flach, Deckel 360 |
| u10_none_1243, 1324, 1333 | laufen | obj 7.22–7.34 |

## Auffälligkeit bei u10_none_0334
obj bleibt über alle Deckel 120/360/1080/3240 bei 6.956185 (< 7, margin −0.0438). check-Surplus-Verlauf:
−0.020, −0.007, −0.005, −0.117, −0.006, −0.0017, −0.147, −0.067, **−0.0003** (it 39), −0.166, −0.080, −0.0038 (it 59), nach Deckel 360: −0.206, …,
nach Deckel 3240: **check it 94: surplus +0.00001** (mins [1.0, 173, 320, 438]) → trotzdem direkt „stalled“ und Endergebnis
`not_excluded`, finale Prüfung surplus −0.253. Der positive Check wurde offenbar nicht als ok gewertet (Schwelle in true_check?)
bzw. der Neusolve nach dem Stall ergab andere Gewichte. Frage an die Cloud: lohnt ein gezielter Nachlauf (z. B. anderer Seed,
höherer Deckel, mehr Iterationen im Endstadium), oder geht 0334 in die andere Behandlung?

Dateien: log_cd4_u10_*.txt, u10_none_0334_rows.pkl, u10_none_0343_rows.pkl, cover4_state_10_8.json.
Lokale Automatik: push_watch.sh (push bei neuem ucert), auto_prune.py (obige Abbruchregel).
