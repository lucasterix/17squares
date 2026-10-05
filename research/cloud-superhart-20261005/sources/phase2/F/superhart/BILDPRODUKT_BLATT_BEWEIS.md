# BEWIESEN: geometrische Produktkarte für mehrere physische Bildbelegungen

Für jede ausgewählte Quadratkopie besitzt ein gebundener Klassenknoten eine
endliche Menge ihrer acht physischen D4-Bilder. Die Kopien werden nur benannt;
es erfolgt keine unabhängige Änderung ihrer physischen Posen. Eine gemeinsame
D4-Transformation darf die erste Kopie auf Bild null bringen. Gleiche
Klassenkopien dürfen nach einer gespeicherten Permutation der acht Bildnummern
geordnet werden, in der Bild null minimal ist. So bleibt die verankerte erste
Kopie auch nach Sortieren ihrer Klasse die erste Kopie. Die sieben übrigen
Bildnummern dürfen beliebig geordnet sein. Die vollständige Bildmenge und die Ordnung sind
beim unabhängigen Replay ausdrücklich zu rekonstruieren.

Eine Produktkarte besteht aus einer vollständig ausgeschlossenen rationalen
Polynomkarte für k verschiedene Quadrate und k nichtleeren Bildgruppen G_i.
Jede Gruppe gehört zu einer einzigen Quadratkopie, diese Kopien sind verschieden.
Der physische Lage-/Winkelkasten jedes Bildes in G_i liegt vollständig im
Kasten der i-ten Quadratzeile der Polynomkarte. Der enthaltene Produktbereich
Π_i G_i kann daher keine Packung enthalten. Dies folgt unmittelbar aus dem
bereits bewiesenen vollständigen Polynomabschluss; weder Mittelwerte noch
numerisch ähnliche Posen genügen für die Enthaltenheitsprüfung.

Der Kartentyp in tied_d4_projection_cover_v1 heißt poly_box_product und speichert
Datei, SHA-256, poses (Zuordnung der Polynomzeilen zu Kopien) und groups.
Zusätzliche Kontakt- oder Klassenrestriktionshypothesen einer lokalen Polynomkarte
werden für diesen freien Produktblatttyp nicht zugelassen. Kontaktkarten werden
weiter nur mit exakt passenden expliziten Kontaktgleichungen verwendet.

Unter der Voraussetzung genau eines Bildes je Kopie ist der Ausschluss von
Π_i G_i gleichbedeutend damit, dass mindestens eine betroffene Kopie ein Bild
außerhalb ihrer Gruppe wählt. Dies liefert unmittelbar eine einzige SAT-Klausel
über sämtliche komplementären Bildmöglichkeiten, ohne kartesische Aufzählung.
Der SAT-Erzeuger ist keine Beweistrustedbasis: Python enumeriert am Schluss die
verbleibenden vollständigen Belegungen direkt. JavaScript rekonstruiert die
Geometriekarten und prüft unabhängig mit Mengenpropagation und endlicher
Verzweigung, ob eine unbedeckte Belegung bleibt. Ein Produkt ist aktiv, solange
jede Gruppe noch gewählt werden kann; sind alle Gruppen erzwungen, liegt ein
bewiesener Widerspruch vor. Ist nur eine Gruppe unentschieden, müssen sämtliche
ihrer enthaltenen Bilder entfernt werden. Alle übrigen Fälle werden vollständig
verzweigt.

Bei einer alten Karte dürfen gleiche Klassenkopien umbenannt werden. Jede
Polynomzeile behält dabei ihren physischen Kasten; nur die Kopienzuordnung im
endlichen Modell ändert sich. Da alle Kopien derselben Klasse exakt gleiche
Bildmengen haben, erhält diese Umbenennung das Klassenprofil. Die gewählte
Bildordnung ist ausschließlich eine Symmetriebrechung solcher Kopien.

Ein Ganzknotenabschluss verlangt: gebundene Quellklassen, vollständige
D4-Rekonstruktion, gültige Normalisierungen, jede Geometriekarte vollständig
exakt geprüft und keine endliche Bildbelegung unbedeckt. Ein einzelnes Produkt
oder ein abgebrochener SAT-Lauf reicht nicht. Eine ursprüngliche Wurzel verlangt
zusätzlich den Replay aller übergeordneten Teilungen.

