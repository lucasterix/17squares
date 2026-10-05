# BEWIESEN: notwendige bedingte Kernverträglichkeit

Sei eine gültige endliche Poseüberdeckung mit Kapazität eins je Posevariable
gegeben, zusammen mit einem gültigen Konfliktgraphen G. Ein Kernprofil
verlange genau drei verschiedene Quadrate einer ausdrücklich bezeichneten
Kernklasse. Jede Packung wählt dann drei verschiedene Posevariablen dieser
Klasse, deren drei Paarungen keine G-Kante enthalten.

Fixiert man eine Pose j außerhalb der Kernklasse, müssen drei solche Kernposen
zusätzlich sämtlich mit j verträglich sein. Enthält der Komplementgraph auf
dieser kompatiblen Kernmenge keine Dreierclique, ist j unmöglich. Fixiert man
eine Kernpose j selbst, benötigt man zwei weitere verschiedene Kernposen,
die miteinander und mit j verträglich sind. Fehlt eine Zweierclique dieser
Restmenge, ist auch diese Kernpose unmöglich.

Das ist eine unmittelbare Folge der drei tatsächlich vorhandenen Quadrate,
keine neue Behauptung einer geometrischen Kapazität aufgrund einer Zelllage.
Die zugelassene Posemenge enthält alle Winkelbänder und deren gemeinsame
Konflikte. Bereits aus gültigen notwendigen Bedingungen ausgeschlossene
Posen dürfen aus den Restmengen entfernt werden. Wiederholte Anwendung
erhält dadurch ebenfalls alle Packungen.

Eine vollständige endliche Clique-Suche genügt als Ausschluss der Restmenge.
Für k=2 ist jede Kante zu prüfen; für k=3 jeder erste Vertex und jede Kante
in seiner höheren Nachbarschaft. Der Bitmengenalgorithmus verifiziert genau
diese Überdeckung; erfolgreiche Zeugen beschleunigen nur Fälle, die nicht
ausgeschlossen werden. Ein fehlgeschlagener Suchlauf verwendet keinen
begrenzten heuristischen Suchabbruch.

**Wichtige Voraussetzung:** Ein Float-Konfliktgraph liefert hier nur einen
NUMERISCHEN Pilot. Vor einem exakten Profilabschluss müssen die genutzten
Konflikte, die kontinuierliche Poseüberdeckung und die vollständige endliche
Restmengenrechnung unabhängig bestätigt werden. Der vorliegende Satz beweist
die logische Form dieser Folgerung, nicht automatisch die konkreten Graphdaten.
