# Superhart: Endbilanz

Stand: 2026-10-03 03:46:21 CEST, nach `date`.

**G1 verfehlt: 0/5 Testknoten vollständig geschlossen. Die 14 Wurzeln bleiben offen.**

| Test | numerische Überdeckung | ungedeckte Profile | vollständiger Abschluss |
|---|---:|---:|---|
| f10_c3 r.2.4.3 | 3.71030 % | 18,833,526 | nein |
| f10_c3 r.1.5 | 0.12857 % | 14,650,564 | nein |
| f9_c4 r.0.5.3.1 | 0.62074 % | 10,602,447 | nein |
| f10_c3 r.0.5 | 2.41858 % | 4,089,895 | nein |
| f10_c2 r.4.4.3 | 8.41069 % | 107,484,997 | nein |

16 Profilgewichte sind mit Python und JS exakt geprüft und durch gewöhnliche t-Teilpfade gebunden; 11 partielle Mehrprofillisten zusätzlich durch BigInt-Enumeration. Sie erfüllen G2 für ganze Testknoten nicht. Beobachtete Prozess-CPU: 21.379 CPU-h; Abtastlücken und separat gemessene frühe Piloten sind in RESULT.md ausgewiesen.

Die getesteten Pool- und Winkelkapazitätsvarianten rechtfertigen keine Skalierung und keine G3-Hochrechnung. C wurde diagnostiziert, aber kein neuer lokaler Einschlusssatz bewiesen; Level 2 bleibt ungetestet. Nächster erforderlicher Schritt ist ein vollständiger geometrischer Lokalisierungs-/Konsistenzpilot am Burns-Schatten.

Prüfpfade und SHA-256: `HANDOVER.json` und `SHA256SUMS.txt`. Ausführliche Tabellen, Gültigkeitsbeweise, Quellen und Grenzen: `RESULT.md`.
