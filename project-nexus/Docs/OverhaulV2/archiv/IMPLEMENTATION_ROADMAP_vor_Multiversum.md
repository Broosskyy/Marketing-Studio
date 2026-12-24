# Umsetzungsplan

Umfang in Größen: **S** klein, **M** mittel, **L** groß, **XL** muss vor Beginn weiter zerlegt werden. Es sind Vergleiche untereinander. Zeiten nenne ich erst, wenn die ersten Pakete gezeigt haben, wie viel in einer Runde wirklich fertig wird.

**Grundregel:** Eine Phase beginnt erst, wenn du die vorige abgenommen hast. Ausgenommen ist der Android-Strang, der nebenher läuft.

```
Phase 0 ─► Phase 1 ─► Phase 2 ─► Phase 3 ─► Phase 4 ─► Phase 5 ─► Phase 7 ─► Phase 8
              │                                            ▲
              └──────── N1, N2 (Netz) ──────► Phase 6 ─────┘
Android  ─────┴── erster Start ── Bedienung ── Budgets ── je Phase mitgeprüft ──────►
```

Anpassung gegenüber deinem Vorschlag: Der gemeinsame Bewegungskern (Vorarbeit für Phase 6) liegt schon in Phase 1, und zu Phase 3 gehören zuerst nur **drei** statt acht bis zwölf Pilotfiguren.

---

## Phase 0: Sicherung und Bestandsaufnahme

| Feld | Inhalt |
|---|---|
| Zielsetzung | Vergleichsstand sichern, Probleme messen statt vermuten, Plan vorlegen |
| Bestehende Grundlagen | Version 0.2.3, 21 Spielteile, reproduzierbare Inhalte |
| Fehlende Systeme | Messung von Fußrutschen, Griffen, Helligkeit, Leselast: **jetzt vorhanden** |
| Technische Abhängigkeiten | Android-Modul von Unity (Administrator-Abfrage) |
| Prioritäten | Sicherung, Testerversion, Messung, Plan |
| Aufwand | M |
| Risiken | Messfehler. Einer wurde gefunden und behoben, siehe [CURRENT_STATE_AUDIT.md](../CURRENT_STATE_AUDIT.md) |
| Testanforderungen | alle Teile auf einem Build |
| Visuelle Abnahme | Inventarbilder |
| Lieferergebnisse | 0.2.4, Tester-ZIP, 18 Dokumente, Vorher-Video, Messtabellen |
| Windows / Android | Korrekturen / Vorbereitung des Builds |
| Parallel möglich | – |

## Phase 1: Qualität des Kernspiels (Version 0.3)

| Feld | Inhalt |
|---|---|
| Zielsetzung | Laufen, Zielen, Sehen fühlen sich richtig an, mit den Inhalten von heute |
| Bestehende Grundlagen | reaktionsschnelle Steuerung, eigenes Bewegungssystem, Kamera mit Hindernisprüfung, Messteile |
| Fehlende Systeme | Seitwärtsschritte, Standfuß, Griffdaten, Halterungen, Innenlicht, Kamera-Profile |
| Technische Abhängigkeiten | M1 vor M2 bis M8, M4 gemeinsam mit A1 |
| Prioritäten | M1 → M2 → M4 + A1 → L1, L2 → M3 → C5, C1 → M5 → M6 → M7 → L3 → C3, C4 → M8 |
| Aufwand | XL, verteilt auf die genannten Pakete |
| Risiken | Bewegung wird schöner, aber träger. Gegenmittel: Reaktionszeit wird mitgemessen. Generator stößt bei natürlichem Gang an Grenzen |
| Testanforderungen | `gait`, `grips`, `light`, `camera`, alle 21 Teile, gleiche Eingaben ergeben gleiche Bahn |
| Visuelle Abnahme | Vorher-Nachher-Video mit gleicher Kamera, Nahaufnahmen aller Waffen, Lichtbogen aller 29 Orte |
| Lieferergebnisse | Version 0.3, Video, aktualisierte Tabellen, neues Tester-ZIP |
| Windows / Android | spürbar besser / Bewegungskern spart Rechenzeit, Lichtsonden statt vieler Lampen |
| Parallel möglich | **Licht** (L1 bis L3), **Kamera-Prüfteil** (C5) und **Bewegung** berühren verschiedene Dateien |

