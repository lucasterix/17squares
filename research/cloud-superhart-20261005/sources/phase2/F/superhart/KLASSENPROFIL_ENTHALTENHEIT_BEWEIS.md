# Ausschluss durch Enthaltenheit in einem größeren Klassenprofil

**BEWIESEN.** Ein Klassenprofil beschreibt 17 Einheitsquadrate durch disjunkte
Kopienplätze. Jeder Platz trägt eine rationale Mittelpunktsbox, ein Intervall
für den rationalen Halbwinkelparameter und alle acht gemeinsamen D4-Bilder.
Die Kopienplätze derselben Klasse sind geometrisch gleich beschrieben.

Seien P und Q zwei solche Profile für denselben Behälter. Es gebe eine
Bijektion ihrer 17 Kopienplätze, unter der jede Box von P in der zugeordneten
Box von Q enthalten ist und das gesamte Winkelintervall von P in dem von Q
liegt. Vorausgesetzt sind dieselben positiven Faltungszeichen und dieselbe
D4-Semantik. Klassenbezeichnungen haben keine geometrische Bedeutung.

Dann führt jede Packung, die P erfüllt, nach bloßer Umbenennung ihrer Quadrate
zu einer Packung, die Q erfüllt: Jeder Mittelpunkt und Winkel passt bereits
vor Anwendung eines D4-Bildes in Q. Die gleiche rationale orthogonale Abbildung
bewahrt die Enthaltenheit. Behälterlage und Nichtüberlappung werden nicht
geändert. Folglich impliziert ein vollständiger Ausschluss von Q den von P.
Es werden keine Neigungszählvektoren oder räumlichen Fälle weggelassen.

`profile_monotone_cover_v1` bindet das ursprüngliche Profil mit vollständiger
Knoten-ID, Quellsnapshot und SHA-256. Der größere Deck und seine SHA-256 werden
gebunden. Eine explizite Permutation der Kopienplätze ist das Enthaltenheits-
zertifikat. Python und JS bauen beide Kopienlisten neu auf und prüfen alle
rationalen Intervallenden, die Permutation, Summe 17 und das volle D4-Zeichen.
Der äußere Deck muss in derselben Prüfung frisch vollständig geschlossen
werden. Ein alter Prüfzettel allein genügt nicht.

Eine frische Batchprüfung darf denselben SHA-gebundenen größeren Deck innerhalb
eines Prüflaufs einmal rekonstruieren und anschließend mehrere unabhängig
geprüfte Enthaltenheitspermutationen anwenden. Die Ergebnisprotokolle müssen
diesen gemeinsamen frisch ausgeführten Beleg ausdrücklich nennen. Das ist
logisches Wiederverwenden eines bewiesenen Satzes; keine Suchsolverannahme.
Die gewöhnliche Baumstruktur wird weiterhin durch `tbnb_certify.replay` und
unabhängigen JS-Replay geprüft. Der Typ erweitert nur die Blattsemantik.
