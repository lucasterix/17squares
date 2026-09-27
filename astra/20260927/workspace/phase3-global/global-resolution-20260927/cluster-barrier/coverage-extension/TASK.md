# Vorab festgelegte Ergänzung – 27.09.2026

Ausgangspunkt sind exakt die 51 geometrisch verifizierten 15er-Zeugen aus ../arity15 bei L=187/40. Ihre gemeinsame Downward-Coverage deckt alle ≤5-Teilmengen, aber nicht alle 6-Teilmengen. Es wird keine gemeinsame 17er-Packung behauptet.

Algorithmus: Arity 14,13,...,1 absteigend. Für jede bisher durch keinen gespeicherten Zeugen enthaltene Teilmenge lexikographisch genau denselben festen Winkel-/SAT-Zweig-LP versuchen. Jeder zusätzliche rationale Zeuge muss vollständige exakte Geometrieprüfung bestehen. OPEN ist kein Ausschluss. Nach jeder Arity vollständige kombinatorische Coverage prüfen; bei erster vollständig abgedeckter Arity stoppen. Falls CPU-Limit 850s erreicht wird, nur vorhandene exakte Zeugen zählen. Maximal ein Rechenworker, keine Änderung alter Artefakte. Die resultierende Aritybarriere gilt nur für aus isolierter Teilpackungs-Unmöglichkeit abgeleitete Nogoods in diesen unverfeinerten Klassen.
