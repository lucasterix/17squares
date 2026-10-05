# Gruppierte Projektionsketten als geometrische Belegungsklausel

**BEWIESEN, unter den ausdrücklich genannten Domänenvoraussetzungen.**
Die globale Poseüberdeckung ist eine eigene Beweisaufgabe.

Es seien G_0,...,G_(m-1) nichtleere, paarweise disjunkte endliche Gruppen
von Poseindizes. Jede ganze Posebox und jedes ihrer ganzen Stücke liegt
in der rationalen äußeren Hülle B_i ihrer Gruppe. Es gebe einen vollständig
rational geprüften Projektionsketten-Widerspruch für die Boxen B_i der
im Kreis verwendeten Gruppen I. Der Beweis steht in
`PROJEKTIONSKETTEN_BEWEIS.md` und benötigt sämtliche acht Trennrichtungen.

Wären alle Gruppen aus I in einer Packung besetzt, wähle man aus jeder
ein tatsächlich vorhandenes Quadrat. Die Gruppen sind disjunkt, also
sind diese Quadrate verschieden (eine Posezuordnung pro Quadrat ist
fest gewählt). Ihre vollständigen Parameter liegen jeweils in B_i.
Dies widerspricht dem Kettennachweis. Daher ist mindestens eine Gruppe
aus I unbesetzt. In Boolescher Schreibweise gilt die notwendige Klausel

    OR_(i in I) NOT (OR_(p in G_i) x_p).

Für y_i <=> OR_(p in G_i) x_p genügen die Klauseln
(-x_p OR y_i) für jedes p und (-y_i OR OR_(p in G_i) x_p).
Hinzu kommt OR_(i in I) -y_i. Ihre Existenzquantifizierung über die y_i
ist exakt die obige Gruppenbedingung, kein stärkerer Ausschluss.

Eine Suche darf Gruppengrößen oder Winkelbereiche beliebig vorschlagen.
Vor jedem Gebrauch müssen jedoch erneut die ganze rationale Hülle,
jedes eingeschlossene Posestück, die Disjunktheit der Gruppen und der
vollständige negative Kettenkreis geprüft werden. Akzeptierte Float-
Trennrichtungen und die Herkunft aus einer SAT-Belegung sind keine
Beweisvoraussetzungen. Geometrisch gültige Gruppenklauseln werden nicht
als Ganzknotenabschluss ausgewiesen, solange Restbelegungen offen sind.

Zertifikatstyp `grouped_projection_chain_v1` speichert Domänenpfad und
SHA-256, Gruppen mit vollständigen Poseindexlisten und rationalen
Boxhüllen, den Kreis sowie explizit `whole_test_node_closed=false`.
Python und unabhängiges JS rekonstruieren die Hüllen und überprüfen die
Posestück-Einschlüsse und alle Kanten des rationalen Kreises.