## Gemeinsame D4-Übertragung einer Unterpackung

Eine freie ausgeschlossene Karte für k Quadrate darf durch eine einzige
gemeinsame D4-Isometrie des Behälterquadrats übertragen werden. Die Isometrie
erhält Einheitsquadrate, Enthaltensein im Behälter und Disjunktheit der Inneren.
Eine Packung im übertragenen Kartenkasten ergäbe deshalb durch die inverse
Isometrie eine Packung im ursprünglichen ausgeschlossenen Kasten. Der Ausschluss
gilt ohne zusätzliche geometrische Annahme. Eine Vierteldrehung erhält den
Quadratwinkel modulo π/2; eine Spiegelung negiert ihn. Daher sind die übertragenen
Lage- und Halbwinkelintervalle weiterhin rationale Rechtecke.

Der Typ `poly_d4_box_product` speichert zusätzlich g∈{1,…,7}. Beide Prüfer
berechnen die vier transformierten Lageecken, die Intervallhülle und das
transformierte Halbwinkelintervall selbst. Erst danach wird jede Bildgruppe
auf vollständige Enthaltenheit geprüft. Kontakte oder Klassenrestriktionen der
Ursprungskarte sind in diesem Typ ausdrücklich unzulässig.

Die k Kartenzeilen müssen zu k verschiedenen Quadratkopien gehören. Sie müssen
weder alle siebzehn Kopien noch die Ankerkopie enthalten: Jede Packung ihrer
siebzehn Quadrate würde eine Packung dieser Untermenge liefern. Gleiche
Klassenkopien dürfen nach der Übertragung wiederum umbenannt werden, ohne die
physischen Kartenkästen zu ändern. Vollständigkeit verlangt weiterhin den
endlichen Replay; acht übertragene Karten allein behaupten keine Überdeckung.

## Weitere exakt geschlossene Kartenkörper

Der Enthaltenheitsbeweis benötigt lediglich den vollständigen Ausschluss des
Kartenkastens. Als Körper einer freien Produktkarte sind daher zusätzlich
`tilt_core_cavity_v1`, ein **vollständig** geschlossenes
`tilt_core_angle_cover_v1`, ein **vollständig** geschlossenes
`tilt_core_box_propagation_v1` sowie `core_angle_poly_cover_v1` und
`core_box_poly_cover_v1` zulässig. Ihre
Geometrie und unabhängige Prüfung sind in
`NEIGUNGS_KERN_HOHLRAUM_BEWEIS.md` definiert. Eine partielle Winkelüberdeckung
mit verbleibenden Winkelzellen ist kein zulässiger geschlossener Kartenkörper.
Das Feld `chart_closed` allein genügt niemals: Beide Prüfer müssen den
angegebenen Typ vollständig rekonstruieren und null offene Blätter bestätigen.
Kontaktannahmen einer zusammengesetzten Karte werden wie bei Polynomkarten
ausdrücklich gebunden; freie Produkte und D4-Produkte lassen solche Annahmen
nicht zu. Datei und SHA-256 beziehen sich auf den gesamten Kartenkörper,
einschließlich seiner gebundenen Teilzertifikate.


## Injektive Zuordnung ohne historische Klassenbindung

Eine freie Karte enthält keine Klassenrestriktion. Ihre Zeile i darf deshalb
zu jeder Quadratkopie eines Zielprofils gehören, deren ausgewählte vollständige
Bildbox in den physischen Kartenkasten der Zeile i passt. Verschiedene Zeilen
müssen zu verschiedenen Kopien gehören. Aus einer hypothetischen Zielpackung
würde durch Auswahl dieser Kopien unmittelbar eine Packung im ausgeschlossenen
Kartenkörper folgen. Die Klassenherkunft der beim Suchen verwendeten Zeilen
spielt für diese Implikation keine Rolle. Dies ist derselbe Produktblatttyp,
kein neuer Ausschlussgrund. Beide unabhängigen Prüfer prüfen diese injektive
Zuordnung und die rationale Enthaltenheit bereits ausdrücklich.
