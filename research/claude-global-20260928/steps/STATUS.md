# Status der Schritte 1 und 2 (laufend aktualisiert)

Die Definitionen stehen in `FRAMEWORK.md`. Alle „exakt“-Angaben sind Autor-Prüfungen mit exakter Arithmetik; das unabhängige Review steht aus.

## Schritt 1: f ≥ 12 (Rahmenzahl bei D = 4/5, Seite T)

| Teil | Methode | Zertifikat | Überschuss | Status |
|---|---|---|---:|---|
| 4 besetzte Ecken (f = 12; f ≥ 13 ist nach Lemma A unmöglich) | gebunden, Klassen Innen/Ecke/Seite, 3×2486 Intervalle | `step1/certificates/iv_f12_c4_cert.json` | 428571376 | exakt PASS, JS-Nachrechnung identisch |
| 3 besetzte Ecken (alle f ≥ 12, per Monotonie Γ_Seite ≥ Γ_Innen) | gebunden | `iv_f12_c3_cert.json` | 50781151 | exakt PASS, JS-Nachrechnung identisch |
| alle 15 Muster mit f = 13, alle 7 mit f = 14, alle 2 mit f = 15, das eine mit f = 16 sowie 3 Muster mit f = 12 | ungebundenes Muster (Ecken BL, BR; Seiten B, R, T, L = 2, 3, 2, 3), exakte Minima der 9 Standardklassen | `u12_BLBR_2323_ucert.json`, `…_pool.json` | ≥ 105939878 | exakt PASS |
| f = 12, keine Ecke: (B,R,T,L) = (0,4,4,4), (1,3,4,4), (1,4,3,4), (2,2,4,4) | ungebunden, gedeckeltes LP; Pools | `u12_none_0444/1344/1434/2244_ucert.json` + Pools | 4266980610 / 4481420339 / 4483083992 / 1861340923 | exakt PASS; alle 9 Pool-Minima per JS identisch (`js_pool_*_out.json`) |
| Stand gesamt | unabhängige Abdeckungsprüfung `verify_coverage.py` (D4 über Koordinaten) | – | – | 45 von 57 Mustern mit f ≥ 12 ausgeschlossen |
| offen: 12 Muster (f = 12) | 4 ohne Ecke, 4 mit einer Ecke, 4 mit zwei Ecken | – | – | Muster (3,3,3,3) ohne Ecke: LP-Wert 5,027 > 5, also ist B&B nötig (`bnb2.py` mit Domänenreduktion); die übrigen laufen mit Warmstart (`cover_driver4.py`) |

## Schritt 2

- **f ≤ 4: erledigt.**
  - Zertifikat: gebunden, Klassen Innen (13) und Rahmen (4), je 2486 feine Intervalle (`step2/certificates/iv_fa4_cert.json`).
  - Γ_Innen = 999999791 und Γ_Rahmen = 822349355 bei M = 16120521052; Überschuss 168873651 (≈ 0,169).
  - Exakt PASS; die JS-Nachrechnung (`iv_fa4_js_out.json`) liefert identische Minima und denselben Überschuss.
  - Monotonie: Wegen Γ_Innen ≥ Γ_Rahmen sind damit auch alle f < 4 ausgeschlossen.
- **f = 5 … 10:** Aggregate reichen nicht:

  | f | 5 | 6 | 7 | 8 | 9 | 10 |
  |---|---:|---:|---:|---:|---:|---:|
  | Marge | −0,002 | +0,155 | +0,289 | +0,379 | +0,432 | +0,47 |

  Weiter geht es mit Ecken-Splits und ungebundenen Mustern.
- **f = 11 ohne das E1-Muster (50 Muster):** 15 Muster sind bereits durch die Pools der f=12-Zertifikate ausgeschlossen (exakt). Die übrigen laufen danach (`cover_driver4.py`).
- **Nebenbefund:** Die Pools schließen außerdem 11 Muster mit f=10, 7 mit f=9 und 3 mit f=8 aus.
- **E1-Muster:** Die ungebundene LP ergibt 6,068 bei Bedarf 6. Die Relaxation ist damit sehr eng (Schlupf 0,068), auch mit feinen Intervallen. Die Aufteilung nach dem Vorzeichen der Innenneigungen verbessert nichts (+0,067). Die Verfeinerung (B&B über Klassen) wird vorbereitet.
