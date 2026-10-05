# Wiederverwendung rein logisch implizierter Solverklauseln

**BEWIESEN (Boolesche Logik).** Die Geometriegültigkeit der Basis-CNF
ist eine separate Voraussetzung.

Sei F die unveränderte Basis-CNF. Werden die Literale einer Klausel C
negiert und führen Unit-Schritte mit Klauseln aus F und bereits aus F
implizierten Klauseln zu einer leeren Klausel, so ist F AND NOT C
unzulässig. Also gilt F => C. Induktion über die gespeicherte
RUP-Schrittfolge beweist jede wiederverwendete Klausel.

Alle Antezedenten sind entweder an die originale CNF-Zeilennummer und
Literalfolge gebunden oder zuvor exakt bewiesene RUP-Folgerungen.
Löschzeilen verändern diesen logischen Schluss nicht: Eine gelöschte
Klausel bleibt eine logische Folgerung der ursprünglichen F. RAT-Zeilen
und ihre abhängigen Zeilen werden ausgeschlossen. Es genügt hier nicht,
dass eine Solvertransformation bloß Erfüllbarkeit erhält.

Bei einer späteren Erweiterung F AND G mit geometrischen Bedingungen
bleiben die Folgerungen wahr, denn F AND G => F => C. Ihre Aufnahme
spart Sucharbeit, verändert jedoch die restlichen möglichen Pose-
Belegungen nicht. Hilfsvariablen der Basis bleiben fest dieselben.

Ein partielles Suchprotokoll wird damit ausdrücklich nicht als
UNSAT-Zertifikat umgedeutet. Nur einzeln durch Unit-Propagation
bewiesene Folgerungen werden übernommen. Ein vollständiger geometrischer
Ausschluss erfordert weiterhin die vollständige Poseüberdeckung,
gültige Basisbedingungen und einen vollständigen Restbelegungsnachweis.
