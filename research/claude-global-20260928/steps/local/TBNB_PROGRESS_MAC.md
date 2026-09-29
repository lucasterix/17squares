# Zwischenstand gebundene Familien f=10 (Mac), 29.09.2026 10:06

Start 28.09. 21:23 (NP=1 je Strom), ab 23:13 NP=3 je Strom (fortgesetzt aus events.jsonl). Laufzeit ~12,7 h.
Mac schlief nicht (am Netz). Keine `residual`- oder `error`-Ergebnisse bisher.

| Familie | Knoten | fertig | offen | excluded_lp | excluded_lib | split | max. Tiefe | Split-Arten x/y/t |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| tbnb_f10_c4 | 787 | 628 | 159 | 292 | 91 | 244 | 58 | 61 / 110 / 72 |
| tbnb_f10_c3 | 534 | 420 | 114 | 253 | 14 | 152 | 33 | 82 / 37 / 32 |

Beobachtungen:
- c4: ein Ast (r.0.6.6.6.6.6.6.4.…) geht sehr tief (bis d=58), zunächst lange t-Splits mit M=6.2039 bei need=6 (d≈19–27),
  danach x/y-Splits; die Blätter dort werden mit excluded_lp geschlossen. Offene Knoten verteilen sich über alle Tiefen 2–54
  (je 1–9 pro Ebene), d. h. das Stack arbeitet tiefenorientiert, die flachen Geschwister kommen noch.
- c3: Ast r.0.7.7.6.…: Knoten mit M knapp über need (z. B. 3.0546/3.0615 bei need=3) werden per x-Split geteilt,
  die Blätter schließen mit excluded_lp. Offen 114, gleichmäßig über Tiefe 1–24.
- Knotendauer typ. 60–400 s.

Dateien: tbnb_f10_c{3,4}/root.json, events.jsonl, lib/*.npy, log_tbnb_f10_c{3,4}.txt, log_tbnb_queue_local.txt.
