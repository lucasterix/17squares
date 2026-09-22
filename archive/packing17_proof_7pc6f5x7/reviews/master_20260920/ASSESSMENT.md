# Mathematische Bewertung der übergebenen Arbeit

Stand: 20. September 2026. Diese Prüfung betrifft die vorhandenen Dateien in
`/Users/lucas/Documents/ChatGPT/maths`. Es wurden keine öffentlichen Quellen,
Connectoren oder früheren Gespräche zur Mathematik durchsucht. Die neue
Benutzeranweisung erlaubt ausdrücklich, die bereits geleistete Arbeit anzusehen.
Externe Herkunftsangaben in vorhandenen Dateien werden als Herkunftsangaben
behandelt, nicht als unabhängiger Beweis.

## Gesamturteil

Die brauchbarsten Ergebnisse sind ein bereits vorhandenes geometrisches
Lean-Modell, historische Kernel-Prüfungen eines echten Schrankenintervalls und
eine konkrete algebraische Beschreibung eines aussichtsreichen Kandidaten.
Ein vollständiger Optimalitätsbeweis ist in den übergebenen Dateien nicht
enthalten. Das Manuskript `SOLUTION.tex` sagt dies selbst.

Die nächste Runde braucht zwei gleichzeitig laufende Tätigkeiten: die
Reparatur der konkreten Beweisprüfer und neue globale Ausschlüsse, die
Wechselwirkungen zwischen mehreren Quadraten verwenden. Weitere Zufallsstarts
oder ausschließlich bessere Punktgewichte wären gegenwärtig kein ausreichend
begründeter Hauptauftrag.

## Was tatsächlich als Grundlage vorhanden ist

| Aussage | Beleg | Prüfstatus dieser Durchsicht |
|---|---|---|
| Geometrisches Modell mit beliebigen orthonormalen Rahmen und disjunkten topologischen Inneren | `Square17/Geometry.lean` | Definitionen und wesentliche Brückensätze gelesen; keine versteckte Winkelbeschränkung in der Packungsdefinition gefunden |
| Untere Schranke 223/50 = 4,46 und obere Schranke 233777/50000 = 4,67554 | `Square17/Bounds.lean`, `reports/stage5-verification.log`, `Audit.lean` | Exakte Satztypen und früherer erfolgreicher Build mit 35 Axiomprüfungen vorhanden; heute nicht erfolgreich neu gebaut |
| Explizites Polynom P_t und rationale Funktion L(t) | `SOLUTION.tex`, `root_exact2.py`, `root_exact3.py` | Die eindeutige Zielwurzel und die algebraische Relation zu P_L wurden in dieser Durchsicht unabhängig mit rationaler Arithmetik erneut geprüft |
| Exakte Zulässigkeit der algebraischen 17er-Konstruktion | `root_exact2.py`, `certificates/exact_certificate.txt` | Erneute Prüfung erforderlich: der verwendete Vorzeichentest ist nachweislich unsound |
| Untere Schranke 73/16 = 4,5625 | `myverify.c`, `certificates/lower_bound_4.5625.txt` | Daten und endliche Vorbedingungen heute exakt geprüft; die kontinuierliche Überdeckung heute nicht erneut bestätigt |
| Positive Spannung auf 44 Bedingungen und globale Aussage über alle infinitesimalen Bewegungen | `root_stress_exact.py`, `root_stress_solve.py`, `SOLUTION.tex` | Nicht akzeptiert: falsche Auswahl potentieller Kontaktbedingungen und unsounder Vorzeichentest |
| Methodengrenze bei 4,64 | `SOLUTION.tex`, Proposition zur Fraktionspackung | Allgemeines Dualitätsargument brauchbar; der konkrete Zeuge mit 2096 Quadraten fehlt in den gefundenen Artefakten |
| Zehntausende Suchläufe und 86 verschiedene Minima | Erzählung in `SOLUTION.tex` | Keine zugehörigen Rohdaten oder Laufprotokolle in den übergebenen Dateien gefunden; nicht als reproduziertes Resultat akzeptiert |

Das ältere Lean-Ergebnis formalisiert nicht automatisch die neuen Aussagen
4,5625, die algebraische Endpunktkonstruktion oder deren Spannungsargument.

## 1. Reproduzierter Fehler: Vorzeichen aus Endpunktwerten

Betroffen sind:

* `root_exact2.py:101`, Funktion `sign_at_t0`;
* `root_exact3.py:68`, Funktion `sign_at`;
* `root_stress_exact.py:112`, Funktion `ksign`.

