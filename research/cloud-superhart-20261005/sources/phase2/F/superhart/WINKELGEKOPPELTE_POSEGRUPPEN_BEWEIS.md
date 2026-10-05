# Endliche Posegruppen mit gekoppelter Lage und Neigung

**BEWIESEN:** Ein Slot besitzt eine endliche Liste von Klassen-Poseboxen.
Die Boxen sind mit einem festen rationalen Winkelband gekennzeichnet.
Für jedes Band wird die äußere x-/y-Hülle nur der zu diesem Band gehörenden
Poseboxen gebildet. Ihr rationaler Klassen-/Boxschnitt betrachtet sämtliche
acht gemeinsamen Bilder der kanonischen Einzelklasse mit den richtigen
Winkelvorzeichen. Seine koordinatenweise äußere Hülle enthält alle
tatsächlichen Klassenquadrate der angegebenen Poseboxen dieses Bandes.

Die Ladungsdomäne ist die **Vereinigung** dieser Bandstücke. Ein negatives
Winkelstück wird ausschließlich für die Auswertung der D4-invarianten
Einzelladung gespiegelt, wie in `MEHRPOSE_LADUNGSBLATT_BEWEIS.md`.
Lage und Neigung verschiedener Bänder werden nicht miteinander kombiniert.
Die äußeren Hüllen dürfen zusätzliche Posen enthalten; sie schwächen den
Ausschluss, schließen aber keine tatsächliche zugehörige Pose aus.

Ein globales rationales Intervallnetz auf [0,20711/50000] kann zur
Minimumbepreisung benutzt werden. Für ein Bandstück werden genau die
Netzintervalle ausgewertet, die dessen geschlossenes Winkelintervall
schneiden. Jeder wirkliche Winkel des Stücks gehört mindestens einem
solchen Netzintervall. Der strikt enthaltene Kern und die äußere
Eltern-Zentrumshülle des ganzen Netzintervalls bleiben konservativ,
auch wenn das Netzintervall die Stückgrenze geringfügig überschreitet.
Das Minimum über diese erweiterten Bereiche ist deshalb eine gültige
Ladungsuntergrenze. Ausschließlich aufgrund disjunkter Winkelintervalle
übergangene Stücke werden nicht benötigt.

Für die endgültige unabhängige Prüfung darf alternativ jede Stückkette
genau an den hergeleiteten rationalen Bandgrenzen beginnen und enden.
Die abgegrenzte Kette muss vollständig sein; ihre Minima sind neu zu
prüfen. Ein numerischer Suchwert wird nicht als identisch mit diesen
exakten Minima vorausgesetzt.

Freie Restklassen und die gemeinsame Summe haben dieselbe bewiesene
Bedeutung wie beim Teilmusterblatt. Für eine Zählzeile müssen die festen
Slotgruppen zusätzlich paarweise disjunkte endliche Selektoren und
Kapazität eins besitzen. Die hierfür geprüfte Mittelpunktbox ist die
äußere Hülle **aller** Bandstücke eines festen Slots; das Durchmesserquadrat
muss rational strikt kleiner als eins sein.

**OFFEN:** Ein vollständiger gemeinsamer Ausschluss der hier untersuchten
breiten Nachbargruppen ist noch nicht nachgewiesen. Die Gültigkeit dieser
Domänenkonstruktion wird nicht mit ihrem Erfolg gleichgesetzt.

## Exakte Zertifikatssemantik

**BEWIESEN:** `charge_pose_band_pattern_exclusion_v1` speichert die Klassen, endlichen Pose-Selektoren, freien Restslots und die gemeinsame Zählkappe m−1. Beide Kompositionsprüfer berechnen unabhängig für jedes vorhandene Winkelband die rationale Lagehülle seiner Selektoren, sämtliche D4-Klassenschnitte und die positiven Einzelladungsstücke. Die gespeicherten Stückboxen und vollständigen Winkelketten müssen exakt mit dieser Herleitung übereinstimmen. Die Stückminima werden durch den gewöhnlichen unabhängigen Ladungsprüfer neu berechnet; Γ eines Slots ist ihr Minimum. Strikt positive gemeinsame Reserve rechtfertigt die bedingte Musteraussage und ihre Zählzeile. Eine vorhandene breitere Klassen-/Posehülle bindet die Klassenanzahlen und stellt die geprüfte Kapazität eins der festen Slotgruppen sicher; sie ersetzt keine Bandstückherleitung.
