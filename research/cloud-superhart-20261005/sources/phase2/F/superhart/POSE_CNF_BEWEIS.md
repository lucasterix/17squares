# Endliches Posemodell als Boolesche Schaltung

**BEWIESEN – kombinatorische Semantik.** Der vorliegende Graph und einige
Quell-Ladungszeilen sind NUMERISCH. Auch ein exakter CNF-Widerspruch schließt
ohne exakte Prüfung dieser geometrischen Voraussetzungen keinen ganzen
kontinuierlichen Packungsknoten.

Für jede Pose v stehe die Boolesche Variable p_v für ihre Wahl. Tote Posen
erhalten ¬p_v. Die vollständigen Graphblöcke und die binären Oder-Variablen
aus `BIKLIQUEN_UEBERDECKUNG_BEWEIS.md` werden übersetzt durch

    ¬a_left ∨ a_parent,
    ¬a_right ∨ a_parent,
    ¬a_parent ∨ a_left ∨ a_right,
    ¬a_I ∨ ¬a_J für jeden vollständigen Crossblock I×J.

An Blättern ist a=p_v. Diese Klauseln sind genau die dort bewiesenen
Oder- und Konfliktbedingungen. Weitere nach Domänenverengung bewiesene
Konflikte dürfen direkt durch ¬p_u∨¬p_v ergänzt werden.

## Zählung und Ladung

Ein vollständiger Halb-/Volladdierer ersetzt zwei/drei Bits derselben
Binärstelle durch ein Summenbit derselben und ein Übertragsbit der nächsten
Stelle. Das Summenbit ist das exklusive Oder; das Übertragsbit bei drei
Eingängen ist die Mehrheit. Die vier XOR- und sechs Mehrheitsklauseln
beschreiben jeweils ihre ganze Wahrheitstabelle. Durch wiederholte
Volladdierer werden gewichtete Eingangsbits zu zwei Wörtern verdichtet;
ein abschließender Übertragsaddierer liefert ihre genaue Summe. Die
Identität wird bei jedem Schritt erhalten. Konstanten null und eins werden
entsprechend ihrer Wahrheitstabellen entfernt. Gleichheit mit einer
ganzen Zählung verlangt jedes Ergebnisbit. Die obere Budgetgrenze wird
lexikographisch geprüft: Solange alle höheren Bits mit dem festen Budget
übereinstimmen, darf an einer Budget-Nullstelle kein Ergebnisbit eins sein.

Eine Quell-Ungleichung Σ c_i p_i≤B mit negativen c_i wird zunächst zu einer
Summe nichtnegativer Gewichte über p_i beziehungsweise ¬p_i umgeschrieben;
B wird dabei um die Beträge der negativen Koeffizienten erhöht. Für ein
positives ganzes s ersetze jedes Gewicht c≥0 durch floor(s·c) und das Budget
durch ceil(s·B). Jeder ursprüngliche Zeuge erfüllt diese gerundete
Ungleichung. `pose_sat_encode.py` führt die Rundung rational aus; die
gespeicherten Floatwerte werden dabei als exakte Binärrationale gelesen.
Dies beweist die notwendige Richtung bezüglich der **gespeicherten**
Quell-Ungleichung. Ihre Gültigkeit für kontinuierliche Packungen muss
gesondert exakt bewiesen werden.

Eine bereits durch den vollständig überdeckten Graphen implizierte
Kapazität-eins-Clique darf übersprungen werden. Dazu prüft der Erzeuger alle
ihre Crosskanten durch Ganzzahlbitmengen. Andere ganzzahlige Zählzeilen und
sämtliche gewünschten Ladungszeilen werden als Addiererschaltungen erhalten.
Die vollständigen Gewichte engerer Klassenprofile dürfen global verwendet
werden, aber ihre verengten Klassenminima oder Zählungen werden nicht
übertragen. Stattdessen werden Minima auf sämtlichen ganzen Quellklassen
und Posen erneut berechnet.

## Zeugnis und Widerspruch

Ein SAT-Zeuge wird gegen jede gespeicherte CNF-Klausel, die Klassenanzahlen,
den ganzen aktuellen Konfliktgraphen und die ursprünglichen Quellzeilen
geprüft. Ein solcher endlicher Zeuge ist keine wirkliche Packung; sein
kontinuierliches Fenster kann anschließend geometrisch ausgeschlossen
werden. Bei UNSAT schreibt das bereits lokal vorhandene CaDiCaL der
Lean-Toolchain eine LRAT-Ableitung. Erst ein unabhängiger LRAT-Replay beweist
den endlichen Widerspruch; danach bleiben die geometrischen und Ladungs-
Voraussetzungen unabhängig zu prüfen. Der Solverstatus alleine bleibt
NUMERISCH. Diese Blattform würde vollständige CNF-Übersetzungsdaten,
Graph-/Domänenzertifikate, Eingangsgewichte und ihre Prüfhypothesen sowie
die Ableitung mit SHA-256 für Baum-Replay und Lean benötigen.
