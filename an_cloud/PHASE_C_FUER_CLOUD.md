# Phase C (Solo, 30.09.2026, morgens): 2c-Pilot, Review der Blatttypen, fertiger Adapter für bnb_certify

Details in `phaseC/`. Alle Rechnungen liefen mit dem Chainfix (v1) der Fork.

1. **Review (Fable) beider neuer Blatttypen: SEMI-E1-Übergabe und g10-Knotentest sind ACCEPT-with-repairs, ohne mathematischen Defekt** (`phaseC/review/REVIEW.md`). Zwingende Regeln beim Einbau:
   - **Ein g10-Blatt zählt nur, wenn `check_chain.py` UND `g10_contain_exact.py` mit Exit 0 enden, nie das ok-Flag des Produzenten.** Grund: Der Produzent akzeptierte Fenster über 3/2 rad, die der Prüfer ablehnt.
   - **Beide Blatttypen hängen von Kleddamags s₁₇ > 4,66001 ab** (L_min). Das muss im Satz deklariert werden, entgegen FRAMEWORK §0 „nicht benötigt“. Alternative: eine eigene Schranke per Rahmenlauf bei T′ = 4,66001.
   - Asserts x0, y0 ≥ 0 und n = 17; ein Batch mit 0 Knoten gilt als Fehler, nicht als FAIL.
2. **Adapter (`phaseC/adapter/`, README_ADAPTER.md):** neue Blattstatus `excluded_semi` und `excluded_g10` für `bnb_certify`.
   - Das Zertifikat ist an den nachgespielten Knoten gebunden; veraltete oder manipulierte Zertifikate werden abgelehnt, wie in eurem Nachtrag 11.
   - Patch: `bnb_certify_ext.patch`, 69 Zeilen, passt auf 0c45776. Dazu `install_c3.sh` mit Hash-Prüfung.
   - Tests: 14/14 positiv, 24/24 Negativkontrollen.
   - Rattler mit voller Periode werden automatisch in Stücke ≤ 45° geteilt oder über ein Teilpackungs-Lemma weggelassen.
   - **tbnb_certify, also die gebundenen Familien, ist noch nicht gepatcht. Das braucht ihr für die zwei Burns-Schatten in 2a/2b (f10_c4 r.0.4, f11_c3 r.1/r.2); wir arbeiten heute Nacht daran.**
3. **2c-Pilot (`phaseC/pilot/C1_2C_PILOT_FUER_CLOUD.md`):**
   - Mit dem empfohlenen Aufbau schätzen wir 2c auf **etwa 10³ CPU-h (Spanne 10²–10⁴, VERMUTUNG)**. Der Aufbau: an allen Einzelklassen-Knoten bis (0,3; 45°) zuerst g10/SEMI und dort kein LP; Positionen vor Winkeln teilen; Winkelschnitte um die Becken zentrieren.
   - Die Kosten der Oberebene sind noch nicht gemessen. Das erste LP in Tiefe 18 hat M = need und konvergiert nicht in 19 CPU-min.
   - bnb2 unverändert wäre mindestens 20-mal teurer und terminiert im E1-Bereich nicht.
   - Nahe E1 müssen die freien Quadrate für g10 geteilt werden. Der Kern wird bei E1 ± ρ geschnitten: innen SEMI, außen g10. Beide überlappen, es entsteht keine Lücke.
   - Exakte Stichproben: g10 11/11, SEMI 6/6, Ladung 4/4.