## Phase 2: Spielbeginn (0.4)

| Feld | Inhalt |
|---|---|
| Zielsetzung | Fünf Neulinge erreichen Minute 30 ohne Hilfe |
| Bestehende Grundlagen | Altstadt, Wohnung, Teehaus, Dialoge, Mawgrid, Auftragssystem |
| Fehlende Systeme | Hinweis-System, stufenweise Anzeige, Akt 0, Lexikon |
| Technische Abhängigkeiten | Phase 1, vor allem Bewegung und Licht in der Altstadt |
| Prioritäten | N9 → N1 → N2 → N3 → N4 → N5, N6, N10 → N7 → N8 |
| Aufwand | L |
| Risiken | Eigene Betriebsblindheit. Nur echte Neulinge zählen |
| Testanforderungen | Testspieler „Neuling“, Leselast, alte Spielstände |
| Visuelle Abnahme | Anzeige in den ersten 15 Minuten, beide Sprachen, vier Seitenverhältnisse |
| Lieferergebnisse | neue erste Stunde, Lexikon, Bericht der Testrunde |
| Windows / Android | gleich / Hinweise zeigen Berührungssymbole |
| Parallel möglich | Lexikon und Hinweis-System getrennt von Akt 0 |

## Phase 3: Figuren und Verwandlungen (0.5)

| Feld | Inhalt |
|---|---|
| Zielsetzung | Drei Pilotformen, die niemand verwechselt |
| Bestehende Grundlagen | Figurengenerator, Editor, Atelier, zwei Anzüge |
| Fehlende Systeme | Skelettfamilien, Figuren als Daten, Porto, Ausrüstungsplätze, Verwandlungsvorgänge |
| Technische Abhängigkeiten | Griff-System, Bewegungsprofile, Kamera-Profile |
| Prioritäten | Datenmodell → Eidritterin → Torwächter → Papierfalter → Halt zur Abnahme → weitere sieben |
| Aufwand | XL, je Pilot L |
| Risiken | Neue Körper brechen Kletterstellen, Türen, Kamera. Jede Form fährt deshalb alle Räume ab |
| Testanforderungen | jede Form × Waffen × Räume, Umrissvergleich, alte Spielstände |
| Visuelle Abnahme | vier Haltepunkte je Figur: Umriss, Gang, Modell, Spiel |
| Lieferergebnisse | drei spielbare Formen, neun Ausrüstungsplätze für Menschen, Atelier A5 bis A8 |
| Windows / Android | neue Inhalte / je Form Budget gemessen |
| Parallel möglich | Modell, Bewegung und Wirkung je Figur nach Freigabe des Umrisses |

## Phase 4: Welt (0.6 und 0.7)

| Feld | Inhalt |
|---|---|
| Zielsetzung | Harrenmark, danach Untermarkt in Corrow |
| Bestehende Grundlagen | Weltgenerator, Nachladen von Gebieten, Tagesplan, Verkehr, Wetter |
| Fehlende Systeme | Regionspakete, Gelände, Vegetation in Menge, Vierbeiner, Läden mit Personal, Nahttore |
| Technische Abhängigkeiten | Eidritterin (Architektur und Stil), Skelett V |
| Prioritäten | Regionspaket → Gelände und Licht → Stadt → Bewohner → Kapitel → Boss → Nebeninhalte |
| Aufwand | XL je Region |
| Risiken | Leere Landschaft. Gegenmittel: klein bleiben, zehn Minuten Spaziergang als Prüfung |
| Testanforderungen | Speicher bei zehn Wechseln, Bildzeiten, Wegfindung, Spielstände |
| Visuelle Abnahme | Tag und Nacht von zwölf festen Punkten, Vergleich mit Meridian |
| Lieferergebnisse | zwei Regionen, Akt 2, erstes Reittier |
| Windows / Android | Nachladen statt alles im Paket / wichtigster Schritt gegen die Paketgröße |
| Parallel möglich | Bausteine, Musik, Gegner und Kapiteltexte nach gemeinsamem Stilblatt |

