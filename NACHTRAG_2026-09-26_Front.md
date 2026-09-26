# Nachtrag 26.09.2026, 15:45: überholte Frontzahlen in den Berichten

Die Berichte `BERICHT_2026-09-25.md`, `phase1/BERICHT_2026-09-26.md` und `phase1/HANDOFF.md` bleiben unverändert. Sie gehören zum datierten Hash-Datensatz `provenance/PROVENANCE_20260926T115006Z.*`. Dieser Nachtrag nennt die Stellen, die seit dem 26.09. überholt sind. Maßgeblich ist `phase2/PLAN.md` v2.1, §0a (verifiziert am 26.09. um 15:20 MESZ).

## Neue Front

- **Kleddamag v1.1.0** (26.09., 06:47 UTC): s₁₇ > 232001/50000 = 4,640020.
  - Gewichtete Schwellen und paarweise schneidende Gewinner-Teilmengen-Regeln, 2 048 Orientierungsintervalle.
  - Die Autoren haben in Python und JS nachgerechnet; extern ist das Ergebnis unbestätigt.
- **Guzhou R052-Fortsetzung:** 4,62003 (25.09.).
- **Lücke zu U:** 0,035510.
- **Kingbird:** n = 17 ist unverändert (Bidwell 1998). Changs Verbesserungen vom September 2026 betreffen n = 68, 83 und 87.

## Überholte Aussagen

| Stelle | Alte Aussage | Stand 26.09. |
|---|---|---|
| `BERICHT_2026-09-25.md` Z. 144 | „Die R052-Maschinerie ist gesättigt … höchstens ≈ +0,0014“ | Gilt nur für R052-artiges Reweighting. Kleddamags neue Regelklasse bringt +0,0202 gegenüber ihrer v1.0 (4,619791). |
| `BERICHT_2026-09-25.md` Z. 176 | Stufe 0 „Counting < 4,62 … extern, gesättigt“ | Counting < 4,640020 (behauptet); die Decke ist OFFEN. |
| `BERICHT_2026-09-25.md` Z. 262 | „Counting-Schranke über 4,62 schieben: gesättigt“ | Die Prämisse „gesättigt“ ist überholt. Ein eigener Counting-Strang bleibt trotzdem außerhalb des Plans; Kleddamags Regeln gehen als Knotenschranke in S2 (d) ein. |
| `design/results/arch-structural.md` Z. 130 | Vermutung: Counting sieht die Kette ohne Tasche, f(45°) = 4,62132 | WIDERLEGT, sofern 4,640020 hält. |
| Welle-0-Prompts (CTX) | „counting certificates can never reach U“; untere Schranken 4,62002 / 4,6197911 | Ab Welle 1: „no counting certificate beyond 4.640020 (claimed) is known; the ceiling is open“. |
| Bericht 25.09., Punkt-Decke | bewiesen 4,65625 für reine Punktgewichte | Gilt weiter, aber nur für reine Punktgewichte, nicht für gewichtete Schwellen mit Teilmengen-Regeln. |
