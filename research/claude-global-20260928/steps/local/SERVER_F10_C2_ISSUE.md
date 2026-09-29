# Problem in tbnb_f10_c2 (Hetzner, tbnb.py Nachtrag 4), 29.09.2026 14:50 UTC

## 1. `OSError(36, 'File name too long')` – 40 `error`-Ergebnisse (secs=0), Tendenz steigend
Die Knoten-ID wird als Dateiname benutzt (`rows/<id>.log`, `rows/<id>.pkl`, `lib/<id>.npy`). Ab Tiefe ≈ 113 ist die ID
> 255 Byte (NAME_MAX auf Linux/macOS). Längste ID derzeit 227 Zeichen + Endung. Jeder Knoten dieser Tiefe scheitert sofort,
der Teilbaum bleibt offen (Lücke). Die `error`-Zeilen entferne ich beim nächsten Neustart (`stop_families_linux.sh`),
dann werden die Knoten neu gerechnet – das hilft aber erst nach einem Fix (z. B. Hash der ID als Dateiname + Mapping,
kompatibel zu tbnb_certify.py).

## 2. Ein Ast taucht sehr tief ab (bis d = 113)
Pfad r.3.5.2.7.5.7.7.6.6.5.5.5.5.5.5.5.4.4.4.4.2.2.2.2.1.1.1… ; Knoten je Tiefenband:
0–19: 1049, 20–39: 842, 40–59: 706, 60–79: 167, 80–99: 366, 100–119: 345.
- d ≈ 19–31: t-/x-Splits mit M ≈ 6.29 bei need 6; d ≈ 35–55: M ≈ 3.27 → 3.07 bei need 3.
- d ≈ 59–111: schnelle Knoten (8–15 s), M weit über need, z. B. **M = 4.0000 bei need = 2** (d = 94–99, viele Geschwister
  mit identischer Teilung [9,'x','3/8'], [0,'x','559/256'], [6,'x','2015/1024']), M = 3.0/3.5/2.5 bei tieferen Knoten.
- Wirkt wie eine Kaskade geometrischer Teilungen ohne Fortschritt (Residual-Kriterium greift nicht?).
Tempo c2 ≈ 944 Knoten/h, offen wächst ≈ +330/h; c1 (max. Tiefe 60) unauffällig, keine Fehler.

Frage an die Cloud: Fix für lange IDs und Bewertung des tiefen Asts (echte Nahe-Packung / Residual-Grenze?).
Soll c2 bis dahin weiterlaufen, pausiert werden oder den Ast überspringen?
Daten: tbnb_f10_c2/{root.json,events.jsonl,lib/}, log_tbnb_f10_c2.txt (Stand 14:50 UTC).
