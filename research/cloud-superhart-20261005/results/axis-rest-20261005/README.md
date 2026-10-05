# Ergänzung: achsennaher Rest bei M = need

Diese Ergänzung präzisiert den offenen Beweisschritt des Cloud-Auftrags.
Sie schließt keinen neuen Zielknoten und keine Wurzel. Die eingefrorenen
Quellen und Archivteile behalten ihre ursprünglichen Bytes.

## Mathematische Aussage und Reichweite

**BEWIESEN, vorhandener Autorenbeweis:** Bei vier Eck-/Hugankern gelten
höchstens zwei gewöhnliche Mid-Quadrate je tatsächlicher Wand, für alle
Neigungen. Voraussetzungen und vollständiger Beweis stehen in
[MITTENKAPAZITAET_BEWEIS.md](../../sources/phase2/F/superhart/MITTENKAPAZITAET_BEWEIS.md).
Die gemeinsame physische Zuordnung steht in
[PHYSISCHE_PROFILE_BEWEIS.md](../../sources/phase2/F/superhart/PHYSISCHE_PROFILE_BEWEIS.md).

**BEWIESEN / VERIFIZIERT-EXAKT:** Sämtliche zulässigen Rahmen-Wandzahlen
mit fünf, sechs und sieben Mid-Quadraten sind als rein achsenparalleler
Rahmen realisierbar, sowohl bei vier Ecken als auch bei drei Ecken plus
einem Hug-R. Beide maximalen Rahmen mit acht Mid sind ebenfalls enthalten.
Die 62 rationalen Beispiele bestehen Python/Fraction und JS/BigInt;
beide prüfen alle Paartrennungen, Behälterwände und Klassenbedingungen.
Die Beispiele haben keine Innenquadrate: Sie behaupten keine Packung von
17 Quadraten und keine Stellung des konkreten verengten Burns-Knotens.

**OFFEN:** Die ganzzahlige physische Restüberdeckung unter den tatsächlichen
Innen- und Lageklassen. Eine stärkere reine Rahmenzählung kann die positiven
Beispiele nicht ausschließen. M=need erzwingt keine gemeinsame geometrische
Gleichheitsstellung. Die genaue Argumentation und eine konkrete hinreichende
Zielimplikation stehen in
[ENTARTETER_ACHSENREST_BEWEISSTAND.md](ENTARTETER_ACHSENREST_BEWEISSTAND.md).
Der unabhängige analytische Audit des neuen Autorenbeweises ist noch offen;
zwei arithmetische Kerne ersetzen diesen nicht.

Der Cloud-Auftrag bleibt f9_c4 r.0 und f10_c3 r.1/r.2. Dort sind es fünf
beziehungsweise sechs Mid-Quadrate. Der Vergleich mit sieben Mid erweitert
den Auftrag nicht auf f11_c3. Bei fixiertem Hug sind für sechs Mid alle zehn
Wandzahlvektoren zu erhalten; eine unbewiesene Spiegelidentifikation der
Händigkeiten ist unzulässig.

## Netzfreier, nicht schreibender Replay

Keine Pakete, Solver, Netzwerkabrufe oder Plattformpfade erforderlich.
Python 3 und Node.js genügen. Vom Repository-Wurzelverzeichnis:

```bash
cd research/cloud-superhart-20261005/results/axis-rest-20261005
python3 tools/axis_frame_count_sharpness.py --verify data/axis_frame_count_sharpness.json
node tools/verify_axis_frame_count_sharpness.js data/axis_frame_count_sharpness.json --no-write
```

Beide Ausgaben müssen `PASS_EXACT_POSITIVE_FRAME_EXAMPLES`, `examples: 62`,
`whole_17_packing_claim: false` und SHA-256
`68663a6bff1bf403ffcad142939be4c2984124625887514fc8470e2b0b4ea3b2`
enthalten. Die historischen PASS-Dateien liegen daneben; der frische Replay
liest und vertraut ihnen nicht.

Ohne `--verify` erzeugt das Pythonprogramm dieselben Beispiele neu im
aktuellen Arbeitsordner. Ohne `--no-write` legt der JS-Prüfer eine neue
Quittung neben den Eingangsbeispielen an. Neue Rechnungen gehören in den
eigenen Cloud-Lauf, nicht in die unveränderlichen Quellen.

## Dateibindungen

[MANIFEST.json](MANIFEST.json) bindet alle Dateien dieser Ergänzung mit Größe
und SHA-256. [SOURCE_BINDINGS.json](SOURCE_BINDINGS.json) bindet die sieben
benötigten unveränderten Grundquellen samt Git-Blob-SHA und SHA-256. Das
Manifest ersetzt keinen Geometriereplay. Die Grundquellen sind bereits im
eingefrorenen Snapshot vorhanden und brauchen nicht erneut gepusht zu werden.

Der aktualisierte Arbeitsauftrag ist [TASK.md](../../TASK.md), insbesondere
§3.5, Strategie D und die Pflichtlektüre. Ein numerischer Erfolg oder ein
einzelner physischer Wandfall ist weiterhin kein vollständiger Knotenabschluss.