## Phase 5: Rollenspiel-Grundlage (0.8)

| Feld | Inhalt |
|---|---|
| Zielsetzung | Eine Figur bewusst entwickeln, allein und zu viert |
| Bestehende Grundlagen | 27 Talente, 15 Kräfte, Werkbank, Laden, Handel im Server |
| Fehlende Systeme | Klassen, sichtbare Ausrüstung im Ganzen, Berufe, Verlies, Ansehen, Gilden |
| Technische Abhängigkeiten | Regelkern für Fähigkeiten, Ausrüstungsplätze aus Phase 3 |
| Prioritäten | gemeinsame Kampfregeln → vier Klassen → Verlies allein → zwei Berufe → Ansehen → Gilden |
| Aufwand | XL |
| Risiken | Verwässerung durch zu viele Zahlen. Höchstens fünf Werte je Gegenstand |
| Testanforderungen | Fortschritt ohne Zuweisung, Simulation der Wirtschaft, jede Klasse beendet jedes Kapitel |
| Visuelle Abnahme | Ausrüstung in allen Kombinationen ohne Durchdringung |
| Lieferergebnisse | vier Klassen, ein Verlies, zwei Berufe |
| Windows / Android | gleich |
| Parallel möglich | Berufe, Verlies und Klassen nach Festlegung der Regeln |

## Phase 6: Mehrspieler und Crossplay (0.9)

| Feld | Inhalt |
|---|---|
| Zielsetzung | Zwei Menschen spielen ein Kapitel über das Internet, danach eine gemeinsame Zone |
| Bestehende Grundlagen | Raum-Server, Konten, Handel, fünf Modi |
| Fehlende Systeme | geprüfte Verschlüsselung, Sichtbarkeit, Regionsserver, Übergabe, Betrieb, Moderation |
| Technische Abhängigkeiten | Bewegungskern (Phase 1), Regelkern (Phase 5), zweites Gerät, später Server mit Kosten |
| Prioritäten | N1 → N2 → N3 → N4 → N5 → N6 → N7 aus [MULTIPLAYER_AND_CROSSPLAY.md](../MULTIPLAYER_AND_CROSSPLAY.md) |
| Aufwand | XL |
| Risiken | größtes technisches Risiko des Projekts, dazu Recht und laufende Kosten |
| Testanforderungen | echte Leitungen, Verlust und Verzögerung, Betrugsversuche, Absturz des Servers |
| Visuelle Abnahme | Mitspieler bewegen sich so sauber wie die eigene Figur |
| Lieferergebnisse | Koop, gemeinsame Zone im geschlossenen Test |
| Windows / Android | gleiches Protokoll, getrennte Ranglisten |
| Parallel möglich | N1 schon ab Phase 1 |

## Phase 7: Weitere Modi

