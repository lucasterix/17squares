# Kostenaudit vor Auswertung festgelegt

Eingabe: sämtliche verfügbaren gepaarten le6-Replays aus phase3-global/intake/E/le6-cluster-cuts/out, Quellen frozen im Intake. Statische Neuauswertung, keine erneute Oracle-Rechnung.

1. Jeder bearbeitete Pfad bleibt im Nenner. Bei neuem nicht-INF-Blatt bleibt die historische Baseline-Tiefe bestehen (konzeptioneller Baseline-Fallback; dessen neue Laufzeit ist nicht gemessen).
2. Exakte Ganzzahlsummen der alten Tiefengewichte 2^(d+1)−1, keine gerundeten Fließkomma-Mittelwerte als Beweis.
3. Gegenüberstellen: publizierter Erfolgsdurchschnitt, korrigierter Durchschnitt auf gleicher bearbeiteter Familie, Anzahl ausgelassener Quellpfade und UNKNOWNs, gemessene Replay-CPU.
4. Keine globale Baum-/CPU-Prognose aus diesen selektierten Rückwärtspfaden. Selbst die korrigierten Tiefengewichte sind nur retrospektive Diagnostik.
5. Ergebnis dient der Auswahl weiterer Verfahren; keine neue s₁₇-Schranke oder Abdeckung wird daraus abgeleitet.