Alle drei geben ein positives Vorzeichen zurück, sobald das zu prüfende
Polynom an beiden Endpunkten des aktuellen Isolationsintervalls positiv ist.
Sie prüfen nicht, ob es dazwischen negativ wird.

Ein Gegenbeispiel verwendet genau die Zielwurzel des Manuskripts:

    N(t) = (t - 2/5)(t - 49/100).
    N(3/8) = 23/8000 > 0,       N(1/2) = 1/1000 > 0.

Eine unabhängige rationale Sturm-Rechnung bestätigt, dass P_t genau eine
Wurzel in [3/8,1/2] besitzt und diese in [23/50,12/25] liegt. Auf diesem
kleineren Intervall gilt N(t)<0. Die tatsächlich aus den drei Quelldateien
geladenen Funktionen liefern trotzdem +1 statt -1.

Reproduktion:

```sh
python3 packing17_proof_7pc6f5x7/reviews/master_20260920/audit_repro.py
```

Das Ergebnis steht in `evidence/audit_repro.json`. Die Originalprogramme
wurden nicht vollständig ausgeführt oder verändert; der Test lädt gezielt
ihre betreffenden Funktionsdefinitionen.

**Folgerung:** Die bisher erzeugten Vorzeichenlisten sind keine gültigen
Zertifikate. Das widerlegt die vorgeschlagene Packung nicht. Es verlangt eine
erneute Prüfung sämtlicher benutzter Vorzeichen mit einem korrekten Verfahren,
etwa rationaler Intervall-Horner-Auswertung oder Sturm-basiertem Vorzeichentest.
Die globale, während des Laufs veränderte Wurzelklammer macht zusätzlich
Reihenfolge-Tests erforderlich.

Ein Teil der Algebra lässt sich bereits unabhängig retten: Die rationale
Rechnung dieser Durchsicht bestätigt die eindeutige P_t-Wurzel, die Identität

    (1+2t-t²)^18 P_L((t²+6t+5)/(1+2t-t²)) = 0 modulo P_t,

die eindeutige P_L-Wurzel in [4,6755;4,6756] sowie eine rationale Klammer für
L(t_0) in diesem Intervall. Hierfür gilt

    L'(t) = 4(2t²+3t-1)/(1+2t-t²)² > 0 auf [3/8,1/2].

Irreduzibilität, Zulässigkeit aller 17 Quadrate und die Identifikation mit der
benannten Bidwell-Konstruktion folgen daraus noch nicht. Für einen exakten
Packungszeugen muss die Irreduzibilität nicht unbedingt bewiesen werden:
eindeutige Wurzelauswahl, geprüfte Nenner und korrekte Gleichheits- und
Vorzeichenzertifikate können genügen.

## 2. Struktureller Fehler im Spannungsargument

In `root_stress_exact.py` wird für alle gerichteten Quadratpaare, alle vier
Kantennormalen und alle vier Ecken die Gleichung

    n · (P - a_owner) - 1/2 = 0

gesucht. Jede solche Null wird anschließend als aktive Nebenbedingung
aufgenommen. Es wird nicht geprüft, ob diese Kantenlinie überhaupt das andere
Quadrat trennt. Die anderen drei Ecken können auf der falschen Seite liegen.

Konkretes Gegenbeispiel: Q_1=[1,2]×[1,2] und Q_2=[1,2]×[4,5] liegen in
[0,6]^2 und sind mit positivem Abstand getrennt. Für die rechte Kantenlinie
x=2 von Q_1 haben zwei Ecken von Q_2 die Marge null und zwei die Marge -1.
Eine kleine Linksverschiebung von Q_2 bleibt eine zulässige Packung, macht
aber die vorherigen Nullen negativ. Die daraus gewonnenen Gradienten sind
also keine notwendigen Ungleichungen für zulässige Bewegungen.

Solche Koinzidenzen existieren auch in der konkreten Tabelle: etwa zwischen
den weit getrennten achsenparallelen Quadraten 2 und 1. Eine Ecke auf der
Verlängerung einer Kante ist noch kein geometrischer Kontakt.

Auch nach dem Entfernen dieser Zeilen bleibt die Disjunktion wichtig:
Nichtüberlappung verlangt die Existenz einer trennenden Achse. Mehrere
zulässige Trennzweige dürfen sich unter einer Bewegung abwechseln. Ein
positives Spannungszertifikat für die Schnittmenge aller aktiven Formeln
beweist keine Aussage für die Vereinigung der zulässigen Zweige.

