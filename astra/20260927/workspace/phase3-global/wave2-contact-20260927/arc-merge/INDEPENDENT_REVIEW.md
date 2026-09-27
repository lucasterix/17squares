# Unabhängiger Review: Vereinigung überlappender Normalenwinkel

27.09.2026. PASS. Der unabhängige Fraction-Prüfkern bestätigt auf den unveränderten 33 vorregistrierten Domänen sämtliche 66 Ergebnisdatensätze und alle 26 ausgegebenen Leerebeweise beider Arme. Merged schließt 22 der 32 primären Boxen, Baseline vier; 18 neue Abschlüsse, kein verlorener Abschluss. Die vollständige grobe 17er-Klasse bei L = 187/40 bleibt OPEN. Das ist ein messbarer lokaler Pilotgewinn, keine vollständige globale Deckung und keine neue s17-Schranke.

independent_check.py importiert weder Produzent noch dessen Checker/Oracle. Es rekonstruiert rationale Stützschranken, Normalenbogenüberdeckungen, gemeinsame räumliche Variablen, den vollständigen Disjunktionsbaum und strikte Farkasblätter. Es prüft alle Quellenhashes des Freeze sowie die unveränderte Domänenliste gegen den separat unabhängig geprüften joint-geometry-Receipt. Eigenständiger Replay: 2,299565 CPU-Sekunden. Die 11 Kontrollen bestehen. Quellenhashes, Fallliste, exakte minimale Margen und Details: INDEPENDENT_CHECK.json.

| Gepaarter Lauf, je 512 innere Nodes | Baseline | Merged |
|---|---:|---:|
| Geschlossene primäre Boxen | 4 | 22 |
| Offene primäre Boxen | 28 | 10 |
| Zusätzlich offene grobe 17er-Klasse | 1 | 1 |
| Innere Nodes, alle 33 Fälle | 12.748 | 4.163 |
| Numerischer Solver, CPU-s | 2,301473 | 0,926520 |
| Produzenten-Fractionprüfung, CPU-s | 0,789562 | 1,191118 |
| Solver + Produzentenprüfung, CPU-s | 3,091035 | 2,117638 |
| Beweisbytes, nur Proof-Payloads | 183.658 | 245.577 |

Die gepaarte Produktion wechselt die Reihenfolge der beiden Arme pro Fall. Die ausgewiesene Summe aus Solver und Produzentenprüfung sinkt um etwa 31,49 %, die Nodezahl um etwa 67,34 %. Die streng geprüfte Proof-Payload wächst um etwa 33,71 %, weil mehr Fälle geschlossen werden. Diese Zahlen beschreiben einen kleinen eingefrorenen Lauf bei gleicher Nodegrenze, keine allgemeine Laufzeitgarantie. Die zusätzliche unabhängige Replayzeit ist nicht in den beiden Produzentenarmzeiten enthalten. Keine LP-Neuproduktion wurde im Review ausgeführt.

Der mathematische Eingriff ist korrekt: Für ein Paar sind alle zulässigen Separationsnormalen aus I_i oder I_j zu berücksichtigen, jeweils mit vier Vierteldrehungen. Für überlappende oder an einem geschlossenen Rand aneinanderstoßende Intervalle gilt exakt

I_i ∪ I_j = [min(a_i,a_j), max(b_i,b_j)].

Bei getrennten Intervallen bleiben beide erhalten. Die rationale Halbwinkeldarstellung t ↦ θ = 2 arctan(t) ist streng monoton; daher bleibt auch der kontinuierliche Normalenbogen vollständig. Die gemeinsame untere Stützschranke H wird weiterhin aus den ursprünglichen beiden Körperwinkelintervallen berechnet. Sie wird nicht durch eine fiktive neue Körperwinkelzuweisung ersetzt. Für jede dieser Normalenmöglichkeiten gilt weiterhin dieselbe notwendige Paarbedingung. Point-, geschlossene Rand- und vollständig ineinander liegende Intervalle werden korrekt behandelt.

