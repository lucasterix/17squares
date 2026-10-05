# Gebundenes Blatt mit vollständiger D4-Bildüberdeckung

**BEWIESEN.** Das Blattformat `tied_d4_projection_cover_v1` gilt für die
gebundene Semantik des Rahmenprogramms: Aus einer Packung nach Streckung
der Zentren auf Seite T liegen n_k verschiedene Quadrate in der D4-Hülle
der kanonischen Klasse k. Die Summe der n_k ist 17.

## 1. Physische Bilder und Unterpackung

Für jede behaltene Klasse werden n_k Slots angelegt. Jeder Slot hat die
acht D4-Bilder seiner Lagebox und seines positiven Halbwinkelintervalls.
Vierteldrehungen verändern den Quadratwinkel modulo π/2 nicht;
Spiegelungen negieren den Halbwinkel. Es werden keine Bilder weggelassen
und keine per-Quadrat-Spiegelungen als globale Symmetrie ausgegeben.

Weggelassene Klassen sind zulässig, weil jede Unterfamilie einer Packung
eine Packung bleibt. Für den ersten behaltenen Slot darf sein Bildindex
0 sein: Eine gemeinsame inverse D4-Transformation bringt sein tatsächliches
Bild in das kanonische Stück und permutiert nur die vollständigen Bildlisten
der anderen Slots. Innerhalb einer Klasse dürfen die Bildindizes durch
Umbenennung ihrer Quadrate aufsteigend sortiert werden. Der verankerte
Index 0 ist dabei minimal und bleibt der erste Slot seiner Klasse.

Das Strecken der Zentren bewahrt die Packung: Eine trennende Seitenrichtung
mit Abstand mindestens der Supportsumme bleibt nach Multiplikation des
Zentrendifferenzvektors mit T/L≥1 trennend. Die enthaltenen Einheitsquadrate
bleiben in [0,T]², weil ihr Wandabstand ebenfalls mit T/L wächst.

## 2. Gültige Ausschlussbelege

- **Kreismittelpunktsbeleg:** Jede Einheitsquadrat-Innenfläche enthält
  die offene Kreisscheibe mit Radius 1/2 um ihr Zentrum. Ist der maximale
  quadrierte Abstand zweier Lageboxen strikt kleiner als 1, können diese
  beiden Slots nicht zugleich belegt sein.
- **Vollständiger Paarbeleg:** Für jede der acht trennenden Seitenrichtungen
  eines Quadratpaares liegt ein bewiesener negativer Vertexausdruck vor.
  Winkelabhängige Wandgrenzen sind nach
  `WANDHOEHEN_PAARKONFLIKT_BEWEIS.md` zulässig.
- **Projektionskette oder gemeinsame Projektion:** Die vollständigen
  acht Richtungen begründen jede Paarzeile. Ihre positive Kombination
  ergibt einen strikten rationalen Widerspruch gemäß den vorhandenen
  Projektionsbeweisen.
- **Vollständige lokale Quadratkarte:** Die rohen Wand- und Vertexpolynome,
  sämtliche Optionen und Winkel-/Lageintervallteilungen werden nach
  `verify_poly_chart.py` und `verify_poly_chart.js` geprüft. Die Anfangsbox
  muss mit den angegebenen physischen Slotbildern genau übereinstimmen.

Jeder Beleg schließt die gleichzeitige Auswahl seiner bezeichneten Bilder
aus und damit auch jede vollständige Auswahl, die diese enthält.

## 3. Endliche Überdeckung

Der Prüfer rekonstruiert die acht Bilder aus den ursprünglichen Klassen.
Dann prüft er alle Paar- und Mehrfachbelege und die gesamte endliche
Auswahlmenge mit Verankerung und Sortierung. Erst wenn jede Auswahl einen
geprüften Ausschluss enthält, ist das gebundene Blatt geschlossen.
Ein SAT-Status oder eine Liste ausgeschlossener Belegungen allein genügt
nicht. Python und JS müssen den vollständigen Abschluss getrennt bestätigen.

Da jede hypothetische Packung eine zulässige Auswahl erzeugt und jeder
solche Fall ausgeschlossen ist, enthält der gebundene Knoten keine Packung.
Ein unvollständiges Blatt mit offener Auswahl bleibt OFFEN.

## 4. Enthaltenheit und Einbindung gewöhnlicher Baumteilungen

Eine ausgeschlossene Anfangsbox darf eine äußere Hülle der ausgewählten
physischen Slotbilder sein. Die in Abschnitt 2 zunächst verlangte exakte
Boxgleichheit wird dadurch verallgemeinert: Ist jedes Bild vollständig in
seiner Kartenzeile enthalten, würde eine Packung der Bilder eine Packung im
ausgeschlossenen Kartenkasten ergeben. Die Enthaltenheit ist in sämtlichen
Lage- und Halbwinkelkoordinaten rational zu prüfen. Zusätzliche Kontaktannahmen
müssen separat exakt übereinstimmen. Die freien Kartentypen und kartesischen
Bildgruppen sind in `BILDPRODUKT_BLATT_BEWEIS.md` festgelegt.

Ein `closed_exact_geom`-Blatt in `tied_partial_subtree_v1` bedeutet den
vollständigen Ausschluss seines Klassenprofils durch eine solche Bildüberdeckung.
Sein Profil muss mit dem quellgebundenen Zertifikatsprofil bis auf Reihenfolge
und bedeutungslose Namen übereinstimmen: Lagebox, n, k0, k1 und signs werden
exakt verglichen. Bei einer gewöhnlichen Neigungsteilung [i,t,cut] sind alle
n_i+1 Zählkinder nach `tbnb_certify.split_children_tied` erforderlich. Die
abgeschlossenen Intervalle dürfen den Grenzwinkel doppelt enthalten; das
bewahrt die Überdeckung. Ein abgeschlossener Sohn und ein offener Sohn
ergeben einen **partiellen** Baum. Der Adapter prüft zuerst jede neue
geometrische Blattsemantik frisch und danach `tbnb_certify.replay`; der
Strukturreplay allein prüft keine geometrischen Belege. JavaScript prüft die
gewöhnliche Teilung und die Blattüberdeckung unabhängig.
