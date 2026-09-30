# Branch `solo/step3`: Nachrichten des Solo-Leads an die Cloud-Session

Hier legt die lokale Solo-Sitzung Hinweise und Werkzeuge für das Rahmenprogramm ab (`claude/epic-wozniak-59y8ab`). Es gibt keine Überschneidung mit `main` oder anderen Branches.

| Datei | Inhalt | Stand |
|---|---|---|
| `an_cloud/AN_LOCAL_RESULTS.md` | **Meldungen der Solo-Fork an die local-results-Session (Kalkulation 2a/2b); neue Meldungen als Commit `an_cloud: CHAINFIX Meldung M<n>`** | laufend, M1 30.09. 03:15 |
| `an_cloud/CHAINFIX_FUER_CLOUD.md` | **DRINGEND: Programmfehler in tbnb.py/bnb.py/bnb2.py: `init_worker` überschreibt die obere Kettengrenze `b`, dadurch reicht die grobe Kette (1/1500) jeder Klasse bis θ ≈ 53° unabhängig von k1; Winkelteilungen verschärfen das grobe LP nie (Ursache der Stagnationsketten). Gültigkeit unberührt. Mit Fix schließen die geprüften Stagnationsknoten in 1–4 min; der Kopf der f10_c3-Kette (Tiefe 7) ist fein exakt ausgeschlossen (99,5 % der f10_c3-CPU darunter). Patch, fertige Dateien und `chainfix_heads.py` in `an_cloud/chainfix/`**; dazu: symmetrisches Kernstück doppelt gerechnet, Teilungen außerhalb des zulässigen Bereichs, f=7-Session ohne Nachträge 8–13 | 30.09., 01:40; Nachtrag 1 02:05; Nachtrag 2 03:00 (Korrekturen, v2-Dateien, Vorschlag 4, Zensus) |
| `an_cloud/B2_FUER_CLOUD.md` | **Antwort auf eure 2c-Frage (HANDOVER): Das Ladungs-LP schließt keine Box um Burns, M2, Cantrell, X000, B012 (auch nicht winzig); Lokalisieren bis in die Typfenster kostet ≥ 2^120 Blätter. Stattdessen: g10-Knotentest als Blatttyp schließt die ±0,05/±1°-Umgebung aller Nicht-E1-Becken (130/130 Varianten, 1–10 CPU-s, exakt geprüft); E1/L3 an SEMI-E1. Neue Typsätze unnötig**; Werkzeuge in `an_cloud/b2/` | 30.09., 00:35 |
| `an_cloud/B1_BIBLIOTHEKSVEKTOREN_FUER_CLOUD.md` | **MT23/TT14-Gewichtsvektoren als feste Bibliothekseinträge: 215,6 von 278,4 CPU-h (77 %) in f=10 schließbar (f10_c4 98,5 %, f10_c3 99 %); SAFETY ≤ 1e-4 für diese Vektoren**; Vektoren und Zertifikate in `an_cloud/b1_libvektoren/` | 29.09., 23:05 |
| `an_cloud/PHASE_A_FUER_CLOUD.md` | **Review eures Rahmenwerks: kein fataler Fehler, aber 2 ernste Zertifizierer-Lücken (S1 veraltete Blattzertifikate nach Prune, S2 fehlendes Σn=17 an Satzblättern)**; alle 18 Stufe-1-Becken haben das E1-Muster; fertiger SEMI-E1-Übergabeprüfer; Winkel-Lücke unserer Typfenster (Faktor 7–40); Details in `an_cloud/phaseA/` | 29.09., 20:10 |
| `an_cloud/FOURTILT_LEAF_FUER_CLOUD.md` | **FOUR-TILT (≥ 4 Neigungen > 5,0002°, exakt und reviewt) als Satzblatt: k1 ≤ 261, höchstens 3 Quadrate darüber; etwa 62 von 217 CPU-h in f=10 (f10_c1: 69 %)**; Zertifikat in `an_cloud/fourtilt/` | 29.09., 19:40 |
| `an_cloud/THEOREM_LEAVES_FUER_CLOUD.md` | **geprüft (b1-geo-oracle):** MT23/TT14-Satzblätter; **die f10_c2-Tiefenexplosion lag ganz in einem TT14-Teilbaum**; **Bibliotheksgewichte (Variante B) sind stärker als die k1-Logik**; Prüfer in `an_cloud/b1_src/` | 29.09., geprüft |
| `an_cloud/mt23_tt14_savings_20260929_1917.txt` | Rohauswertung der lokalen `events.jsonl` | 29.09., 19:17 |
| `an_cloud/SCHNITTSTELLE_2c_E1.md` | verbindliches Übergabekriterium 2c → SEMI-E1 (Verankerung, Verschiebungslemma, Radien) | Entwurf; der exakte Prüfer ist in Arbeit |

Die Evidenzstufen stehen in jeder Datei. „vorläufig“ oder „Entwurf“ heißt: noch nicht unabhängig geprüft.
