# Ladung unter einer gemeinsamen Wandpaarwahl

**BEWIESEN unter geprüften Ladungsminima und gültigen Posekonflikten.**
Es gelten die Voraussetzungen und die genau eine Zweierbelegung y aus
`WANDPAAR_KORRELATION_BEWEIS.md`. Ein gültiges nichtnegatives Ladungssystem
besitzt Kappe M. Für jede Pose v sei q_v eine Untergrenze der Ladung jedes
Einheitsquadrats in deren vollständigem kontinuierlichen Gebiet.

Die übrigen Quadrate sind nach ihren ursprünglichen Klassen und gegebenenfalls
bereits zwangsläufigen physischen Rollen in Gruppen G aufgeteilt, mit festem
Inventar n_G. Für ein zulässiges gewähltes Wandpaar e={u,v} setze

    gamma_G(e) = min {q_j : j in G, (j,u),(j,v) keine Konfliktkanten}.

Ist eine solche Menge bei n_G>0 leer, ist e unzulässig. Ansonsten erhält
jedes Quadrat dieser Gruppe bei Auswahl von e wenigstens gamma_G(e),
weil es mit beiden tatsächlichen Wandquadraten nicht überlappen darf.
Dabei ist eine wiederholte Verwendung desselben Minimums für n_G Quadrate
eine Untergrenze, keine Behauptung, dass sie die Minimumspose mehrfach
besetzen könnten.

Wähle eine Teilmenge B dieser übrigen Gruppen. A enthält die übrigen
Quadrate, einschließlich der beiden Wandquadrate. Dann gilt notwendig

    Sum_(j in Posen von A) q_j x_j
       + Sum_(e) (Sum_(G in B) n_G gamma_G(e)) y_e <= M.

Beweis: In einer tatsächlichen Packung ist genau ein y_e=1. Für jedes
Quadrat in A ist q_j eine gültige Unterladung. Für jedes in B ist die
obige bedingte Unterladung gültig. Beide Teilmengen sind disjunkt und
erfassen alle Quadrate genau einmal. Die Summe ist daher höchstens die
Gesamtladung und diese höchstens M. Die kontinuierliche LP-Relaxation
dieser notwendigen Zeile bleibt eine gültige Ausschlussrelaxation.
Mehrere verschiedene B, Ladungssysteme oder Zweierwände liefern gleichzeitig
notwendige Zeilen. Sie werden nicht addiert und zählen kein Quadrat doppelt.

Die drei physischen besetzten Eckrollen sind im vorhandenen gemeinsamen
Hug-Fall jeweils einzeln besetzt; sie dürfen somit drei Gruppen bilden.
Eine solche Rolle darf nicht ohne bewiesene Rahmenzuordnung vorausgesetzt
werden. Eine Einzelfaltung wird nur für die D4-invariante Ladungsauswertung
verwendet, während Konflikte und Paarwahl auf der gemeinsamen physischen
Geometrie bleiben.

**NUMERISCH:** Der Pilot benutzt Float-Minima, den Float-Konfliktgraphen
und die ausdrücklich protokollierten notwendigen Spaltengrenzen eines
Wandzahlfalls. Eine exakte Instanz muss diese Eingaben unabhängig prüfen.
Diese Semantik liefert noch keine globale Überdeckung der zehn Wandzahlen
und keinen Hauptbaumabschluss.
