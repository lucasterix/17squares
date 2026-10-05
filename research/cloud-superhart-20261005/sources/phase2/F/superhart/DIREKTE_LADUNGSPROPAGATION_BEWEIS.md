# Direkte begründete Ladungspropagation

**BEWIESEN, logische Semantik bei gegebenen notwendigen Ladungszeilen.**
Sei Σ a_i x_i≤B eine gespeicherte notwendige Ressourcenzeile mit a_i≥0
ganzzahlig und x_i∈{0,1}. Für jede endliche Menge S mit
Σ_{i∈S}a_i>B ist die Klausel OR_{i∈S}¬x_i eine logische Folgerung:
Alle x_i=1 würden die Ressourcenzeile verletzen. Bereits auf wahr gesetzte
Literale und ein weiteres noch unentschiedenes Literal dürfen zusammen
eine solche Menge bilden. Die Klausel erzwingt dann das falsche Vorzeichen
des letzten Literals. Ein falsifiziertes solches S liefert einen Konflikt.

Der native Hilfsalgorithmus liefert ausschließlich diese negativen
Überladungsklauseln; er darf also weder einen LP-Dual als Beweis behaupten
noch eine geometrisch unbewiesene Ungleichung hinzufügen. Jede ausgegebene
Klausel speichert die benutzte Ressourcenzeile und sämtliche positiven
Belegungsindizes. Das exakte Journal überprüft Σ a_i>B mit ganzen Zahlen.
Die Verwendung der beobachteten Belegungen, Zwischensummen und Lernzustände
ist lediglich eine Suchbeschleunigung. Ein unabhängiger Prüfer braucht
diese veränderlichen internen Zustände nicht zu rekonstruieren.

Die hier benutzten ganzzahligen Zeilen stammen aus der bereits bewiesenen
konservativen Rundungs- und Gruppierungssemantik. Ihre geometrischen
FLOAT-Quellen bleiben bis zu einem eigenen exakten Ladungsreplay NUMERISCH.
Ein exakter Überladungscheck beweist deshalb die Boolesche Folgerung aus
diesen festen Zeilen, nicht die gesamte physische Packungsbehauptung.

Bei einem vollständigen numerischen UNSAT sind alle extern ausgegebenen
Überladungsklauseln gemeinsam mit der Basis-CNF und den exakt geprüften
geometrischen Klauseln in einer unveränderlichen abschließenden CNF zu
speichern. Die dynamische Arbeits-CNF enthält alleine die geometrischen
Erweiterungen und ist ohne das Überladungsjournal kein vollständiger
Beweisgegenstand. Erst danach erfolgen unabhängiger Boolescher Replay,
exakte Prüfung der benötigten geometrischen und Ladungsquellen sowie
die vollständige Klassen- und Baumüberdeckung.