Der Diff von merged_check.py zur Baseline beschränkt sich auf diese exakte Intervallvereinigung und die entsprechende Zahl/Reihenfolge der Familiencodes. Im Oracle wird dieselbe bereits vorhandene merged_arcs-Routine verwendet. Jede Familie wird danach weiterhin durch die überprüften P/C/T-Regeln sicher überdeckt. Der eigene Prüfer verwendet eine unabhängig formulierte sortierte Intervallvereinigung und regeneriert alle Familiencodes. 1.214 Verzweigungsknoten, 745 Farkasblätter und 6.637 lokal unmögliche ausgelassene Disjunkte des Merged-Arms wurden vollständig bestätigt. Alle Farkaswidersprüche sind strikt; Gleichheitskontakte bleiben in der Ausgangsmenge.

Wichtige Präzision: Die Vereinigung der **kontinuierlichen Normalenmöglichkeiten** ist exakt. Die anschließend erzeugten C/T-Halbraumüberdeckungen müssen jedoch nicht dieselbe lineare Relaxation wie die getrennte Behandlung ergeben, weil Bogenmittelpunkte und Unterteilung geändert werden. Eine allgemeine mathematische Dominanz des Merged-LP gegenüber dem Baseline-LP ist hier nicht bewiesen und nicht erforderlich. Beide überdecken die identische echte geometrische Domäne. Die gemessenen zusätzlichen Leerebeweise sind deshalb gültig, auch wenn der Gewinn nicht ausschließlich einer wortwörtlichen Duplikatlöschung im bereits aufgebauten LP zugeschrieben werden sollte.

Die Randkontrollen decken identische, berührende, ineinander liegende und getrennte Intervalle sowie zwei Punktintervalle ab, jeweils auch mit vertauschten Rollen. Manipulierte Zertifikate mit fehlenden oder doppelten Kindern, fehlendem Familiencode, ungültigem Code oder zu null gesetzten Farkasmultiplikatoren werden verworfen. Ein Widerspruch mit Marge exakt null wird ebenfalls verworfen. Der Prüfer nutzt explizite Exceptions, keine abschaltbaren asserts.

Die 22 Leerebeweise gelten für dieselben vollständigen räumlichen und Winkelboxen bei L = 467553/100000. Sie schließen durch monotone Behälterverkleinerung auch die jeweiligen kleineren L der ursprünglichen Box aus. Offene Fälle belegen weder Packbarkeit noch die Unmöglichkeit eines längeren oder anderen Suchlaufs. Die Quellfamilie umfasst weiterhin nur die ausgewählten Testboxen; eine globale Masterdeckung oder Abdeckung aller Minimierer wurde hier nicht hergestellt.

Reproduktion: `python3 independent_check.py` aus diesem Ordner.

## Nachtrag: getrennte Kosten der zweiten unabhängigen Prüfung

Ein frischer kurzer Replay (REPLAY_TIMING.py/.json) bestätigt erneut beide vollständigen Arme: Baseline 0,935216 CPU-s, Merged 1,293813 CPU-s, gemeinsam inklusive Einlesen 2,238069 CPU-s. Addiert zum jeweiligen Solver plus Produzentenchecker sind es 4,026251 gegenüber 3,411451 CPU-s, also 15,27 % weniger bei 4 gegenüber 22 Abschlüssen. Die oben angegebenen 31,49 % gelten nur für Solver plus Produzentenchecker, ohne diesen zweiten Replay. Gemeinsame Imports und Dateiverarbeitung sind nicht auf die Arme verteilt. Der adaptive Folgelauf schließt weitere sieben Originalboxen, trägt jedoch eigene höhere Budgets und vollständige neue Replaykosten; siehe ../refinement/INDEPENDENT_REVIEW.md.
