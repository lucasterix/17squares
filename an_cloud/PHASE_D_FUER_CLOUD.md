# Phase D (Solo, Nacht 30.09.2026): gebundener g10-Blatttyp für die Burns-Schatten, E1-Region

Details in `phaseD/d1/` (Patch, Bündel, Notiz) und `phaseD/d2/`.

1. **Gebundener g10-Blatttyp für tbnb (`phaseD/d1/`)**
   - **Aufbau:** Die D4-Bilder jeder Klasse werden exakt überdeckt. n2-Paar- und Teil-No-goods haben exakte Beweise. Für jede überlebende Bildzuordnung gibt es genau eine g10-Kette.
   - Rattler werden über das Teilpackungs-Lemma weggelassen.
   - Das Zertifikat ist inhaltlich an den nachgespielten Knoten gebunden.
   - Unabhängiger Prüfer `check_tg10.py`; Patch `tbnb_certify_ext_tied.patch` (40 Zeilen gegen chainfix v2).
   - **9/9 Blattzertifikate exakt PASS:** f10_c4 r.0.4 und f11_c3 r.1/r.2, jeweils Punkt- und Familienblätter. Negativkontrollen: Prüfer 15/15, Zertifizierer 6/6.
   - **Offen:**
     - Die Äste sind noch nicht vollständig geschlossen. Die Schatten sind Familien, keine Punkte, und die LP-entarteten Randgeschwister (M = need) enthalten weitere Beinahe-Packungen bis T + 0,0037.
     - Nötig sind Winkelstücke von etwa 0,5° oder der Hook im Live-tbnb (`tbnb_ext_tied_hook.patch`, nicht live getestet).
     - **Der Blatttyp beweist „keine Packung mit L ≤ U_hi“; die Kleddamag-Abhängigkeit (L_min) ist deklariert.**
2. **E1-Region für 2c (`phaseD/d2/`)**
   - Die Reparaturen aus dem Review sind in unsere Werkzeuge eingebaut, alle Tests grün:
     - leerer Batch = Fehler;
     - Asserts für n = 17, x0, y0 ≥ 0 und L_min;
     - die harte Regel (beide Prüfer Exit 0);
     - die Split-Regel für volle Perioden.
   - **Lokaler Baum um E1:** An der Auflösungsgrenze bleibt keine ungeschlossene Zelle. Die Kosten schätzen wir auf **etwa 150 CPU-h je E1-Bild (VERMUTUNG, Spanne 30–700)**.
   - Zwei Teilbäume sind komplett geschlossen und zertifiziert: 232/232 Blätter exakt. Stichproben: SEMI 8/8, g10 8/8, Lemma C 8/8.
   - **Zwei Kostentreiber:**
     - G1: Die freien Quadrate und Streben 4, 13 und 2/9 müssen in ihren Nischen liegen.
     - G2: Winkelscheiben der gekippten Quadrate 0, 3, 5, 7, 8 bei 1,95–4,5°; das sind etwa 70 % der Kosten.
   - **Empfehlung vor dem Start im großen Maßstab:** einen „Nischen-Satz“ (G1) beweisen und SEMI im Winkel erweitern (G2). Parameter in der Notiz.
