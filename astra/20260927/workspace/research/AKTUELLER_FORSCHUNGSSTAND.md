# Aktueller Forschungsstand: 17 frei drehbare Einheitsquadrate

Stand und Abrufdatum: **27. September 2026**, Recherche bis ca. **15:56 UTC / 17:56 MESZ**. Gegenstand ist die minimale Seitenlänge `s(17)` eines quadratischen Behälters für 17 kongruente Einheitsquadrate mit paarweise disjunktem Inneren, unabhängig voneinander frei drehbar; Randkontakte sind erlaubt. Diese Recherche prüft öffentliche Quellen, führt aber keinen vollständigen neuen mathematischen oder maschinellen Audit der fremden Zertifikate durch.

## Ergebnis mit Evidenzgrenzen

**Bidwells Packung bleibt in den tatsächlich abgerufenen Quellen die beste bekannte Konstruktion; ihre Optimalität ist offen. Die stärkste aufgefundene öffentliche untere Schranke lautet inzwischen `s(17) > 4.66001`, veröffentlicht heute in Kleddamags GitHub-Repository.** Das ist ein bereitgestellter exakter computerunterstützter Beweis mit Zertifikat und zwei Rechenimplementierungen, keine hier unabhängig nachgerechnete oder menschlich begutachtete Tatsache. Das Projekt selbst beansprucht weder Peer Review noch vollständige Beweisassistentenformalisierung oder uneingeschränkte Weltrekordpriorität. [Kleddamag, aktuelles README](https://github.com/Kleddamag/17-squares-certified-bound/blob/57519bb74085157cb7047ae94c599bce4a006430/README.md)

Die derzeit sachgerechte Kurzform ist: **Öffentliches aktuelles Beweispaket beansprucht `4.66001 < s(17)`, während die beste bekannte Packung etwa `4.67553009360455` benötigt; die Lücke bleibt offen.** Wer eine selbst auditierte Aussage braucht, muss die genaue Beweiskette und vollständigen Prüfläufe übernehmen, nicht lediglich das README oder eine Suchmaschinenzusammenfassung.

## Obere Schranke und historischer Referenzstand

David Ellsworths aktuelle Primärsammlung *Squares in Squares* führt für `n=17` nach wie vor John Bidwell (1998), aufbauend auf Pertti Hämäläinen (1980), mit Seitenlänge `4.67553009360455` und einem Polynom vom Grad 18. Die Dezimalzahl ist eine Approximation an die algebraische Konstruktionsgröße, keine exakte rationale Gleichheit und keine Bestimmung des Optimums. Eine kleinere öffentlich belegte Packung wurde in dieser Recherche nicht gefunden. [Ellsworth, Tabelle n=17](https://kingbird.myphotos.cc/packing/squares_in_squares.html)

Friedmans klassische Übersicht dokumentiert Green als Urheber der unteren Schranke `(40√2+19)/17 ≈ 4.445208382054341` für `n=17,18`; sie dokumentiert Bidwell als private Mitteilung 1998. Das ist der historische publizierte Tabellenstand, **nicht mehr der vollständige öffentliche Forschungsstand September 2026**. Zitierangabe: Erich Friedman, *Packing Unit Squares in Squares: A Survey and New Results*, Electronic Journal of Combinatorics, Dynamic Survey DS7, Fassung 2009, DOI `10.37236/28`, Tabelle 2 und Literatur. [Autoren-PDF](https://erich-friedman.github.io/papers/squares.pdf)

Kleddamags aktueller Metadatensatz nennt separat die rationale obere Schranke `4675530093604551/10^15 = 4.675530093604551` und verweist auf eine exakte Rekonstruktion der bekannten Packung. Die obere Schranke ist minimal größer als die abgeschriebene Katalogdezimalzahl. Auch dieser eigene Checker wurde durch den Rechercheagenten nicht ausgeführt. [CURRENT_BOUND.json](https://github.com/Kleddamag/17-squares-certified-bound/blob/57519bb74085157cb7047ae94c599bce4a006430/CURRENT_BOUND.json), [verify_upper.py](https://github.com/Kleddamag/17-squares-certified-bound/blob/57519bb74085157cb7047ae94c599bce4a006430/verify_upper.py)

## Entscheidende Aktualisierung am 27. September

Die GitHub-API lieferte für Kleddamag `57519bb74085157cb7047ae94c599bce4a006430`, Commit-Zeit **2026-09-27T14:26:09Z**, Nachricht *Publish verified bound s(17) > 4.66001*. Der Stand ist öffentlich, aber das CHANGELOG bezeichnet ihn als **Unreleased**; deshalb keinen erfundenen Versions-Tag dafür zitieren. `v1.1.0` bezeichnet den vorherigen Stand `4.640020`, `v1.0.0` den Stand `461300/99853`. [Commit](https://github.com/Kleddamag/17-squares-certified-bound/commit/57519bb74085157cb7047ae94c599bce4a006430), [CHANGELOG](https://github.com/Kleddamag/17-squares-certified-bound/blob/57519bb74085157cb7047ae94c599bce4a006430/CHANGELOG.md)

Das aktuelle Paket liegt unter `bounds/4.66001/`. `certificate.json` ist **697.383 Bytes** groß, SHA-256 `280af3d46150ca990917d714d83ee73baf4e6c45a0563090bf35588fb22de6e5`. Es enthält **2.168** zusammenhängende Winkelintervalle. Der publizierte vollständige Prüflauf meldet Budget `M=17000402008`, Mindestladung `Γ=1000026844`, somit `17Γ−M=54340>0`. Der aufgeführte Publikationslauf endete am 27.09. um 14:24:55 UTC. [Zertifikat](https://github.com/Kleddamag/17-squares-certified-bound/blob/57519bb74085157cb7047ae94c599bce4a006430/bounds/4.66001/certificate.json), [Publikationsresultat](https://github.com/Kleddamag/17-squares-certified-bound/blob/57519bb74085157cb7047ae94c599bce4a006430/bounds/4.66001/evidence/publication/theorem.json)

Die Beweisnotiz skaliert ein hypothetisches Packing bei `S=466001/100000` auf Elternquadrate der Seite `A=461300/466001` im Behälter `L=4613/1000`. Für jedes zulässige Elternquadrat liegt ein geprüftes Kernquadrat strikt in seinem Inneren. Dadurch bleiben die Kerne disjunkt, auch bei Randkontakt der Eltern. Vollständige Orientierungs- und Zentrumsabdeckung erzwingt mindestens `Γ` Ladung pro Kern; globale Ressourcenbudgets erlauben höchstens `M`. Der Widerspruch schließt Packungen bei exakt `S` aus. Kompaktheit und Abgeschlossenheit liefern dann die **strikte** Schranke für das erreichte Minimum. [PROOF.md](https://github.com/Kleddamag/17-squares-certified-bound/blob/57519bb74085157cb7047ae94c599bce4a006430/bounds/4.66001/PROOF.md)

Die Methode kombiniert Punktladungen, gewichtete Schwellenregeln und sich paarweise schneidende Gewinnerteilmengen. Rationale Halbwinkelintervalle und D4-Symmetrie decken alle Orientierungen ab. Die Mittelpunktbereiche werden konservativ überdeckt. Möbius-Inversion übersetzt monotone Einfangregeln in vorzeichenbehaftete Rechteckereignisse, deren Anordnung exakt durchlaufen wird. Python verwendet rationale Geometrie, JavaScript BigInt-Geometrie; begrenzte Summen werden separat auf sichere Ganzzahlgrenzen geprüft. **Zwei Sprachen sind zusätzliche Implementationskontrolle, aber keine zwei unabhängigen mathematischen Methoden.** [METHOD.md](https://github.com/Kleddamag/17-squares-certified-bound/blob/57519bb74085157cb7047ae94c599bce4a006430/bounds/4.66001/METHOD.md)

Reproduktion aus dem gepinnten Repository mit Python 3.12, Node.js und den gepinnten Abhängigkeiten `numpy==2.3.5`, `numba==0.67.0`, `llvmlite==0.49.0`:

```sh
python bounds/4.66001/verify.py --output-directory .replay-runs/proof-466001 --workers 1
python bounds/4.66001/controls.py --output-directory .replay-runs/controls-466001
```

Jeder Ausgabeordner muss neu sein; Python darf nicht mit `-O`/`-OO` laufen. Der Launcher startet Python und Node parallel. Erfolg erfordert sämtliche Intervalle, passende Zertifikathashes und Übereinstimmung aller Minima und Zellzahlen, nicht nur Rückgabecode null oder Stichproben. Die Laufzeit wurde hier nicht gemessen. Publizierte Abschlusszeiten sind keine belastbaren Benchmarks. [Paket-README](https://github.com/Kleddamag/17-squares-certified-bound/blob/57519bb74085157cb7047ae94c599bce4a006430/bounds/4.66001/README.md)

## Andere öffentliche Forschungsstränge

| Quelle | Öffentlicher Stand | Einordnung |
|---|---|---|
| [Sam Burns, 06.08.2026](https://sam-burns.com/posts/proposing-better-lower-bound-for-n17-square-packing/) | `≥4.4811` | Vorgeschlagener exakter Computerbeweis; rationale gewichtete Punkte, Quellchecker; Autor erklärt fehlende unabhängige Prüfung. |
| [Gustavo Massaccesi, August 2026](https://gus-massa.blogspot.com/2026/08/another-better-lower-bound-for-n17.html) | `≥4.5058` | Weiterentwicklung von Burns; 168 Punkte; Autor kennzeichnet Zahl ausdrücklich mit Fragezeichen. |
| [anabologyco-maker](https://github.com/anabologyco-maker/square17-lower-bound) | `≥4.5705=9141/2000` | Exakter Beweiskandidat mit 560 Atomen, Sturm-/Bernstein-Winkelzerlegung und Lean-Schicht; ausdrücklich kein striktes `>` und keine Optimalität. |
| [Guzhou0806, aktuelles README](https://github.com/Guzhou0806/n17-square-packing/blob/6f64e4b206374bd609a0c1a517d5d51d9397dc9c/README.md) | `>4.62003=462003/100000` | R052-Fortsetzung, Commit vom 25.09.2026; 15.727 Intervalle, exakter Überschuss von zwei Ladungseinheiten; Python/Node und C++-Replaypfade. Bezieht Kleddamags Architektur ein; keine Peer-Review-/Prioritätsbehauptung. |
| [David R. MacIver, Repository](https://github.com/DRMacIver/square-packing-research) | Manuskript beansprucht `>(40√2+19)/17+1/200≈4.45020838` | Die Eigenbeschreibung nennt noch Replay/Publikation/Exposition als erforderlich; unterstützende Lean-Algebra ist kein automatischer Gesamtbeweis. |

jlevy/squares dokumentiert eigene Ergebnisse und Nachprüfungen externer Zertifikate. Sein am 25.09. gepinnter Fallbericht führt noch Kleddamags `>461300/99853≈4.6197910929` als vollständig nachgespielt und mathematisch geprüft, mit hausinterner Stufe V4/C3; Guzhous älteres R012 `461300/99999≈4.61304613` wird zusätzlich durch eine andere Methode bestätigt. **Diese Einstufungen sind Projektaussagen, keine Zeitschriftenbegutachtung.** Der Fallbericht ist bereits hinter den direkt abgerufenen Originalrepos zurück. Er meldet außerdem fehlende vollständige Artefakte für MacIvers historischen Claim. [jlevy, gepinnter n17-Fallbericht](https://github.com/jlevy/squares/blob/db3f5f31caf6400fa0a4f31c40dd7413578e268d/packing/frontier/n-017.md)

Öffentlich belegt sind also mehrere Personen-/Account- und Repositorylinien. Daraus folgt **nicht**, dass diese organisatorisch unabhängige konkurrierende Forschungsteams sind. Besonders Kleddamags Autorenbeschreibung erklärt, dass unabhängige Audits dort getrennte Implementierungen bzw. AI-Arbeit innerhalb desselben Projekts bedeuten; sie beansprucht ausdrücklich keine externe menschliche Replikation. Eine Verbindung zwischen öffentlichen Accounts und dem Nutzer bzw. lokalen Ordnern wurde hier nicht ermittelt. [AUTHORS.md](https://github.com/Kleddamag/17-squares-certified-bound/blob/57519bb74085157cb7047ae94c599bce4a006430/AUTHORS.md)

## Weitere Methoden und Recherchegrenzen

Bašić und Slivková entwickeln eine theoretische Grundlage über Stechzahlen: geeignete Punktmengen müssen jedes mögliche Quadrat im Inneren treffen, woraus Packungsausschlüsse folgen. Ihre Anwendung auf 61 Quadrate ist kein Beweis der n=17-Optimalität. Zitierangabe: *On optimal piercing of a square*, Discrete Applied Mathematics 247 (2018), 242–251, DOI `10.1016/j.dam.2018.03.048`. [Autoren-PDF](https://people.dmi.uns.ac.rs/~bojan.basic/papers/square_pak%20new.pdf)

W. Bentz, *Optimal Packings of 22 and 33 Unit Squares in a Square*, arXiv:1606.03746, ist ein Beispiel erfolgreicher geometrischer Optimalitätsbeweise bei anderen n. Hiroshi Nagamochi, *Packing Unit Squares in a Rectangle*, Electronic Journal of Combinatorics 12 (2005), R37, behandelt allgemeine Ausschlussresultate. Keines dieser Titelresultate darf als Lösung für 17 zitiert werden. [Bentz](https://arxiv.org/abs/1606.03746), [Nagamochi](https://www.combinatorics.org/ojs/index.php/eljc/article/view/v12i1r37)

Gezielt gesucht wurde nach 17 unit squares, Bidwell, lower bounds, jüngeren September-2026-Ergebnissen, 4.64/4.67 und arXiv-Treffern. Die aktuell stärksten Treffer mussten direkt aus den Primärrepos gelesen werden: Suchindex und GitHub-About-Text waren veraltet. Kein höherer öffentlich belegter Vollbeweis als 4.66001, keine kleinere belegte Packung und kein vollständiger Optimalitätsbeweis wurden gefunden. Das ist eine **Such-Nichtfund-Aussage**, keine Garantie der Nichtexistenz. Das aktuelle Kleddamag-CHANGELOG nimmt 4.67 ausdrücklich nicht in den Beweisstand auf.

Packomania wurde geprüft; seine einschlägigen Suchtreffer betreffen **Kreise** im Quadrat, nicht diese Quadratpackung. Die abgerufene MinMax-Arena-Neuigkeitenseite lieferte keinen spezifischen Beleg für ein gelöstes n=17-Problem. Deshalb werden beide nicht als Nachweis einer Schranke verwendet. [Packomania](https://www.packomania.com/), [MinMax Arena](https://minmaxarena.com/en/news)

## Lokale Rechercheartefakte

Die API-Antworten mit exakten Commit-IDs und Abrufzeit liegen hier als `Kleddamag-head-metadata.json`, `Guzhou0806-head-metadata.json` und `jlevy-head-metadata.json`. Unter `public-kleddamag/` liegen heruntergeladene öffentliche Metadaten, Quellverweise, Beweisnotizen sowie das vollständige benötigte 4.66001-Replaypaket des gepinnten Stands (Zertifikat und elf Paketdateien, ohne umfangreiche fremde Replaybelege). Der Zertifikathash wurde nach dem Download geprüft und stimmt. Der Root-Agent übernimmt einen separaten neuen Prüflauf; dessen Resultat ist nicht Gegenstand dieses Rechercheberichts. Private Projektdaten wurden weder hochgeladen noch als Suchformeln verwendet. Originalprojektdateien wurden nicht verändert. Ein vollständiger Zertifikatreplay war nicht Teil dieses Recherchelaufs.


## Abschlussnachtrag des Hauptauditors – 27.09.2026, 18:19 Berlin

Die separat laufende neue 4,66001-Prüfung ist jetzt vollständig abgeschlossen: beide Implementierungen decken alle 2168 Intervalle ab und stimmen bei jedem Minimum und jeder Zellzahl überein. Budget 17000402008, Mindestladung 1000026844, Überschuss 54340. Acht Negativkontrollen und das zusätzliche Analytikaudit sind ebenfalls bestanden. Maßgeblich ist `experiments/kleddamag-466001-full/theorem.json` im Astra-Arbeitsordner. Die frühere Pending-Formulierung dieses datierten Teilberichts ist damit für den integrierten Gesamtstand überholt. Urheberschaft Kleddamag; keine neue Lean-Formalisierung oder menschliche Peer Review.
