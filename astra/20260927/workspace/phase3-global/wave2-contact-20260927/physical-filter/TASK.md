# Vorregistrierter Pilot: physische Kontaktgeneratoren statt unphysischer Zeilen

27.09.2026, vor Codeausführung und Ergebnissen. Vollständige32primäreBoxen aus dem gepinntenWave1-FAMILY. Baseline ausWave1:0/32NO_MIN. Jetzt fairer Vergleich zweier neuer Läufe auf derselben Familie: alter konservativer Zeilenverband und physisch gefilterte Generatoren. Beide benutzen denselben schwachen Farkastest (≥0 statt striktemAbstieg), gleiche LP-Strategie und exakte Nachprüfung. Erfolg bedeutet notwendiger Gleichgewichtskegel kann e_L nicht enthalten, nicht tatsächlicher Abstiegsweg.

Budget: höchstens15CPU-Minuten gesamte Produzentenrechnung, ein Worker; lokalePython/HiGHS, keinServer. KeineOriginale verändern. Teilkosten Geometrie,Filter,LP,Zertifikatsprüfung,Kontrollen sowieBytes und Zeilenzahlen berichten. Keine Selektion nach positiven Ergebnissen; alle32primärenResultate speichern.

Physische Prämisse: PLANAR_CONTACT_COMPLEX.md, gepinnter SHA-256 imFreeze. Paar-G5-Zeile nurwenn Aktivität möglich und gesamtesSAT-Stück nicht widerlegt. Zusätzlich muss der aktive Vertex a im vollen Quadrat b liegen können: alle vier gerichteten b-Flächenprojektionen≤1/2. Eine sichere strikte Intervallverletzung verwirft die Zeile. Alle alten Wandzeilen bleiben. Verschiedene Separationsstücke desselben Paars dürfen gemischt werden. Physische Generatoren bilden eine notwendige äußere Menge der endpunkt-/extremalnormalenbasiertenWrenches.

Farkas-Receipt: rationales v in3n+1Dimensionen, v_L=−1; jede verbliebene Gradientintervall-Zeile erfüllt inf(w·v)≥0. Dann ist e_L·v=−1 mit e_L inihrem nichtnegativenKegel unvereinbar. OPEN behauptet nichts über Existenz eines Vektors oderMinimierers. KeineBoxwände schützen, θ-Geschwindigkeiten benutzen.

Primärliste:
- transit0_narrow
- transit0_wide
- transit60_narrow
- transit60_wide
- transit120_narrow
- transit120_wide
- transit180_narrow
- transit180_wide
- transit240_narrow
- transit240_wide
- transit300_narrow
- transit300_wide
- transit360_narrow
- transit360_wide
- transit420_narrow
- transit420_wide
- transit480_narrow
- transit480_wide
- transit540_narrow
- transit540_wide
- transit600_narrow
- transit600_wide
- transit660_narrow
- transit660_wide
- basin0_primary
- basin1_primary
- basin2_primary
- basin3_primary
- basin4_primary
- basin5_primary
- basin6_primary
- basin7_primary

Kontrollliste:
- basin0_stationary
- basin1_stationary
- basin2_stationary
- basin3_stationary
- axis4_stationary
- axis6_stationary
- axis4_loose

Die vier historischen stationärenBecken werden als Erhaltungskontrollen geführt, ohne sie zu bereits bewiesenen echtenOptima hochzustufen. axis4_stationary undaxis6_stationary sind exakte bekannteAchsenminima; sie müssenOPEN bleiben. axis4_loose ist ausdrücklich positiveInfrastrukturkalibrierung, kein primärer Gewinn. Jede tatsächlich in einerBox enthaltene lokaleOptimalpose muss mit dem Test vereinbar bleiben.

VorPromotion unabhängigerReviewer/Root. PhysischesTeilpackungs- oder globalesOptimalitätsresultat folgt erst aus vollständiger globalerDeckung, die dieserPilot nicht behauptet.
