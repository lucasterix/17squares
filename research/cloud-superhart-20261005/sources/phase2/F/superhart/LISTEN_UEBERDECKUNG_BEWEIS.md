# Endliche Überdeckung ausdrücklich gelisteter Posebelegungen

**BEWIESEN.** Sei A eine ausdrücklich endliche Liste von Belegungen,
jede aus 17 verschiedenen Posebezeichnern und den vorgegebenen
ursprünglichen Klassenanzahlen. Sei für jeden Pooleintrag p eine
Pose-Selektormenge S_p mit geometrisch gültiger Zählkappe u_p
unabhängig exakt geprüft. Gilt für jedes a∈A mindestens einmal

    #(a∩S_p)>u_p,

so kann keine tatsächliche Packung eine der Belegungen aus A besitzen.
Beweis: Eine tatsächlich realisierte gelistete Belegung a verletzt die
zugehörige gültige Zählkappe. Das ist ein Widerspruch.

Die Mengenüberdeckung allein behauptet keine Vollständigkeit von A.
Insbesondere sagt die Überdeckung einer endlichen Ein-Koordinaten-Liste
nichts über andere räumliche Belegungen oder mehrere gleichzeitige
Änderungen. Eine solche Liste darf kein Ganzknotenblatt ersetzen.

**VERIFIZIERT-EXAKT, mit separat geprüften geometrischen Komponenten:**
`tools/finite_neighbour_coverage.py --exact` und
`tools/finite_neighbour_coverage.js` rekonstruieren unabhängig die
eindeutigen Posebezeichner, Klassenanzahlen, Selektormengen und alle
verletzten Zählkappen. Komponenten, deren vollständige Python-/JS-
Prüfprotokolle vorliegen, werden samt SHA-256 gebunden. Der Listenprüfer
wiederholt die Ladungsminima nicht; sie sind explizite separat geprüfte
Abhängigkeiten. Diese Stufung entspricht keiner Behauptung über einen
ungeprüften Float-Grafen. Die Listenprüfung benötigt dessen Kanten nicht.

Der registrierte Pool umfasst die Ausgangsbelegung und 767 ausdrücklich
gelistete andere Belegungen. Alle elf bedingten Muster besitzen Kappe
neun auf ihre jeweils zehn kapazitätsbeschränkten Slotgruppen. Die
Prüfer erklären ausdrücklich `complete_global_pose_enumeration=false`
und `whole_test_node_closed=false`. Für Lean genügen hier endliche
Mengen-/Listensummen und die einzeln formalisierten Komponenten.
