# Umsetzungsplan

Stand 25. Dezember 2026, neu gefasst nach der Ausrichtung auf ein gemeinsames Multiversum ([frühere Fassung](archiv/IMPLEMENTATION_ROADMAP_vor_Multiversum.md)). Überblick und Entscheidungen: [MASTERPLAN.md](MASTERPLAN.md).

Umfang als Vergleich untereinander: **S** klein, **M** mittel, **L** groß, **XL** wird vor Beginn weiter zerlegt. Zeiten stehen hier bewusst keine.

## Was von was abhängt

```
Phase 1 Kernspiel 0.3 ──────────────┐
  Bewegung ─► Griffe ─► Atelier     │
  Licht, Kamera, Kampf, Texte       ├─► 2 Unterbau 0.4 ─► 3 Wesen 0.5 ─► 6 Rollenspiel 0.8 ─► 7 Gemeinsam 0.9 ─► 8 Reife 1.0
                                    │        │                │                                    ▲
Piloten A B F G (Wesen) ─► ◆ Halt 1 ┘        └─► 4 Welten 0.6 ┴─► 5 Materie 0.7 ───────────────────┘
Piloten C D (Welten)    ─► ◆ Halt 1 ─────────────────▲                 ▲
Pilot E (Harmonie)      ─► ◆ Halt 1                  │                 │
                                          Weltpakete ┘      Rückweg, Besitz, Rechte
Android: Modul ─► erste APK ─► Bedienung ─► in jeder Phase mitgeprüft
Forschung F: beginnt mit Messungen aus Pilot D, hält nie eine Phase auf
```

**Drei Abhängigkeiten sind hart.** Wer sie überspringt, baut doppelt:

1. **Wesen vor Ausrüstung.** Ein Helm-Platz ist sinnlos, solange nicht feststeht, was ein Wesen ohne Kopf stattdessen hat.
2. **Weltpakete vor der zweiten großen Welt.** Heute steckt alles in einem Paket, und jede Welt würde jeden Build vergrößern.
3. **Besitz, Rechte und Rückweg vor gemeinsamem Bauen.** Das lässt sich in gespeicherte Welten nicht nachträglich einziehen.

## Phase 1: Kernspiel (0.3), umgesetzt und gemessen, noch nicht von dir abgenommen

Was davon erreicht ist und was nicht, steht mit allen Messwerten in [PHASE_1_ERGEBNIS.md](PHASE_1_ERGEBNIS.md). Die bekannten Mängel sind für 0.3.1 und 0.4.0 vorgemerkt: [OFFENE_PUNKTE.md](OFFENE_PUNKTE.md).

**Weiter seit dem 25. Dezember 2026:** Der Besitzer hat die Pause aufgehoben. Bis er zu [Halt 1](ENTSCHEIDUNGEN_HALT_1.md) entschieden hat, entstehen nur Verbesserungen am vorhandenen Spiel, die keine dieser Antworten brauchen (Version 0.3.1). Abgenommen wird weiter nach Bildern und Spielgefühl, nicht allein nach Messwerten.

| Paket | Fertig, wenn |
|---|---|
| Bewegung | Füße rutschen höchstens 5 % (Zielen 8 %), acht Richtungen, Juno, HALCYON und BASALT erkennbar verschieden |
| Griffe, Nahkampf | Waffe höchstens 8° schräg, Hand höchstens 15 mm entfernt, Schwung und Trefferfläche gleich |
| Licht | alle 145 Ansichten neu gemessen, Schwellen aus [QUALITY_GATES.md](QUALITY_GATES.md) |
| Kamera, Steuerung | keine Kamera in Wand oder Figur, Tastenbelegung ohne Hänger |
| Kampf, Ton | Bild, Ton und Schaden zur gleichen Zeit |
| Texte | vollständig deutsch und englisch, nichts abgeschnitten |
| Atelier | Prüfstand für Gang, Griffe, Licht und Vergleich |
| Abschluss | alle Spielteile auf **einem** Build, auch verwundbar und ohne geschenkte Fähigkeiten, Tester-ZIP |

## Version 0.3.1: Ruhiger Einstieg

Verbesserungen am vorhandenen Spiel, für die keine Antwort aus Halt 1 nötig ist. Neue Welten, Figuren und Geschichten sind nicht dabei. **Alle vier Pakete sind umgesetzt und geprüft (25. Dezember 2026).** Ob der Einstieg jetzt verständlich ist, können nur Menschen sagen.

| Paket | Inhalt | Fertig, wenn |
|---|---|---|
| Einstieg | Anzeige baut sich mit dem auf, was man gerade braucht; Gegner kommen in vier kleinen Gruppen; Halcyon hilft, wenn man nicht weiterkommt; drei Arten zu beginnen | die Eröffnung mit und ohne Hinweise bis zum Ende läuft und weniger zu lesen ist als in 0.3.0 |
| Titelbild | höchstens fünf Knöpfe, alles andere unter „Weitere Modi“ | jeder Modus mit Maus, Controller und Fingern erreichbar bleibt |
| Riss | ruhiger dunkler Boden statt bunter Felder | Gegner, Warnkreise und Boss sich abheben |
| Gegner | Breacher und Engineer zielen sichtbar, nachts hellere Kanten | die Bilder es zeigen und mehr Ansichten die Schwelle erreichen als in 0.3.0 |

