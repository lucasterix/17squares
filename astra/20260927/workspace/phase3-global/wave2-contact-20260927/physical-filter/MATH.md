# Soundness des physischen Generatorfilters

Das gepinnte universelle Kontaktkomplexlemma garantiert an jedem lokalen Minimierer e_L=Σλ_r w_r mit λ_r≥0. Die physischen Endpunkt-/Extremalnormalen-Wrenches lassen sich als aktive G5-Vertex-an-Kante-Gradienten darstellen, gegebenenfalls aus verschiedenen gültigen Separationsstücken desselben Paars.

Die geerbte Geometrie nimmt pro Paar beide Körperrollen und je vier gerichtete Kantennormalen auf. Ein vollständiges Stück wird ausschließlich verworfen, wenn mindestens eine seiner vier Zeilen eine strikt negative Intervallobergrenze hat. Eine Einzelzeile wird als möglicherweise aktiv geschützt, wenn ihre Untergrenze≤0 ist; wegen des Stücktests liegt ihre Obergrenze≥0. Gleichheiten bleiben erhalten. Ein über die ganze Box strikt trennendes Stück erlaubt, das gesamte Paar zu überspringen, denn dann gibt es dort keinen physischen Kontakt.

Neu: Sei p_a der betreffende Vertex von A und B das Quadrat, dessen Kantenstützgerade die Normale liefert. Für einen physischen Generator muss p_a∈B gelten. Dies ist äquivalent zu m·(p_a−c_B)≤1/2 für sämtliche vier gerichteten Kantennormalen m von B. Liefert die rationale Intervallauswertung für eine dieser Projektionen eine Untergrenze>1/2, ist diese physische Bedingung in der ganzen Box unmöglich und der Generator darf entfallen. Die Normale entgegengesetzter Richtung ist enthalten; negative Projektionen werden somit nicht vergessen. Kein Mittelpunkturteil, keine numerische Toleranz und kein Schließen einer strikten Ungleichung werden verwendet. Wandgeneratoren bleiben vollständig unverändert.

Die verbleibenden Intervalle überdecken weiterhin jeden realen physischen Generator aller Posen in der Box. Ihr Gradient verwendet θ-Geschwindigkeiten und die Formel n_B·(c_A−c_B+w_A)−1/2. Die Winkelparameter t dienen nur der rationalen Trigonometrie. Die künstlichen räumlichen und Winkel-Boxgrenzen werden nicht als mechanische Constraints hinzugefügt.

Findet der exakte Checker ein rationales v mit v_L=−1 und inf(w_r·v)≥0 für **alle** verbliebenen Generatorintervalle, folgt für einen hypothetischen Minimierer:

−1=e_L·v=Σλ_r(w_r·v)≥0.

Der Widerspruch beweist NO_MINIMIZER_CONE auf der ganzen Box. Gleichheit in einzelnen Dotprodukten ist ausdrücklich erlaubt. Dieses Argument behauptet keinen tatsächlich zulässigen direkten Bewegungspfad; es trennt die notwendige Gleichgewichtsbedingung ab. Insbesondere darf der frühere strikte Rowcover-Abstiegstest nicht mit dem jetzigen schwachen Kegeltest gleichgesetzt werden.

Beide neuen Vergleichsarme verwenden denselben schwachen Kegeltest. Die alte Vereinigungsmenge ist ebenfalls eine sichere äußere Menge aller physischen Generatoren. Deshalb ist ein dort erfolgreicher Vektor ebenso gültig, selbst wenn unphysische Einzelzeilen zusätzlich enthalten sind. Die Auswahl unterschiedlicher SAT-Stücke im selben Paar wird in beiden Armen erlaubt.

LP-Ergebnisse sind bloße Vorschläge. Variable positive/negative Geschwindigkeitsanteile und rigorose Gradientintervallendpunkte liefern eine numerische robuste LP. Erst die direkte Fraction-Nachprüfung des rationalisierten Geschwindigkeitsvektors entscheidet. Ein nicht gefundenes oder nicht exakt zertifiziertes Resultat bleibt OPEN. Die Geschwindigkeitskappe20 und der begrenzte Rationalisierungsversuch begründen keine Vollständigkeit des Suchalgorithmus.
