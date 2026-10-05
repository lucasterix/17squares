# Klassenhypothesen in einer gemeinsamen Posekachelkarte

## 1. Vollständiger Klassen-/Kachelschnitt — BEWIESEN

Die Klassen sind die vollständigen kanonischen Klassen des betrachteten
Wurzel-/Testknotens: eine rationale Zentrumsbox, genau n Quadrate und
der gesamte kanonische Neigungsbereich. Ein globales Klassenprofil
erlaubt dessen D4-Bilder. Für Einheitsquadrate bleibt nach Vierteldrehung
die Orientierung modulo pi/2 gleich; eine Spiegelung wechselt das
Vorzeichen des kanonischen Halbwinkelparameters t. Die acht in den
Prüfern gespeicherten ganzzahligen affinen D4-Abbildungen beschreiben
deshalb alle Bilder einer Klasse. Das Padding H=20711/50000 ist größer
als sqrt(2)-1 und damit ein gültiger äußerer Winkelabschluss.

Für jede ausgewählte Klassen-Posekachel werden **alle** D4-Bilder der
zugehörigen Klasse mit ihrer geschlossenen rationalen (x,y,t)-Kachel
geschnitten. Leere Schnitte entfallen. Die Vereinigung aller nichtleeren
Schnitte enthält jede tatsächlich in der Kachel liegende Pose dieser
Klasse. Ihre koordinatenweise äußere Rechteckhülle enthält weiterhin
die ganze Vereinigung. Kein D4-Bild wird anhand einer Referenzstellung
ausgewählt. Eine leere vollständige Schnittliste würde die Klassen-
Kachelzuordnung bereits ausschließen.

Die 17 Slots besitzen die ursprünglichen Klassenanzahlen; die Zuordnung
ist ein bedingter Satz über **diese** gemeinsame Klassen-Kachelbelegung.
Ein Ausschluss solcher Slots verbietet die betreffende Belegung. Er
ist keine Behauptung, dass alle Packungen im gesamten Klassenknoten
gerade diese Kacheln benutzen. Seine globale Überdeckung bleibt separat.

## 2. Komposition mit einer geometrischen Karte — BEWIESEN

Ein geometrischer Kartenbaum, dessen 17 Zentren und Radien genau die
äußeren Schnitthüllen bilden, schließt die Klassen-Kachelbelegung aus,
wenn er das ganze Fenster schließt. Der Überdeckungsprüfer vergleicht
alle Kartenkoordinaten rational und prüft den Hash der Schnittdatei.
Eine bloße numerische Zensusnähe liefert keine zusätzliche Hypothese.

Ein schon teilweise bewiesener **breiterer** Kartenbaum darf seine
bereits ausgeschlossenen Zweige unverändert behalten. Nur unter den
noch offenen Zweigen können die Klassenhypothesen nachgetragen werden.
Das optionale Kopfobjekt `class_pose_cover` enthält die vollständige
Schnittdefinition. Seine ursprünglichen Kachelgrenzen müssen genau den
ursprünglichen Kopf-Zentren und -Radien der Karte entsprechen. Die
unabhängigen Prüfer rekonstruieren die äußeren Klassenhüllen selbst.

## 3. Neue Knoten und bedingtes Prüfungsurteil — BEWIESEN

`class_pose_restrict` schneidet die aktuell abgeleitete Zweigbox mit den
äußeren Klassenhüllen in allen Koordinaten. Bei nichtleerem Schnitt
werden Zentren und Radien exakt aus den Schnittintervallen abgeleitet;
der Knoten hat genau ein Kind. `class_pose_empty` ist ein Blatt und
erfordert mindestens ein exakt leeres Schnittintervall. Kein zusätzlicher
LP- oder Float-Zeuge ist hierfür nötig. Alle bereits gewählten Kontakt-
und Trennhypothesen bleiben erhalten.

Das neue Prüfungsurteil benennt ausdrücklich eine
`CLASS_RESTRICTED_LOCAL_CHART`. Es bezieht die im Kopf genannten
Klassenmitgliedschaften als Voraussetzungen ein. Ein beliebiges
unbeschränktes Quadratfenster wird nicht als ausgeschlossen bezeichnet.
`full_test_node_closed` bleibt false. Ein späterer Ganzknotenreplay muss
sämtliche möglichen Klassen-Kachelbelegungen vollständig abdecken.

**VERIFIZIERT-EXAKT:** Die Klassen-/Kachelschnittdatei hat SHA-256
`0fe50b1738daa384187e9b95eb20194a91b3e11eb2e4a19a7bc98b999bda6245`.
Python und JS rekonstruieren alle acht D4-Möglichkeiten und die ganzen
äußeren Hüllen. Fünf beschädigte Schnitt-/Anzahl-/Klassen-/Vorzeichen-
Angaben werden beidseitig verworfen. Der neue Baumknotentyp wird getrennt
mit positiven und negativen Kontrollen geprüft.