## Version 0.3.2: Fehler am vorhandenen Spiel

Mech läuft nicht mehr in Häuser, Füße sinken nicht mehr ein, BASALT hält die Waffen besser. Geprüft wurden die betroffenen Teile und die ganze Kampagne, nicht alle 70 Teile: [Rohdaten](daten/pruefung_0.3.2/LIESMICH.md).

## Version 0.4.0: Das Tor (in Arbeit)

**Auftrag vom 25. Dezember 2026:** wieder sichtbare Fortschritte am Spiel. Noch nicht freigegebene Entwürfe dürfen als gekennzeichnete, abschaltbare Prototypen ins Spiel. Halt 1 bleibt offen, nichts davon ist damit endgültig entschieden.

| Paket | Inhalt |
|---|---|
| Harrenmark | zweite Welt, durch ein Tor in Meridian erreichbar: Marktstadt, Burg, Wald, Brücke, Inseln |
| Inhalt dort | eigene Gegner, erster Eid, Boss, Geheimnisse, Musik |
| Wesen | Perlenschnur, Umlauf und Eidritterin als spielbare Verwandlungen |
| Bild | Klima je Welt, Himmel, Wetter, Wiesen, Kantenlicht, Stufe für 4K |

## Piloten, alle sieben ausgewertet

| Pilot | Frage | Bestanden, wenn | Ergebnis | Folge für den Plan |
|---|---|---|---|---|
| A Körper | Trägt eine Grundlage fünf völlig verschiedene Wesen? | keines braucht eine Sonderregel im Kern | **ja**, sechs Wesen auf einer Klasse. Eines kommt an Hindernissen nicht vorbei | Umzug kann beginnen (Phase 2), Wege um Hindernisse je Wesen prüfen |
| B Kampf | Können drei Arten denselben Gegner verschieden bekämpfen? | gleiche Schnittstelle, sichtbar anderes Spiel | **ja**, technisch | Ausgleich der Stärke kommt erst mit Menschen, die spielen (Phase 3) |
| C Welten | Wechsel ohne Verlust? | Fortschritt, Zustand und Ausrüstung gleich, auch nach Speichern | **ja**, für eine Person | Aufteilung des Zustands bleibt so, übers Netz erst in Phase 7 |
| D Materie | Abbauen, sammeln, Neues bauen? | nichts entsteht aus nichts, Rückweg funktioniert, Kosten gemessen | **ja**, in einem begrenzten Gebiet | Phase 5 plant mit Bauorten fester Größe, nicht mit ganzen Welten |
| E Harmonie | Passen die Stile in ein Bild? | du sagst ja | **offen.** Messwerte gut, Schwarm und Wasser heben sich zu wenig ab | bei Nein: Bildsprache ändern, nicht das Licht je Figur |
| F Fähigkeiten | Sechs Arten, eine Schnittstelle, je eigene Wirkung? | jede ohne Text erkennbar | **technisch ja.** Ob man sie ohne Text erkennt, muss ein Mensch sagen | die 15 vorhandenen Kräfte können umziehen (Phase 2) |
| G Größen | 0,3 bis 30 m zusammen? | keine Aussetzer in Physik, Kamera, Bewegung | **bis 12 m ja**, 30 m nur zum Teil | spielbare Wesen bis 12 m, Größeres vorerst als Gegner oder Ort |

Ergebnisse: [MULTIVERSE_PILOT_PROJECTS.md](MULTIVERSE_PILOT_PROJECTS.md).

## ◆ Halt 1: Identität

Du bekommst nebeneinander: Hintergrundgeschichten, gemeinsame Szenen in mindestens zwei Bildsprachen, den Katalog der Wesen, Universen, Einstiege und die Messwerte der Piloten. Du wählst **eine Geschichte, eine Bildsprache, drei Wesen, eine zweite Welt, einen Einstieg**. Vorher entsteht nichts Endgültiges.

## Phase 2: Unterbau und Einstieg (0.4)

| Feld | Inhalt |
|---|---|
| Ziel | Das heutige Spiel läuft unverändert gut auf dem gemeinsamen Unterbau. Neulinge verstehen die erste Stunde |
| Schritte | Held auf `Being` umstellen → Formen anschließen → 15 Kräfte auf das Fähigkeitssystem → Gegner → Spielstände → Weltpakete vorbereiten → neuer Einstieg |
| Umfang | XL |
| Größtes Risiko | Umbau am lebenden Spiel. Deshalb einzeln umschaltbar, der alte Weg bleibt bis zur Abnahme erreichbar |
| Abnahme | alle Spielteile grün, gleiche Bahn bei gleicher Eingabe, alte Spielstände laden, fünf Neulinge kommen ohne Hilfe durch |

## Phase 3: Drei Wesen (0.5)