Zusätzlich zählt das Manuskript bei seinem behaupteten acht-dimensionalen
Kern 3+3+1+1+1=9 Freiheitsgrade auf. Die tatsächliche Kernbasis, die 44
Multiplikatoren und die zulässigen Zweige müssen vollständig exportiert
werden. Ein JSON mit Vorzeichen und Erfolgsbooleschen ist kein Ersatz für
diese Daten.

**Folgerung:** Die Aussagen über Erstordnungsstarre, zwölf unbewegliche
Quadrate und die Interpretation als KKT-Punkt des uneingeschränkten Problems
sind zurückzustellen. Selbst ein repariertes Erstordnungsargument beweist
noch keine lokale und erst recht keine globale Minimalität.

## 3. Punktzertifikat und behauptete Methodengrenze

Die vorhandene Datei für 4,5625 enthält tatsächlich 436 verschiedene Punkte,
positive ganzzahlige Gewichte und die behaupteten D4-Symmetrien. Exakt gilt

    Gesamtgewicht = 1 699 900 220 < 17 × 100 000 000.

Das Zählargument mit vorgeschalteter Vergrößerung des Behälters und
Verkleinerung der einzelnen Quadrate ist sinnvoll: Es behandelt den
Unterschied zwischen geschlossenen Treffern und disjunkten Inneren korrekt.
Es fehlen für eine heute bestätigte Aussage die erfolgreiche Wiederholung
der gesamten Überdeckungsrechnung und deren sauber archivierter Lauf.

Im C-Code steht zweimal `dn(Lval - rlo)` als oberes Intervallende. Bei einer
sicheren äußeren Eingrenzung ist grundsätzlich `up` erforderlich. Für diesen
konkreten Lauf ist die obere Eingrenzung voraussichtlich redundant, weil nur
Mittelpunkte bis L/2 untersucht werden und L deutlich größer als sqrt(2)
ist. Dieser Befund allein widerlegt deshalb das konkrete Zertifikat nicht.
Eine Audit-Kopie mit beiden Stellen auf `up` liegt unter `evidence/`.

Die allgemeine Aussage über die Grenze reiner Punktmaße ist richtig
begründbar, falls ein passender Fraktionszeuge vorliegt: Ein solches Zeugnis
liefert über schwache Dualität und die Vergrößerung eine obere Grenze für
diese Beweismethode. Die konkrete Familie aus 2096 Quadraten mit Gesamtmasse
85023858/4999999 wurde jedoch nicht gefunden. Die vorhandene Datei
`sources/.../n17_fractional_certificate/certificate.json` ist ein anderes
Objekt: ein behauptetes unteres Punktzertifikat bei 4,59 mit 1184 Atomen.
Sie belegt den 4,64-Deckel nicht.

Deshalb gilt derzeit: bedingtes Methodengrenzen-Lemma vorhanden, numerische
Instanz 4,64 im übergebenen Stand nicht nachgewiesen. Eine Nichtauffindbarkeit
ist kein Beweis, dass der Zeuge nie existierte; der Spawner muss ihn exportieren
oder den Anspruch aus der Liste akzeptierter Resultate entfernen.

## 4. Präzisierung der vorgeschlagenen Kapazitätsargumente

Die im Manuskript vorgeschlagene Bereichsfläche ist noch keine neue scharfe
Ungleichung. Bei einer Definition über `area(Q∩R)≥α>0` sind Punkte keine
Spezialfälle: Für R={p} ist die Fläche immer null. Ferner ist
`κ < floor(area(R)/α)` nicht die behauptete notwendige und hinreichende
Bedingung für eine echte Verstärkung. Schon der Vergleich mit der ungerundeten
Flächenschranke ist ein anderer; und eine neue Ungleichung muss tatsächlich
etwas ausschließen, das die gesamte bisherige Relaxation zulässt.

Ein konkreter Ersatz ist in `NEXT_MATHEMATICS.md` vollständig hergeleitet:
fünf rational platzierte Einheitsquadrate bilden einen robusten
Überlappungs-Fünferzyklus. Jede echte Auswahl hat höchstens zwei Elemente,
während Gewichte 1/2 auf allen fünf die punktweise Tiefenbeschränkung erfüllen
und Masse 5/2 erreichen. Das liefert eine echte, überprüfbare Ungleichung über
mehrere Platzierungen. Es ist ein Startmechanismus, kein Beweis für 17.

