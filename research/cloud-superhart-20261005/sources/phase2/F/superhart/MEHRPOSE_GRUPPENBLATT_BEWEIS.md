# Exaktes geometrisches Mehrpose-Gruppenblatt

**BEWIESEN:** Ein Gruppenblatt besteht aus siebzehn Slotgruppen. Jede Gruppe gehört zu einer festgelegten Klasse und enthält eine endliche Liste rationaler Lage-/Halbwinkel-Poseboxen. Diese endlichen Listen sind Teil der Aussage; es wird nicht vorausgesetzt, dass sie bereits alle Posen eines Testknotens abdecken.

Ein geprüfter Klassen-/Boxschnitt bildet alle acht D4-Bilder der kanonischen Klassenbox mit den passenden signierten Halbwinkelintervallen. Für jeden Slot enthält seine äußere Schnittbox sämtliche zulässigen Klassenposen aus der Vereinigung der angegebenen Poseboxen. Der vorhandene unabhängige geometrische Kartenreplay schließt entweder diese äußeren Schnittboxen aus (`outer_box_composition`) oder die ursprünglichen Slotboxen unter eingebetteten vollständigen Klassenhypothesen (`embedded_class_cover`). Alle siebzehn Klassenanzahlen müssen mit dem Klassenprofil übereinstimmen; die Kartenlabels und Slots werden bijektiv zugeordnet. Damit ist eine Packung mit je einem Quadrat in jeder Slotgruppe unmöglich.

## Kapazität eins je Slotgruppe

Jedes Einheitsquadrat enthält die offene Kreisscheibe vom Radius 1/2 um sein Zentrum. Zwei Quadrate einer Packung haben deshalb Zentrumsabstand mindestens 1. Hat die äußere Lagebox einer Slotgruppe Koordinatenausdehnungen a,b mit **a²+b²<1**, dann liegen je zwei darin enthaltene Zentren im Abstand <1. Die Slotgruppe besitzt somit Kapazität eins, unabhängig von ihren Neigungen. Diese rationale strikte Durchmesserprüfung ist Bestandteil des Gruppenprüfers.

Die endlichen Variablenselektoren der siebzehn Slotgruppen müssen außerdem paarweise disjunkt sein. Ein Belegungsmodell ordnet jedem der siebzehn Quadrate genau eine Klassen-Posevariable zu. Jede Slotgruppe kann höchstens eine ausgewählte Variable tragen. Falls die Summe aller Variablen in der Vereinigung der Gruppen 17 wäre, müsste jede Gruppe genau ein Quadrat enthalten. Das widerspricht dem vollständigen geometrischen Kartenabschluss. Folglich ist die gültige gemeinsame Zählzeile

Σ_{Variable in der Vereinigung der 17 Slotgruppen} x_Variable ≤16.

Ohne die Kapazität-eins-Prüfung wäre diese lineare Zeile nicht allein aus einem lokalen Siebzehn-Kartenausschluss ableitbar: Mehrere Quadrate könnten dieselbe Slotgruppe besetzen, während eine andere leer bliebe. Der Prüfer darf diese Voraussetzung nicht weglassen.

## Logische Komposition und Grenzen

Klassen-/Schnittdatei und geometrische Kartendatei werden durch SHA-256 gebunden. Jeder aufgeführte Posekasten muss vollständig in seiner ursprünglichen Slotbox liegen. Die Klassen, Gesamtanzahl siebzehn, T und Kartenwurzel werden rational abgeglichen. Beide unabhängigen Prüfer spielen den vollständigen Kartenbaum nach; ein offenes Blatt weist das Gruppenblatt zurück.

Dies liefert einen exakt geprüften Gruppenausschluss und eine notwendige Zeile für die globale Belegung. Ganze Testknoten werden erst ausgeschlossen, wenn eine vollständig geprüfte globale Poseüberdeckung zusammen mit einem vollständigen Belegungs-Ausschlussbaum vorliegt. **OFFEN:** Dieser globale Abschluss fehlt weiterhin.
