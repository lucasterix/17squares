# Vorab festgelegter Pilot: exakt geprüfte lokale Konflikte

Datum: 2026-09-27. Vor der ersten Messung geschrieben.

Ziel: Ermitteln, ob ein gemeinsamer Master aus exakt geprüften freien Winkelkonflikten auf neuen, verschiedenen Belegungsmustern messbar Arbeit spart. Keine globale Laufzeitprognose und kein Optimalitätsbeweis.

## Vollständige endliche Domäne und Frozen Split

Container T = 467/100 = 4.67 > 4.66001, sechs mal sechs geschlossene Mittelpunkttiles mit Breite (T−1)/6. Neun Tiles bilden die Ecke x,y in {0,1,2}. Jedes Quadrat hat den vollen Winkelparameter t = tan(theta/2) in [-4143/10000,4143/10000], also eine rationale Oberdeckung aller Winkel modulo 90 Grad. Die Testdomäne umfasst ALLE 126 fünf-elementigen Teilmengen dieser neun Tiles; keine Vorab-Lösung oder Auswahl nach Schwierigkeit. Training umfasst ALLE 84 drei-elementigen und ALLE 126 vier-elementigen Teilmengen. Testmuster sind andere Belegungsmuster als Training; keine Symmetrie- oder Translationsbilder werden importiert. Das ist ein vollständiges lokales Miniproblem mit freien Winkeln, keine Deckung aller 17-Quadrate-Konfigurationen. Symmetrische Muster innerhalb dieser expliziten Domäne bleiben vorhanden und werden separat gezählt; Speedup darf nicht als globaler Speedup ausgegeben werden.

## Paired Verfahren

Baseline: bestehender n2 Oracle einschließlich seiner eingebauten Box- und Paar-Disjunktionsprüfungen. Neu: Derselbe Oracle mit vorgeschalteter Teilmengenprüfung gegen importierte, unabhängig rational geprüfte Trainingskonflikte. Nur vollständige ursprüngliche Trainingssupportmengen werden übernommen; keine riskante Farkas-Supportverkürzung. Import setzt identisches T, identische Tileboxen und identische Winkelintervalle voraus. FEAS bedeutet nur relaxiert möglich, bleibt OPEN. UNK und unbestätigte Floating-INF bleiben OPEN. Keine Survivor-Nogoods.

Training max. 64 innere Knoten pro Muster, Test 128. Trainingbudget 360 CPU-Sekunden; gemeinsames gepaartes Testbudget 900 CPU-Sekunden; beim Ende werden alle nicht bearbeiteten Muster ausdrücklich als UNKNOWN_BUDGET exportiert. Gesamtbudget einschließlich Zertifikatprüfung < 1800 CPU-Sekunden, harte CPU-Grenze 1740 Sekunden. Ein Prozess, HiGHS threads=1, keine schweren parallelen Worker. Testreihenfolge lexikographisch, Ausführungsreihenfolge Baseline/Neu alterniert nach Index. Neue Methode umfasst Trainingserzeugung, Zertifikatschreiben, genaue Prüfung, Import und alle Testkosten; amortisierter Online-Wert wird zusätzlich separat berichtet.

## Integrität, Gates, Abbruch

Der Manifest-Hash wird vor Oracle-Aufruf geschrieben. Beide Methoden müssen dasselbe Frozen Manifest benutzen. Jede geschlossene Zelle hat rational geprüftes Zertifikat oder Verweis auf geprüftes Teilmengenzertifikat. Prüfer regeneriert Domäne, prüft alle Proofs sowie jede Importimplikation. Mutationen: falsches T, fremdes Tile, fehlendes Zertifikat und manipuliertes Proof müssen abgewiesen werden. Quelldateien werden kopiert/gehasht, niemals geändert; ausschließlich Dateien unter diesem Masterordner werden geschrieben. Fremde Prozesse bleiben unberührt.

Erfolgsgate: exakt bestätigte Mehrquadratkonflikte (Support >=3), nichtleerer Transfer auf echte andere Testbelegungen und niedrigere Gesamtkosten auf derselben Domäne. Ein reiner Import-/Infrastrukturerfolg, negative Kostenbilanz, viele UNKNOWN oder Beschränkung auf leichte Eckmuster rechtfertigen keinen Server. Über bestehendes Paarpruning hinausgehender Gewinn wird getrennt ausgewiesen. Nach Implementierung unabhängiger Replay an anderen Agenten.