## 5. Die Arbeitsorganisation hat den mathematischen Stand nicht festgehalten

Es gibt zehn Jobdateien J0001 bis J0010, aber keine Dateien in `responses/`,
`audits/` oder `final/`. `state.json` steht weiter auf `prepared_for_spawner`,
`next_job_number` auf 1, und sämtliche Familien stehen unverändert auf `ready`.
Aus den Jobdateien allein folgt weder eine erfolgreiche Ausführung noch ein
bewiesenes Ergebnis.

Der Spawner muss vor neuen Zuweisungen die tatsächlich vorhandenen Ergebnisse
eintragen, neue IDs ab mindestens J0011 verwenden und pro Behauptung den
Beweis, Prüfer, Abhängigkeiten und Geltungsbereich benennen. Kein neuer
Statusbericht darf konkrete fehlende mathematische Arbeit ersetzen.

## 6. Empfohlene Lenkung

1. **Zertifikatsvertrauen wiederherstellen:** korrekte Vorzeichen, kompletter
   Replay der Endpunktkonstruktion und bereinigte Kontaktzweige. Die bisherige
   Konstruktion bleibt ein wertvoller Kandidat.
2. **Mehrquadrat-Ausschlüsse entwickeln:** robuste Überlappungszellen,
   ungerade Zyklen und nachgewiesene Kapazitäten. Eine neue Ungleichung soll an
   einem expliziten fraktionalen Gegenmodell zeigen, welche Information sie
   zusätzlich nutzt.
3. **Lokale und globale Aussagen getrennt schließen:** ein gültiger Beweis
   in einer Kandidatenumgebung und ein unabhängiges, vollständiges
   Ausschlussargument außerhalb. Keine empirische Liste von Minima darf als
   vollständige Liste ausgegeben werden.
4. **Analytische Alternativen unabhängig halten:** Schnitte, Randverlust,
   Struktur-/Stabilitätsdichotomien bleiben eigene Familien. Sie werden nicht
   auf die vermutete Bidwell-Struktur eingeschränkt.
5. **Lean gezielt einsetzen:** geprüfte neue Inferenzregeln und den wirklichen
   Endbeweis formalisieren. Das Nachbauen weiterer schwächerer Schranken ist
   kein automatischer Weg zum exakten Optimum.

Der operative Folgeprompt steht zwei Verzeichnisse höher in
`SPAWNER_PROMPT_NEXT.md`. Er enthält konkrete Aufgaben, Wiederaufnahmebedingungen
für blockierte Ansätze und die notwendigen Abschlusskriterien.

## 7. Tatsächliche Prüfungen und Umgebungszwischenfall

`audit_repro.py` lief erfolgreich und erzeugte das beigefügte JSON mit
exakten Zahlen und SHA-256 der wesentlichen gelesenen Originaldateien.
Die Original-Manuskript-, Python-, C- und Lean-Quelldateien wurden nicht editiert.

Der zusätzlich gestartete Kontroll-Build war **nicht erfolgreich**. Lake
meldete eine geänderte mathlib-URL, entfernte
`/Users/lucas/Documents/ChatGPT/maths/.lake/packages/mathlib` und scheiterte
beim vorgesehenen Neuabruf an der lokalen Xcode-Lizenzkonfiguration. Der
Paketordner fehlt jetzt. Dieser unbeabsichtigte Effekt des Kontroll-Builds
wird ausdrücklich festgehalten. Es wurden keine neuen mathematischen Quellen
bezogen. Ein weiterer automatischer Paketabruf wurde nicht gestartet.

Eine lokale Sammlung kompilierter mathlib-Cachearchive liegt unter
`/Users/lucas/.cache/mathlib`; sie ist nicht mit einer wiederhergestellten
Quellinstallation gleichzusetzen. Vor weiteren Lean-Builds ist die
Abhängigkeit aus einem passenden lokalen Bestand wiederherzustellen oder die
Umgebungsfrage separat zu klären. Die bestehenden erfolgreichen historischen
Logs werden nicht als heute erneut bestandener Build ausgegeben.

Auch die Audit-Kopie des C-Verifiers konnte nicht kompiliert werden:
`stdio.h` wurde nicht gefunden. Das ist ein Umgebungsfehler und keine
Widerlegung des Punktzertifikats. Befehle, Exitcodes und Fehlermeldungen stehen
in `evidence/lean_recheck.json`, `evidence/lean_build.log`,
`evidence/c_recheck.json` und `evidence/c_build.log`.
