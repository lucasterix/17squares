# Retrospektives Kostenaudit der letzten Welle

16 vorhandene gepaarte Replays wurden ohne neue Oracle-Läufe aus ihren Rohpfaden neu ausgewertet. Der Nenner enthält sämtliche bearbeiteten Pfade; ein nicht-INF-Blatt behält die alte Baseline-Tiefe als konzeptionellen Fallback. Dies korrigiert die Vergleichsmenge, liefert aber weder einen neuen globalen Suchbaum noch gemessene Laufzeit eines kombinierten Solvers.

| Replay | Pfade | Nicht-INF | Alter Tiefengewicht-Faktor | Unzensierter Faktor |
|---|---:|---:|---:|---:|
| e1_4645_rp_bases | 376 | 17 | 1.197 | 1.081 |
| e1_4645_rp_c3 | 63 | 1 | 6.254 | 5.179 |
| e1_4645_rp_lab | 180 | 44 | 2.583 | 1.088 |
| e1_4645_rp_lin | 60 | 14 | 1.125 | 1.122 |
| e1_4645_rp_xp | 376 | 95 | 3.010 | 3.949 |
| e1_U_rp_lab | 96 | 21 | 1.872 | 1.475 |
| e1_U_rp_xp | 121 | 27 | 1.168 | 1.502 |
| r0_4645_rp_lab | 29 | 20 | 1.550 | 4.981 |
| r0_4645_rp_xp | 31 | 21 | 0.609 | 1.308 |
| r0_U_rp_xp | 22 | 11 | 0.563 | 1.080 |
| r1_4645_rp_lab | 20 | 12 | 7.154 | 17.442 |
| r1_4645_rp_xp | 20 | 11 | 0.533 | 1.184 |
| r1_U_rp_xp | 13 | 8 | 1.543 | 3.994 |
| r4_4645_rp_lab | 25 | 11 | 0.749 | 1.321 |
| r4_4645_rp_xp | 28 | 11 | 3.727 | 6.105 |
| r4_U_rp_xp | 23 | 10 | 0.838 | 1.480 |

Faktoren >1 bedeuten niedrigere rückblickende Tiefengewichte auf der bezeichneten Stichprobe, nicht entsprechend weniger CPU. Beispiel: E1/LAB@4,645 fällt von scheinbar 2,58 auf 1,09; E1/XP nahe U steigt dagegen von 1,17 auf 1,50, weil die zuvor ausgelassenen Fälle anders gewichtet waren. Die Korrektur wird symmetrisch angewandt, nicht auf eine gewünschte Richtung zugeschnitten.

Die alte shallow-Auswahl, unbekannte unbesuchte Teilbäume, veränderte Oracle-Kosten und bisher nicht gemessene Fallback-Kosten bleiben bestehen. Ein C3-Faktor von 5,18 auf 63 selektierten Pfaden ist deshalb kein Beleg für 5,18× weniger Gesamtcompute. Die neue Welle muss vergleichbare vollständige Pilotdomänen mit allen Kosten messen.

**Neue globale Abschlüsse durch dieses Audit: 0. Belegter Gesamtcompute-Gewinn: nicht bestimmbar.** Konkreter Nutzen ist eine korrigierte Messgrundlage; keine mathematische Ausschlussregion wurde hinzugefügt. Alle Rohsummen und Quellhashes stehen in cost_audit.json; cost_audit.py reproduziert die Tabelle.
