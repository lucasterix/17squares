# BEWIESEN: notwendige gewichtete Rest-Kernsuche

Unter den Voraussetzungen von BEDINGTE_KERNKAPAZITAET_BEWEIS.md seien außerdem
Γ_i gültige Klassenminima und M eine gültige globale Ladungskappe. Setze
Δ=M−Σn_iΓ_i. Jede Pose v der Klasse i trage eine gültige untere Pose-Ladung
p_v≥Γ_i. Die Zusatzladung d_v=p_v−Γ_i ist dann nichtnegativ. Für jede
tatsächliche Packung gilt Σ_(gewählten Posen v)d_v≤Δ.

Wählt man eine Pose j außerhalb der Dreier-Kernklasse, müssen drei weitere
Kernposen eine verträgliche Dreierclique bilden, alle mit j verträglich sein
und Zusatzladungssumme höchstens Δ−d_j besitzen. Ist j selbst eine Kernpose,
gilt dieselbe notwendige Aussage für zwei weitere Kernposen. Nicht betrachtete
Quadrate behalten Zusatzladung mindestens null. Existiert kein solcher
gewichteter Restclique-Zeuge, ist die Pose j ausgeschlossen.

Die vollständige Suche sortiert die nichtnegativen Gewichte aufsteigend.
Bei einer gewählten kleinsten Restposition v und noch k benötigten Plätzen
ist k d_v eine untere Schranke der Kosten. Ihr Überschreiten des Budgets
erlaubt einen beweisbaren Abbruch sämtlicher späterer Alternativen. Ansonsten
werden alle höheren verträglichen Nachbarn vollständig durchsucht. Gespeicherte
erfolgreiche Zeugen beschleunigen ausschließlich Fälle ohne Ausschluss.

Die konkrete Rechnung benutzt die ganzzahligen Ladungseinheiten der bereits
unabhängig geprüften Bucket-Überdeckung. Im Pilot bleibt der Konfliktgraph
FLOAT; deshalb ist ein fehlender Restzeuge zunächst NUMERISCH. Ein exaktes
Zertifikat benötigt zusätzlich gültige kontinuierliche Posedomänen, sämtliche
verwendeten Konflikte und einen unabhängigen Replay der gewichteten Suche.
