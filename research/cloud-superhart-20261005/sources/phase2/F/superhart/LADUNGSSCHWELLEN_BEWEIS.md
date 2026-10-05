# Zählschwellen aus einer vorhandenen Ladungskappe

**BEWIESEN, logische Folgerung.** Für nichtnegative ganzzahlige Kosten
a_i und Boolesche Belegungen x_i sei Σ a_i x_i≤B bereits notwendig.
Für jede positive ganze Zahl d ist dann

    d Σ_{a_i≥d} x_i ≤ Σ a_i x_i ≤ B.

Damit können höchstens floor(B/d) der Posen mit a_i≥d gewählt sein.
Diese Folgerung benötigt keinen neuen geometrischen Satz. Die geometrische
Gültigkeit ihrer ursprünglichen Ladungsquelle bleibt separat erforderlich.

Die zusätzliche CNF verwendet einen sequentiellen Zähler. Seine Variablen
s_ij bedeuten für die i ersten Literale, dass mindestens j wahr sind.
Die Klauseln erzwingen x_i⇒s_i1, s_(i−1)j⇒s_ij und
(x_i∧s_(i−1)(j−1))⇒s_ij. Sobald die vorigen k Literalpositionen
mindestens k Treffer enthalten, verbietet ¬x_i∨¬s_(i−1)k den nächsten
Treffer. Durch Induktion erzwingen k+1 wahre Eingaben einen Widerspruch.
Umgekehrt ist jede Belegung mit höchstens k Treffern erweiterbar, indem
man s_ij genau bei einer tatsächlichen Präfixsumme ≥j auf wahr setzt.
Das beweist die exakte existentielle Semantik der zusätzlichen Variablen.

Kosten, Schwellen, Kappen und Literalgruppen werden aus dem bereits
gespeicherten konservativ gerundeten Ladungssatz abgeleitet. Es entsteht
keine neue Normierung und keine neue Float-Ladung. Die Folgerungen sollen
die Boolesche Ausbreitung verbessern; ein Ganzknotenabschluss folgt daraus
erst nach einer vollständigen geprüften Überdeckung beziehungsweise
Unzulässigkeit des notwendigen Modells.