| Feld | Inhalt |
|---|---|
| Ziel | Drei spielbare Wesen, die sich anders bewegen, anders tragen und dieselbe Aufgabe anders lösen |
| Schritte | je Wesen vier Haltepunkte: **Umriss → Gang → Modell → Spiel** |
| Umfang | je Wesen L |
| Größtes Risiko | Räume, Türen und Rätsel sind für 1,8 m gebaut. Jedes Wesen geht deshalb jeden Ort einmal ab |
| Abnahme | Kampagne mit jedem Wesen beendbar oder bewusst und verständlich ausgenommen |

## Phase 4: Welten (0.6)

| Feld | Inhalt |
|---|---|
| Ziel | Eine zweite Welt mit eigenem Gesetz, eigenem Licht, eigenen Bewohnern, verbunden mit Meridian |
| Schritte | Weltpakete → Gesetz spielbar in Grau → Stilprobe zur Abnahme (◆ Halt 3) → Bewohner → Kapitel → Wechselwirkung mit Meridian |
| Umfang | XL |
| Größtes Risiko | große leere Welt. Klein anfangen, zehn Minuten Spaziergang müssen sich lohnen |
| Abnahme | zehn Wechsel ohne Speicheranstieg, Tag und Nacht von festen Punkten verglichen |

## Phase 5: Materie (0.7)

| Feld | Inhalt |
|---|---|
| Ziel | Abbauen, Zerstören und Erschaffen als Teil des Abenteuers, nicht als eigener Modus |
| Schritte | Bauorte mit Besitz und Rückweg → Werkstoffe mit Eigenschaften → Maschinen → eigene kleine Welt, lokal |
| Umfang | XL |
| Größtes Risiko | Rechenzeit und Spielstände wachsen unbegrenzt. Feste Budgets je Ort |
| Abnahme | Budget gehalten, Mengen bleiben erhalten, Wiederherstellen geprüft |

## Phase 6: Rollenspiel (0.8)

| Feld | Inhalt |
|---|---|
| Ziel | Ein Wesen bewusst entwickeln. Alles davon geht allein |
| Schritte | Wege statt starrer Klassen → sichtbare Ausrüstung nach Plätzen → Berufe → erstes Verlies mit Begleitern oder Mitspielern → erster Riesengegner |
| Umfang | XL |
| Größtes Risiko | Zahlenflut. Höchstens fünf Werte je Gegenstand |
| Abnahme | Fortschritt ohne geschenkte Punkte erspielt, Wirtschaft simuliert |

## Phase 7: Gemeinsam (0.9)

| Feld | Inhalt |
|---|---|
| Ziel | Zu zweit durch ein Kapitel, danach eine gemeinsame Welt, danach geteilte Spielerwelten |
| Schritte | echte Leitungen testen → ein Kapitel zu zweit → Gruppe und Verlies → gemeinsame Zone → eingeladene Gäste in der eigenen Welt |
| Umfang | XL |
| Größtes Risiko | Betrieb, Recht, Moderation, laufende Kosten. **◆ Halt 4 vor jeder Ausgabe** |
| Abnahme | Verlust und Verzögerung, Betrugsversuche, Absturz des Servers, Rechte beim Bauen |

## Phase 8: Reife (1.0)

Stabilität, schwächere Rechner, Barrierefreiheit, Klang im Ganzen, weitere Plattformen, Unterlagen. Veröffentlicht wird nur durch dich.

## Spezielle Aktivitäten

Rennen, Arena, Kontrollpunkte, Extraction, Battle Royale, Partyspiele und Ähnliches sind **Orte und Ereignisse in der Welt**, keine getrennten Menüs mit eigenem Fortschritt. Jede kommt einzeln, frühestens nach Phase 6, und nur, wenn sie allein mit Bots Spaß macht.

## Forschung F

| Frage | Erster Versuch | Abbruch, wenn |
|---|---|---|
| Naturgesetze durch Spieler ändern | ein Raum, drei Regler | es das Spiel nur durcheinanderbringt |
| Planeten formen | Simulation mit grobem Raster statt echter Materie | der Übergang zur begehbaren Welt nicht überzeugt |
| Kreaturen selbst entwerfen | Bewegung aus der Form ableiten | Ergebnisse meist kaputt aussehen |
| Zerstörung im Großen | vorbereitete Bruchstücke gegen Blöcke messen | die Bildzeit nicht zu halten ist |
| Tausende Wesen an einem Ort | Simulation in Stufen | der Server mehr als ein Rechner sein müsste |

Ein Forschungsergebnis wird erst ein Planungsziel, wenn es gemessen ist und du es gesehen hast.

## Regeln für paralleles Arbeiten

- Ein Bereich, ein Arbeitszweig, klare Dateien. Zusammengeführt wird an einer Stelle.
- Gemeinsame Wörter und Schnittstellen stehen in [UNIVERSAL_CHARACTER_ARCHITECTURE.md](UNIVERSAL_CHARACTER_ARCHITECTURE.md) und [WORLD_AND_DIMENSION_ARCHITECTURE.md](WORLD_AND_DIMENSION_ARCHITECTURE.md).
- Kein Bereich gilt als fertig, bevor er zusammengeführt im echten Spiel angesehen wurde.