| Feld | Inhalt |
|---|---|
| Zielsetzung | Modi, die auf fertigen Teilen aufbauen |
| Bestehende Grundlagen | Team-Gefecht, Waffenleiter, Brandung und weitere, Rennen, Terrassen, LAMPLIGHTER |
| Fehlende Systeme | große Karten, viele Spieler, Fahrzeuge im Netz |
| Technische Abhängigkeiten | Phase 6 |
| Prioritäten | Kirmesrennen → Bauen und Überleben → Partyspiele → Fahrzeugkampf → Extraction → Battle Royale |
| Aufwand | je Modus M bis XL |
| Risiken | Zersplitterung der Spieler. Ein Modus kommt nur dazu, wenn ein anderer gut besucht ist oder allein mit Bots Spaß macht |
| Testanforderungen | je Modus eigene Runde mit Bots und Menschen |
| Visuelle Abnahme | je Modus eigene Karte aus vorhandenen Bausteinen |
| Lieferergebnisse | einzeln, nie mehrere gleichzeitig |
| Windows / Android | je Modus Eignung für Berührung geprüft |
| Parallel möglich | ja, Modi sind voneinander unabhängig |

| Modus | Gleiche Figur und Ausrüstung wie im Abenteuer? |
|---|---|
| Koop, Verlies, Bauen und Überleben | ja |
| Arena, Kontrollpunkte, taktischer Shooter | Aussehen ja, Werte einheitlich |
| Rennen | Aussehen und Fahrzeuglack ja |
| Battle Royale, Extraction | Aussehen ja, Ausrüstung wird in der Runde gefunden |

## Phase 8: Feinschliff und Plattformen (1.0)

| Feld | Inhalt |
|---|---|
| Zielsetzung | ein Stand, den man Fremden guten Gewissens gibt |
| Bestehende Grundlagen | Profile, automatische Anpassung, Messungen |
| Fehlende Systeme | Absturzberichte mit Einwilligung, Barrierefreiheit im Ganzen, Shop-Unterlagen, Alterseinstufung |
| Technische Abhängigkeiten | Mac und Apple-Zugang, Steam-Zugang, Geräte |
| Prioritäten | Stabilität → schwache Hardware → Klang → Steam Deck → Linux → Apple |
| Aufwand | L |
| Risiken | Signatur unter Windows: Unsignierte Programme werden von Windows gewarnt oder blockiert. Ein Zertifikat kostet Geld |
| Testanforderungen | Dauerlauf, alte Spielstände, fremde Rechner |
| Visuelle Abnahme | Durchgang aller Regionen mit dir |
| Lieferergebnisse | Veröffentlichungskandidat. **Veröffentlicht wird nur durch dich** |
| Windows / Android | beide gleichrangig |
| Parallel möglich | je Plattform |

---

## Die nächsten Arbeitspakete, konkret

Reihenfolge nach deiner Freigabe von Phase 1:

| Nr. | Paket | Fertig, wenn | Umfang |
|---:|---|---|---|
| 1 | **M1** gemeinsamer Bewegungskern | gleiche Eingaben ergeben gleiche Bahn wie 0.2.4, alle Teile grün | L |
| 2 | **M2** Schritte in acht Richtungen, Standfuß | Rutschen unter 5 und 8 % | L |
| 3 | **M4 + A1** Griff-System und Waffenansicht im Atelier | Tabelle unter den Schwellen, Nahaufnahmen von dir gesehen | L |
| 4 | **L1 + L2** Licht für Innenräume und Nacht | kein begehbarer Ort unter der Schwelle | L |
| 5 | **M3** Anlaufen, Bremsen, Drehen | Vergleichsvideo | M |
| 6 | **C5 + C1** Kamera prüfen, Einstellungen | Bericht ohne Kamera in Wand oder Figur | M |

Nach Paket 2 bekommst du das erste Vergleichsvideo. So siehst du früh, ob die Richtung stimmt, bevor der Rest folgt.

## Zuständigkeiten bei paralleler Arbeit

Die Grenzen stehen in [MMORPG_ARCHITECTURE.md](../MMORPG_ARCHITECTURE.md). Zwei Arbeitsstränge fassen nie dieselbe Datei an. Subagenten bekommen nur abgeschlossene Aufgaben mit messbarem Ergebnis, zum Beispiel „Licht für die Metro“ oder „Prüfteil Kamera“.
