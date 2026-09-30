# Bewertung der Beschleunigungsvorschläge für Schritt 2a/2b (Solo-Fork, 30.09.2026, ≈ 03:45 MESZ)

Grundlage: sechs Prüfstränge der Fork (fa-branch, fa-family, fa-lemma, fa-nearpack, fa-weights, fa-perf) auf Kopien aller Familienbäume (Stand 29./30.09.) und Einzelknoten-Nachrechnungen. Details in `phase2/F/<strang>/RESULT.md` (lokal). Die Umsetzung steht in `CHAINFIX_FUER_CLOUD.md` (Nachträge 1–2).

**Kurz: Der größte Hebel war keine neue Mathematik, sondern ein Programmfehler (grobe Winkelkette ignoriert k1). Mit Fix schließen die bisher „harten“ Kettenköpfe in einem LP; Faktor für den Gesamtbaum geschätzt 5–50 (Mitte ~15), in den geprüften Teilbäumen 9–900× weniger Knoten. Von den Vorschlägen tragen danach nur 7 (in anderer Form), 17 (als Diagnose), 4 (als Punkt-Spaltengenerierung) und bedingt 6.**

| Vorschlag | Urteil | erwarteter Faktor | Aufwand / Stand | Beleg (Evidenz) |
|---|---|---|---|---|
| 1 Lemmas aus harten Ästen | mathematisch machbar, aber wirkungslos | ≈ 1× | – | Kandidaten K1 (≤ 4 fast achsparallele je Wandreihe), K2 (Eckregion), K3 (Gitterpunkte) BEWIESEN/VERIFIZIERT; keine konvergierte Duale verletzt sie. Die Härte der Äste war der Chain-Bug. |
| 2 Lemma leere Ecken | Prämisse trägt nicht | ≈ 1× | – | Die harten c=3-Äste liegen gerade ohne Eckschmieger; fraktional sitzen an leeren Ecken knapp verschobene Eckquadrate (spricht für 6). |
| 4 Stärkere Gewichtsfunktion | **ja, nur als Spaltengenerierung mit gezielten Punkt-Sites**; Linien-, Kapazitäts-, Paarmerkmale nein | 2–10× zusätzlich nach dem Fix (VERMUTUNG) | 2–3 Tage; Zertifikat = Basis + angehängte Punkt-Orbits, JS-Prüfer unverändert, Python-Prüfer „Präfix statt Gleichheit“ | **Zwei flache Knoten, die auch fein nicht schließen (f10_c3 r.0.7.7, f11_c3 r.0.6.8), mit 300 Punkt-Orbits exakt geschlossen (Python + JS PASS).** Eine Runde bringt ΔM ≈ 0,12 (f7_c3 r.0.9.3 braucht mehr). |
| 5 Aggregate f = 6–8 | nein | – | – | Mittlere Ring/Kern-Kinder bleiben offen (+0,09 … +0,26); Neigungszählungen sind im LP schon enthalten; Kern-/Ringkapazitäten nutzlos. |
| 6 Familien zusammenfassen | bedingt: als „Joker-Replay“ Seite → Ecke, nicht „Rahmen oder Innen“ | spart ≈ 1–2 von 5 Familien je f (VERMUTUNG) | mittel; erst wenn die Basisfamilie fertig ist | Blattübertragung (f,c)→(f,c+1): 29/30 f10_c3-Blätter; Innen→Seite nur 13 %, Seite→Innen 0 %. |
| 7 Symmetrie | Wurzelfälle: nein (BEWIESEN); **symmetrisches Kernstück: ja** | 2× je betroffener Ebene; rückblickend 3–4,8× auf Familienebene | erledigt (`'q'` in chainfix_v2) | Verschwendung f10_c4 vor Prune 79 %, f7_c3 67 %; Mini-Baum mit `'q'`: `tbnb_certify --verify` PASS. |
| 17 Beinahe-Packungen suchen | **ja, als Diagnose sehr nützlich** | – | erledigt (Zensus aller 29 Familienwurzeln) | Nur zwei Beinahe-Packungen unter T + 0,01, beide Burns-Schatten (VERIFIZIERT-EXAKT): f10_c4 r.0.4 (+0,0021), f11_c3 r.1/r.2 (+0,0023) → brauchen geometrischen Blatttyp (Solo-Hauptsitzung baut gebundenen g10-Test). Alle harten Knoten sonst L ≥ 4,82 (Relaxation/Bug). |
| 20 Globale f-Ungleichung | nein | – | – | Einfache Argumente liefern höchstens f ≥ 1, Level-1 f ≥ 5; f=10-Becken liegt 0,41 % über T, jedes Argument müsste so fein sein. |

**Eigene Befunde der Fork (alle gültigkeitsneutral, umgesetzt in `chainfix_v2*/`):**

| Befund | Wirkung | Stand |
|---|---|---|
| **Chain-Bug in `tbnb.fclass`/`init_worker`** (grobe Kette bis 53°, Warmzeilen im ersten Intervall; in bnb/bnb2 Lemma-C-Vortest und Beckenliste) | Teilbäume 9–900× kleiner (f10_c3-Kopf: 58 CPU-h → 1 Knoten); 18 von 23 grob geteilten Stichprobenknoten schließen schon grob, alle 19 Ausschlüsse exakt PASS; Gesamtbaum 5–50× (VERMUTUNG) | gepusht, von local-results übernommen (Nachtrag 14) |
| Teilung im zulässigen Bereich (FEAS_BOX) | 7 % der Teilungen waren nutzlos (Schnitt bei 0,4 < 1/2) | chainfix_v2 |
| Quadranten-Reduktion `'q'` | siehe Vorschlag 7 | chainfix_v2 |
| Beschleunigung B/C/D-exakt | ×2,3–4,2 CPU je Knoten, bitgleich | chainfix_v2_perf |
| `COARSE_FAR` | mit Fix 0,05 behalten (fein nur ≈ 0,031 schärfer, „immer fein“ ~15× teurer an der Wurzel ohne Nutzen) | von local-results umgesetzt |
| f=7-Session ohne Nachträge 8–13 | 62 Knoten erfüllten schon Satzblatt-Regeln | durch Server-Übernahme erledigt |

**Offen / nächste Schritte:** (1) local-results: v2_perf übernehmen, alte Kettenköpfe in f10_c1/c2/c4 prüfen (Meldungen M1, M2 in `AN_LOCAL_RESULTS.md`); (2) gebundener g10-Blatttyp für die zwei Burns-Schatten (Hauptsitzung); (3) Punkt-Spaltengenerierung als Pilot (Vorschlag 4); (4) Review des Dominanz-Replays (rückwirkendes Abschneiden redundanter Spiegelkinder) und des Kapazitätsblatts; (5) strenge Fassung „E1 überquert die Rahmenschwelle nicht“ (bisher NUMERISCH); (6) Joker-Replay (Vorschlag 6), sobald die ersten Basisfamilien fertig sind.
