# 04 · Umsetzungsprotokoll

## Paket 1 (Masterplan V1.10 bis V2.00, erstes Arbeitspaket) · 2026-12-15

### Änderungen
| Bereich | Änderung | Datei(en) |
|---|---|---|
| Veröffentlichungsschutz | Pages-Deploy nur noch per manuellem Start auf `main` (vorher bei jedem Push auf main) | `.github/workflows/casual-games-web.yml` |
| Veröffentlichungsschutz | Vercel-Git-Deployments deaktiviert | `vercel.json` (Repo-Wurzel + Spielordner) |
| Doku | Bestandsaufnahme, Konzept, Roadmap, Asset-Katalog, Wellen, Welle 1 (10 Blätter, 76 Assets, Prompts), Styleguide, Referenzbild | `docs/`, `ASSETS.md` |
| Werkzeug | Asset-Spezifikation als einzige Quelle | `tools/wave_specs.py` |
| Werkzeug | Asset-Pipeline (freistellen, schneiden, prüfen, skalieren, benennen, Manifest, Bericht) | `tools/asset_pipeline.py` |
| Spiel | Manifest-Ebene mit Fallback vor der bisherigen Grafiksuche | `art/asset_manifest.gd`, `ui/world_eater_skin.gd` |
| Projekt | `docs/`, `tools/`, `art/incoming/` per `.gdignore` aus dem Godot-Import und Export ausgeschlossen | `.gdignore` |

Spielinhalte, Balancing und Speicherstände sind unverändert. Das Manifest ist leer, das Spiel sieht also aus wie vorher.

### Testergebnisse
| Suite | Ergebnis |
|---|---|
| Godot `tests/gameplay_checks.gd` | 900 PASS, 0 FAIL (2 neue Manifest-Checks) |
| Pipeline `tools/test_asset_pipeline.py` | 7/7 OK (1,5 s) |
| Server `online/test_server`, `test_arena` | OK |
| End-to-End | Testblatt (Magenta, 4×2) → Pipeline → Godot-Import → Spieler-Sprite im laufenden Spiel ersetzt (Screenshot geprüft), danach zurückgesetzt |

### Offene Punkte, die nur du erledigen kannst
- **Vercel-Dashboard:** Projekt prüfen bzw. Git-Verbindung trennen. `vercel.json` greift erst, wenn es auf dem verbundenen Branch liegt.
- **Repo-Sichtbarkeit:** Das Repo ist öffentlich, laut README unerwünscht. GitHub → Settings → Danger Zone → Private. Achtung: GitHub Pages braucht bei privaten Repos einen kostenpflichtigen Plan.
- **Grafikwelle 1** in ChatGPT erzeugen (Prompts in `docs/assets/WELLE_01.md`).

## Paket 2 · V1.10 Foundation (Teil 1) · 2026-12-15

### Änderungen
| Bereich | Änderung | Datei(en) |
|---|---|---|
| **Spielstand-Sicherheit** | Vorher wurde ein Spielstand mit anderer Versionsnummer als 1 verworfen und beim nächsten Speichern durch einen leeren ersetzt. Jetzt: `SAVE_VERSION` + `migrate()` (schrittweise, unbekannte Felder bleiben erhalten, Lücken werden abgelehnt statt geraten). Ein Spielstand einer **neueren** Version wird nie überschrieben, sondern vorher nach `progress.future.json` kopiert. Version bleibt 1, damit ältere installierte Builds nichts falsch lesen. | `core/progress_store.gd` |
| **Fairer Shop** | Münz- und XP-Pakete entfernt. Vorschau nur mit Kosmetik (Gründerpaket, Chrom-Skin, Neon-Explosionen). Werbehinweis: Videos nur nach der Runde. | `core/hero_progress.gd`, `main.gd`, `ui/localization.gd` |
| **main.gd aufgeteilt** | 3243 Zeilen → 5 Schichten über eine Vererbungskette: `game/game_base.gd` (Zustand, Helfer), `game/classic_board.gd` (Classic-Brett), `game/meta_ui.gd` (Held, Inventar, Schmiede, Shop, Pass, Belohnungen, Karriere), `game/modes.gd` (World Eater, Rush, Werkstatt), `main.gd` (Start, Menü, Spielschleife). Die Zuordnung wurde aus dem Aufrufgraphen berechnet. 19 zentrale Funktionen haben Platzhalter in der Basis. Geprüft: Keine einzige Codezeile ging verloren, hinzu kamen nur Kopfzeilen und Platzhalter. | `game/*.gd`, `main.gd` |
| **Tagesaufgaben** | Daily Rush und Daily Endless unter einem Menüpunkt „Tagesaufgaben“ mit Anzeige „N offen“ | `main.gd` |

### Testergebnisse
| Suite | Ergebnis |
|---|---|
| Godot `tests/gameplay_checks.gd` | **910 PASS, 0 FAIL** (+10: Shop nur Kosmetik, Migration in Reihenfolge, Migrationslücke abgelehnt, aktueller Stand unverändert, neuere Version nicht falsch gelesen und gesichert, 4 × Tagesaufgaben) |
| Screenshots | Menü, Shop-Vorschau und Tagesaufgaben-Dialog nach der Aufteilung geprüft |

### Bekannt / nächster Schritt
- Dialoge nutzen die volle Höhe auch bei wenig Inhalt → Dialog-Redesign in V1.20.
- `game/meta_ui.gd` ist mit 1293 Zeilen noch die größte Schicht. Weiter zerlegen, wenn Helden und Ausrüstung in V1.40 umgebaut werden.

## Paket 3 · Grafikwelle 1 integriert · 2026-12-15

Geliefert: `Destroy_All_Asset_Welle_01.zip`, 10 Blätter. Inhalt und Raster weichen vom Plan ab (Heldenkits statt Mech-Stufen, Ausrüstung statt Upgrade-Icons, Blätter 09 und 10 im 4×3-Raster). Darum gibt es die Spezifikation „wie geliefert“ `docs/assets/welle_01_geliefert.json` (Quelle: `DELIVERED` in `tools/wave_specs.py`) mit der Zuordnung jedes Motivs zum Spiel-Schlüssel.

| Änderung | Details |
|---|---|
| Pipeline: Schneiden nach Objekten | Die Motive ragten über die gedachten Rasterlinien. Jetzt wird jedes Objekt (deckende Pixel) über seinen Schwerpunkt der Zelle zugeordnet. Weiche Ränder und Glow wachsen dem nächsten Objekt zu. So bleiben Objekte ganz, und es kommen keine Teile der Nachbarn mit. |
| Übernommen | 86 Assets, 0 Fehler: 8 Helden, 8 Mechs (gelb = Spieler MK1–4, blau = Skin-Linie), 8 Gegner, 6 Bosse, 8 Gebäude, 16 Requisiten, 8 Ausrüstung, 12 Ressourcen/Truhen, 12 Effekte |
| Im Spiel sichtbar | Spieler-Mech MK1–4, Kits, Scout, Shooter, Schildwache, Mörser, alle 5 Arena-Bosse, alle Gebäude, 16 Requisiten, Truhen, Energie, 6 Effekte |
| Fest eingebundene SVGs | Frostwächter, Magmatitan, Schildwache, Mörser und Kits laufen jetzt über das Manifest (mit SVG als Rückfall) |
| Alte Lauf- und Dash-Frames | abgeschaltet, sobald der neue Mech aktiv ist (sonst blitzte das alte Design auf) |
| Vorrätig, noch ohne Spiellogik | Ranger, Titan, blaue Mech-Linie, Overlord-Boss, 4 neue Gegnertypen, 8 Ausrüstungs-Icons, 6 Ressourcen-Icons, 6 Effekte |
| Nicht geliefert, bleibt alt | Heavy, LKW, Ventil, Reparaturdrohne, Bodenkacheln, Frost-/Magma-Türme, einige Atlas-Requisiten |

### Testergebnisse
| Suite | Ergebnis |
|---|---|
| Godot | **876 PASS, 0 FAIL**. Weniger als die 910 vorher, weil 34 Zuschnittprüfungen nur für Atlas-Ausschnitte gelten und bei Einzeldateien entfallen (geprüft per Vergleich mit leerem Manifest: identische Liste bis auf diese). Neu: Manifest mit 86 Einträgen, jedes lädt und ist quadratisch. |
| Pipeline | 10/10 Unit-Tests (neu: Objekte über Rasterlinien bleiben ganz, Zuordnung der Lieferung eindeutig) |
| `asset_pipeline.py check` | 86 Einträge, 0 Probleme |
| Screenshots | Schrottplatz-Lauf (Mech, Brecher, Requisiten), Frostgießerei mit Frostwächter und Schildwache |

Rohblätter liegen nur lokal in `art/incoming/` (18 MB, nicht im Git). Die Originale hat das Grafikteam.

## Paket 4 · Neue Gegner und Overlord (Grafiken aus Welle 1) · 2026-12-15

| Gegner | Verhalten | Werte |
|---|---|---|
| **Bomber** | läuft auf den Spieler zu und zündet in der Nähe eine Lunte (0,85 s), dann Explosion im Radius 110. Rammen oder weglaufen. Eine Selbstsprengung zählt nicht als Abschuss. | 62 LP, 30 Schaden |
| **Schwarm** | erscheint als Dreiergruppe, schnell und schwach | 30 LP je Drohne, 6 Schaden |
| **Läufer** | wartet, dann gerader Sprint (0,5 s mit 390 px/s) | 60 LP, 13 Schaden |
| **Beutedrohne** | einmal pro Runde ab 34 s, flieht und verschwindet nach 14 s. Gefangen: +700 Punkte, +6 Masse, +25 Energie, +6 LP. Entkommen: nichts. | 90 LP |
| **Overlord** | in Endless jeder 3. Sektor (3, 6, 9 …) als Boss mit eigenem Namen und eigener Grafik, +25 % LP | – |

Die neuen Typen erscheinen ab Sekunde 18 mit 30 % Wahrscheinlichkeit pro Spawn (statt eines normalen Gegners). Feedbacktexte DE/EN für die Beutedrohne.

### Balance (Bot-Simulation, 40 Runden je Gebiet, gleicher Bot)
| Gebiet | vorher | mit neuen Gegnern | neue Gegner aus (Kontrolle) |
|---|---|---|---|
| Schrottplatz | 29/40 | 27/40 | 31/40 |
| Reaktor | 24/40 | 33/40 | 25/40 |
| Hafen | 15/40 | 23/40 | 24/40 |
| Magma | 13/40 | 15/40 | 16/40 |

Die Kontrollspalte zeigt: Der Unterschied zu „vorher“ kommt hauptsächlich vom veränderten Zufallsablauf (Rauschen), nicht von den neuen Gegnern. Die Schwierigkeit bleibt im gleichen Rahmen. Frostgießerei 0/40 in allen Varianten: Der einfache Bot ignoriert die Frostfelder, das ist kein Spielproblem. Nach einem ersten Durchlauf wurden die neuen Typen härter eingestellt (Bomber 22→30 Schaden, Schwarm-LP 22→30, Heilung der Beutedrohne 12→6).

### Tests
Godot **875 PASS, 0 FAIL**. +11 neue Prüfungen (Bomber-Lunte und Explosion, kein Abschuss bei Selbstsprengung, Schwarm als Dreiergruppe, Beutedrohne: nur eine, flieht, Belohnung, Entkommen ohne Belohnung, Läufer-Sprint, Overlord-Sektoren, Overlord-LP direkt am Boss, Grafiken geladen). −12 durch die abgeschalteten alten Lauf-/Dash-Frames (Paket 3).

## Paket 5 · Musik und Pause-Menü (V1.20) · 2026-12-16

| Änderung | Details |
|---|---|
| **Musik** | 3 eigene Loops, per Code komponiert (`tools/music_gen.py` Version 2, ohne Samples, ohne Lizenzfragen), Stereo mit Abschnitten (Aufbau, Drop, Pause, Fill), Melodie mit Echo und Sidechain-Pumpen: Menü (96 BPM, 40 s), Kampf (128 BPM, 45 s), Boss (144 BPM, 40 s). OGG, zusammen etwa 1,3 MB. Kein Clipping, Spitzenpegel 0,88–0,93; Loop-Naht ≤ 0,03 |
| Musikplayer | `core/music_player.gd`: Überblendung 0,8 s, Wechsel automatisch: Menü → Kampf beim Rundenstart → Boss beim Boss-Auftritt → Menü am Ende. In Survival nach dem Boss zurück zur Kampfmusik |
| Einstellung | neuer Schalter „Musik“ (separat von Soundeffekten), gespeichert als `music` (Standard an, alte Spielstände bekommen „an“) |
| **Pause-Menü** | Karte mit Restzeit, Punkten und MK-Stufe, Knöpfe WEITER und RUNDE VERLASSEN, mit Hinweis, dass Verlassen keine Belohnung gibt |
| **MENU-Knopf sicher** | Bisher brach MENU eine laufende Runde sofort ab. Jetzt pausiert MENU zuerst |

Hinweis: Die Musik ist nicht probegehört (keine Audioausgabe in dieser Umgebung), nur technisch geprüft. Bitte einmal reinhören. Tempo, Tonart und Instrumente lassen sich in `tools/music_gen.py` ändern und in 3 Sekunden neu erzeugen.

### Tests
Godot **887 PASS, 0 FAIL** (+12: Musik 9, Pause-Menü 3). Screenshot des Pause-Menüs geprüft.

## Paket 6 · Ergebnisbildschirm und Layout-Fix (V1.20) · 2026-12-16

| Änderung | Details |
|---|---|
| **Layout-Fehler behoben** | Die World-Eater-Ansicht war 32 px breiter als das Design (640 px). Auf schmalen Handys wurden MENU- und Vollbild-Knopf abgeschnitten, sichtbar auch in allen früheren Screenshots. Ursache: Die Auswahlmenüs (Gebiet, Kit) wuchsen auf ihren längsten Eintrag. Mit echter Darstellung nachgemessen: Menü, Shop, Held, Tagesaufgaben, Werkstatt und World Eater enden jetzt alle bei 640/640. |
| **Ergebnisbildschirm neu** | abgedunkeltes Spielfeld, größere Karte mit Pop-in-Animation, Ergebnis in Grün/Rot, große Punktzahl mit Zifferngruppen, die hochzählt, „NEUER REKORD!“-Abzeichen, Belohnungen als Chips mit den Welle-1-Icons (Münzen, XP, Truhen, Kristalle, Schrott; leere Beträge ausgeblendet), Freischaltungen und Medaillen als Zusatzzeile. Die doppelte Belohnungszeile unter dem Spielfeld entfällt. |
| Datenfluss | `report()` erhält die Belohnungen jetzt als Daten statt nur als Text, die Chips sind also sprachunabhängig |

### Tests
Godot **892 PASS, 0 FAIL** (+5: Zifferngruppen, Chips je Belohnung, Chips je Runde neu, Rekord-Abzeichen, Auswahlmenüs ohne Überbreite; zwei bestehende Prüfungen um die Abdunklung ergänzt). Hinweis: Headless rendert Schrift schmaler, deshalb prüft der Breitentest die Ursache direkt und nicht die Pixelbreite.

## Paket 7 – Modusauswahl als Karten
- Tippen auf die Modusauswahl öffnet ein Kartenblatt (Arenen / Herausforderungen) mit Boss-Bild, Titel und Rekord statt einer Textliste.
- `region_picker` bleibt die einzige Datenquelle; Karten rufen `select()` + `_preview_region()` auf. Während eines Laufs öffnet sich das Blatt nicht.
- Tests: Blatt öffnet mit 10 Karten, Auswahl setzt den Modus und schließt das Blatt (894 PASS).

## Paket 8 – Dialoghöhen
- `_popup()` behandelt die angefragte Höhe als Obergrenze: Dialoge schrumpfen auf ihren Inhalt (Einstellungen, Tagesaufgaben, Talente, Herausforderungen). Inhalt in ScrollContainern wird mitgemessen, lange Listen bleiben groß. Der Shop behält mit seinen Reitern eine feste Höhe, damit beim Wechseln nichts springt.
- Test: Einstellungen < volle Höhe (895 PASS).

## Paket 9 – Materialien & Kettenreaktionen (V1.30, Teil 1)
- Objekte haben ein Material nach Bildtyp: explosiv (Sprengkisten, Fässer, Tanks), elektrisch (Batterien: Blitz in die 3 nächsten Ziele), schwer (Motoren, Container: +2 Masse), zerbrechlich (Splitterbonus).
- Von einem Materialeffekt zerstörte Objekte zählen als Kette; ab ×3 erscheint „KETTENREAKTION ×N", jedes Glied gibt 30×N Punkte. Beste Kette erscheint im Ergebnisbildschirm.
- Tests: Materialzuordnung, Explosionskette, Blitz trifft genau 3 Ziele (899 PASS).

## Paket 10 – Blitz-Herausforderungen (V1.30, Zufallsherausforderungen)
- Ab 20 s erscheint alle ~22 s eine kurze Zufallsaufgabe: 12 Objekte zerstören, Kette ×3, 4 Gegner besiegen oder 12 s ohne Schaden. Nicht während Bosskampf oder Survival.
- Erfolg: +400 Punkte, +20 Energie, +5 HP. Verpassen hat keine Strafe, nur Abklingzeit. Anzeige in der Auftragszeile mit Restzeit.
- Tests: Start, Belohnung, Abbruch bei Schaden (902 PASS).

## Paket 11 – Bossjagd (V1.30)
- Neuer Modus 10 „Bossjagd": alle fünf Bosse hintereinander, jeder erscheint nach 6 s. Keine Blitz-Aufgaben. Build und Ausbau laufen wie in der Expedition weiter, Extrahieren nach jedem Boss.
- Eigene Rekorde (`eater_hunt_best`, `eater_hunt_wins`, neue Standardwerte, keine Migration nötig). Belohnung wie normale Expedition, nicht wie Großexpedition, weil kürzer.
- Karte im Modusblatt unter Herausforderungen. Bild ist vorläufig der Magmatitan, eigenes Motiv kommt mit Grafikwelle 2.
- Tests: 907 PASS.

## Paket 12 – Hardcore & Albtraum (V1.30)
- Gefahrenstufen über Experte, pro Arena freigeschaltet: Hardcore nach Experten-Sieg, Albtraum nach Hardcore-Sieg.
- Hardcore: keine Wiederbelebung, Gegner/Boss ×1,25 HP, mehr Gegner, Belohnung ×1,6. Albtraum: ×1,6 HP, noch mehr Gegner, schnellere Bossangriffe, Belohnung ×2,0.
- Umschalter erscheint unter dem Experten-Schalter. Neue Karrierefelder `hardcore_wins`/`nightmare_wins`; alte Spielstände bekommen sie über `clean()` mit 0.
- Tests: Freischaltung, keine Wiederbelebung, alte Spielstände, Gegnerstärke (913 PASS).

## Paket 13 – Abenteuer mit Weltkarte (V1.30, ersetzt Expedition)
- Modus 3 heißt jetzt „Abenteuer": 4 Etappen auf einer verzweigten Karte (Startknoten, dann 3/3/2 Knoten). Nach jedem Boss wählt man einen erreichbaren Knoten: Kampf (+15 LP, +20 Tempo), Elite (härter, +1200, +10 Schaden), Rast (+50 LP), Schmiede (+16 Schaden), Schatz (+900, Energie).
- Jede Reihe hat mindestens Rast oder Schmiede; Regionen steigen mit der Etappe. Karte ist pro Seed deterministisch.
- Rekorde und Belohnungen nutzen weiter `eater_expedition_*` – alte Spielstände bleiben gültig.
- `stage()` ersetzt die Annahme „Region = Etappe" in Sieg/Weiter-Logik.
- Tests: Kartenregeln, Determinismus, Routenwahl, Ablehnung unerreichbarer Knoten, UI-Fluss (919 PASS).

## Paket 14 – Truhen-Garantie (V1.40, Pity-System)
- Truhen gibt es nur durchs Spielen. Nach 11 Truhen ohne Episch+ ist die 12. mindestens Episch; nach 39 ohne Legendär ist die 40. Legendär. Ein natürlicher Treffer setzt den jeweiligen Zähler zurück.
- Anzeige im Truhenbereich („Episch+ garantiert in spätestens N Truhen …") und Hinweis beim garantierten Fund.
- Neues Feld `hero.pity` [episch, legendär], von `clean()` begrenzt; alte Spielstände starten bei 0.
- Tests: Garantiepunkte, Rücksetzen, Bereinigung (923 PASS).

## Paket 15 – Bosskerne & Zerlegen (V1.40)
- Neues Material `hero.cores`: 1 Bosskern pro besiegtem Boss (alle Modi), +1 auf Experte, +1 je Gefahrenstufe (Hardcore +1, Albtraum +2). Anzeige im Ergebnis.
- Schmieden: Legendär braucht 3, Mythisch 6 Bosskerne zusätzlich. Kosten stehen auf der Schmiedekarte mit aktuellem Bestand.
- Zerlegen: nicht ausgerüstete Teile (bis Legendär) werden zu Schrott, Wert 4 × (Seltenheit+1) × Stufe. Knopf erscheint in der Schmiede, wenn die nächste Seltenheit schon im Besitz ist, damit man sich nicht den Schmiedeweg verbaut.
- Alte Spielstände: `cores` startet bei 0 (über `clean()`).
- Tests: 929 PASS (bestehende Schmiede-Tests um Bosskerne ergänzt).

## Paket 16 – Kits werden Helden: Stufe & Sterne (V1.40)
- Jedes der 7 Kits ist ein Held mit **Heldenstufe 1–20** (EP = Masse + 60 je Boss, max. 2000 pro Lauf; Schwelle 60·(L−1)·L) und **0–5 Sternen** (Kosten 5/12/25/40/60 Heldensplitter).
- Splitter nur durchs Spielen: +1 pro Lauf, +3 pro Sieg mit diesem Helden.
- Bonus: +0,5 Schaden und +0,8 Tempo je Stufe über 1, +2 Schaden und +3 Tempo je Stern. Gilt nicht in Täglich Endlos (gleiche Bedingungen für alle).
- Anzeige: Heldenkarte oben im Meisterschaftsdialog (Stufe, EP, Sterne, Bonus, „Stern aufwerten"); Kit-Auswahl zeigt „Lv N ★M".
- Alte Spielstände: einmalige Gutschrift aus bisherigen Läufen (80 EP je Lauf + 60 je Sieg; Splitter = Läufe + 2 × Siege).
- Tests: 939 PASS.

## Paket 17 – Heldenfähigkeiten (V1.40)
- Ab Heldenstufe 10 hat jeder Held eine eigene Fähigkeit: Standard „Zweiter Atem" (einmal pro Lauf +35 LP unter 25 LP), Späher „Schnellschritt" (Dash −30 % Abklingzeit), Bastion „Eisenhaut" (−15 % Schaden), Techniker „Übertakten" (Orbitklingen/Raketen +40 %), Sprengmeister „Sprengexperte" (explosive Objekte +40 % Radius/Schaden), Reaktor „Schnellimpuls" (Impuls −25 % Abklingzeit), Phantom „Phasensprung" (0,6 s kein Schaden nach Dash).
- Schutzfähigkeiten wirken einheitlich: Der Schaden eines Simulationsschritts wird am Ende des Schritts verrechnet (`_ability_guard`), egal aus welcher Quelle.
- Nicht in Täglich Endlos. Anzeige auf der Heldenkarte (gesperrt mit Vorschau, freigeschaltet in Gold).
- Tests: 945 PASS.

## Paket 18 – Ausrüstung wirkt in World Eater + Kernsockel (V1.40)
- **Fund:** Ausrüstung wirkte bisher nur im Classic-Modus. Jetzt auch in World Eater (`apply_gear`): Waffe +0,2 Schaden je Bonuspunkt, Panzerung −0,3 % Schaden je Punkt (max. 25 %), Amulett +1 % Münzen je Punkt (max. 60 %); Set-Boni zählen mit. Nicht in Täglich Endlos. Rüstungs- und Münzbonus (auch der Werkstatt-Münzbonus) sowie Fähigkeit bleiben über Abenteuer-/Expeditionsetappen erhalten.
- **Kernsockel** (Endspiel-Verbraucher): je Ausrüstungsplatz 50 Stufen; Kosten Stufe L: 4000·(L+1) Münzen, 30+15·L Schrott, 1+⌊L/4⌋ Bosskerne. Je 2 Stufen +1 Bonus auf den Platz (wirkt in Classic und World Eater). Karte oben in der Schmiede.
- Shop-Kopfzeile zeigt Bosskerne; Mythisch-Kostentext nennt die 6 Bosskerne.
- Alte Spielstände: `sockets` startet bei [0,0,0].
- Tests: 955 PASS.

## Paket 19 – 24 neue Karriere-Herausforderungen + Schrott-Abkürzung
- Karriere von 24 auf **48 Herausforderungen** (16 Seiten): Kettenreaktion ×4/×6/×8, Blitz 5/25/100, Bossjagd 1/5/20, Hardcore-Sieg, Albtraum-Sieg 1/5, Heldenstufe 10/20, 10 Heldensterne, 1/3/7 Helden auf 5 Sternen, Bosskerne 25/100/500, Sockel 10/50/150.
- Neue Karriere-Lebenszeitwerte `best_chain`, `blitz`, `cores_total` (in `Career.record` aus dem Laufergebnis). Alte Spielstände starten bei 0; die Abholmaske nutzt nun 48 Bits.
- Seitenanzahl und Zusammenfassung „x / 48" sind dynamisch.
- Schmiede: Bei < 120 Schrott erscheint „Wenig Schrott? Münzen gegen Schrott tauschen" und springt zum Materialtausch (Befund aus der Fortschritts-Simulation).
- Tests: 960 PASS.

## Paket 20 – 7-Tage-Login-Kalender
- Neues Modul `core/login_calendar.gd`: ein Abruf pro UTC-Tag; Belohnungen Tag 1–7: 2000 Münzen · 25 Schrott · 3 Kristalle · 1 Truhe · 2 Bosskerne · 5000 Münzen + 50 Schrott · 2 Truhen + 10 Kristalle + 3 Bosskerne; danach von vorn.
- **Fair:** Pausen setzen nichts zurück, es geht mit dem nächsten Kalendertag weiter. Keine Kaufoption.
- Dialog öffnet sich automatisch im Hauptmenü, wenn heute noch nichts abgeholt wurde (nicht im Headless-Test). Speichern schlägt fehl → keine Belohnung.
- Spielstand: neues Feld `login` mit Bereinigung; alte Spielstände starten bei Tag 1.
- Tests: 966 PASS.

## Paket 21 – Endlos-Mutatoren
- Ab Sektor 2 bekommt jeder Endlos-Sektor (auch Täglich Endlos, dort per Seed für alle gleich) einen Mutator: **Pulverfass** (40 % der Objekte werden explosiv), **Gewitterzellen** (40 % werden Batterien), **Giganten** (Gegner ×1,6 LP, ×1,25 Größe, +3 Masse), **Raserei** (30 % schnellere Gegnerwellen, +50 % Punkte pro Gegner).
- Meldung beim Sektorstart, dauerhaft in der Auftragszeile. Einzelarenen und erster Sektor ohne Mutator.
- Tests: 971 PASS.

## Paket 22 – Einmalige Tipps für neue Systeme
- Beim ersten Kontakt erklärt ein Tipp: Kettenreaktion, Blitz, Abenteuer-Routenwahl, Mutator, Gefahrenstufe (beim ersten Umschalten), aktive Heldenfähigkeit (Laufstart).
- Jeder Tipp erscheint genau einmal; Speicherung als Bitmaske `tips_seen` im Spielstand (bereinigt, alte Spielstände 0).
- Tests: 974 PASS.

## Paket 23 – Release-Vorbereitung Android
- Zentrale Version `core/build_info.gd` (1.0.0-beta.1, Code 10); Menü-Fußzeile und Einstellungen lesen daraus. Ein Test prüft, dass `export_presets.cfg` dieselbe Version hat.
- Ehrliche Werbe-Texte: Solange kein Werbeanbieter eingebunden ist (`Ads.provider_ready()` = false), heißt die Wiederbelebung „einmal pro Lauf" statt „Werbung", und „×2 Münzen" wird gar nicht angeboten.
- Neues Export-Preset „Android Release AAB" (Gradle, App Bundle); das Test-APK-Preset bleibt unverändert.
- Neuer Workflow `destroy-everything-release.yml`: nur manuell (plus Build-Probe bei Änderung der Datei auf dem Entwicklungs-Branch), Tests → Android-Build-Template → signiertes AAB als Artefakt. Signiert mit deinem Upload-Schlüssel aus den Secrets `DE_UPLOAD_KEYSTORE_BASE64`, `DE_UPLOAD_KEY_ALIAS`, `DE_UPLOAD_KEY_PASSWORD`; ohne Secrets mit Wegwerf-Schlüssel (nur zum Testen, nicht für Google Play). **Lädt nichts hoch, veröffentlicht nichts.**

## Paket 24 – Zwei neue Welt-Events (ohne neue Grafik)
- Events werden jetzt aus 4 statt 2 gewählt: Meteoritensturm, Goldrausch, **Energieschub** (10 s lang +50 % Schaden, danach exakt zurück) und **Kopfgeld** (10 s lang +120 Punkte pro besiegtem Gegner).
- HUD zeigt Name und Restzeit (DE/EN). 3 neue Tests.

## Paket 25 – Neue Boss-Angriffe (ohne neue Grafik)
- **Sturmangriff** (alle Bosse, Phase 3): Jeder dritte Angriff in der Schlussphase ist ein angekündigter Ansturm, 300 px lang. Er wird als roter Korridor mit Füllbalken und Zielkreis angezeigt. Ein Treffer kostet 34 LP; Ausweichen per Dash geht. Danach steht der Boss am Zielpunkt und ist 1,65 s angreifbar.
- **Verstärkung** (nur Hardcore/Nightmare, ab Phase 2): Jeder vierte Angriff ruft zwei zähere Begleiter. Auf normaler Gefahr gibt es das nie.
- Die bestehenden Signatur-Angriffe jedes Bosses bleiben unverändert und eröffnen weiterhin jede Phase. 3 neue Tests; Telegraph per Screenshot geprüft.

## Paket 26 – Balancing-Durchgang mit Bot
- `tools/balance_bot.gd` simuliert Läufe je Region und Gefahrenstufe; Ergebnisse in `docs/07_BALANCE.md`.
- Frost-Startfehler behoben (Spieler startete auf einem Schlot). Bosse 5× zäher (Kämpfe 10–15 s statt ~3 s). Experte/Hardcore/Albtraum erhöhen den erlittenen Schaden (+15/25/40 %). Boss-Jagd und Große Expedition steigern spätere Bosse. Texte angepasst. `tools/*` wird nicht mehr in Desktop/Android-Exporte gepackt. 3 neue Tests.

## Paket 27 – Store-Vorbereitung und ehrliche Funktionen
- **ONLINE aus dem Menü entfernt**, solange kein Server existiert (`BuildInfo.ONLINE_ENABLED = false`). Vorher führte ein großer Button auf einen Entwickler-Bildschirm mit Platzhalter-Server und Passwortfeld; im Android-Build fehlte zudem die Internet-Berechtigung. Der Online-Code bleibt unverändert und wird mit dem Server wieder eingeschaltet.
- **Vibration funktioniert jetzt auf Android:** Die VIBRATE-Berechtigung fehlte in beiden Android-Presets, dadurch vibrierte nie etwas. Zusätzlich neuer Schalter „Vibration" in den Einstellungen (Standard an, wird gespeichert; alte Spielstände bekommen „an").
- **Dialog-Fehler behoben:** Einstellungen (und potenziell andere Dialoge) öffneten sich viel zu hoch, der Schließen-Knopf lag außerhalb des Bildschirms. Ursache: umbrechende Texte melden vor dem ersten Layout eine riesige Mindesthöhe. Dialoge werden jetzt nach dem Layout erneut eingepasst. Alle 9 Menü-Dialoge per Screenshot geprüft.
- Neu: `docs/store/STORE_TEXTE.md` (DE/EN, Längen geprüft) und `docs/store/DATENSCHUTZ.md` (Entwurf + Antworten für das Play-Formular „Datensicherheit"). 4 neue Tests.

## Paket 28 – Automatisches Durchspielen und Endlos-Fix
- `tools/ui_soak.gd`: Ein Bot spielt jeden World-Eater-Modus durch die echten Bildschirme (Start, Upgrade-Karten, Wiederbelebung, Routenwahl, Ergebnis) und prüft, dass der Spielstand gültig bleibt. 33 Läufe ohne Fehler; eine Runde läuft jetzt bei jedem CI-Lauf mit.
- Endlos: Schlote/Stationen/Wahrzeichen skalieren mit der Karte, Schlote halten Abstand zum Start (vorher startete man in Sektor 5 auf einem Schlot). Endlos-Bosse regionsneutral. 2 neue Tests (prüfen alle 5 Regionen und 20 Endlos-Sektoren).
- Balance-Bot weicht Mörsern und Projektilen aus; Ergebnisse in `docs/07_BALANCE.md`.
- **Nachtrag Paket 28:** In Endlos ab Sektor 3 füllten Objekte alle 100 Plätze. Dadurch fehlten Gebäude/Wahrzeichen, und Gegner konnten erst spawnen, wenn Platz gefressen war. Jetzt höchstens 78 Objekte (größte normale Region), und auf größeren Endlos-Karten wachsen die Objekte mit der Karte statt auszudünnen. Test prüft 12 Sektoren.

## Paket 29 – Getrennte Classic-Kasse (Wirtschaft)
- **Problem (per Bot gemessen):** Classic ist eine Idle-/Prestige-Schleife mit exponentiell wachsenden Zahlen und brachte ~1 Mio. Münzen pro Minute – ohne ein einziges Upgrade. Dieselben Münzen kaufen Schrott (18 000 → 60), Werkstatt-Stufen und Schmiede. 10 Minuten Classic hätten den gesamten Ausrüstungs-Fortschritt (Schrott ist der gewollte Engpass) sofort erledigt. Außerdem löschte Classic-Prestige **alle** Münzen, auch die aus World Eater.
- **Lösung:** Classic hat eine eigene Kasse (`classic_coins`): Objekt-Belohnungen, Stufen-Bonus, Schwachpunkte und Drohnen (offline) fließen dorthin; Classic-Upgrades (Kraft/Drohne) werden davon bezahlt; Prestige setzt nur diese Kasse zurück.
- Classic belohnt den gemeinsamen Fortschritt weiter – begrenzt: Rundkurs-Abschlüsse und Zerstörungs-Meilensteine geben gemeinsame Münzen, Boss-Stufen Schrott/Kristalle, dazu Helden-XP und Pass-XP. Gemessen: 10 Minuten Classic = +5 000 gemeinsame Münzen statt +10 Mio.
- **Spielstände:** Alte Saves behalten ihre Münzen unverändert; die Classic-Kasse startet mit einer Kopie davon (niemand verliert Classic-Fortschritt). Test vorhanden.
- Nebenbei: Die Überschrift „COMBO" im Classic-HUD stand Buchstabe für Buchstabe untereinander – behoben.

## Paket 30 – Keine verlorenen Belohnungen beim Verlassen
Beim automatischen Durchspielen gefunden:
- **Sieg-Outro:** Nach einem Bosssieg läuft eine kurze Zeitlupe; der Lauf ist vorbei, die Belohnung aber noch nicht gebucht. MENÜ in diesem Moment verwarf den Sieg komplett. Jetzt wird der Lauf beim Verlassen erst abgeschlossen und ausgezahlt.
- **Zwischen zwei Arenen** (Expedition, Abenteuer, Endlos, Boss-Jagd) verwarf MENÜ die bisher gesammelte Beute ohne Nachfrage. Jetzt wird die Beute gesichert – genau wie mit dem „Beute sichern"-Knopf.
- **Upgrade-Karten / Wiederbelebung:** MENÜ beendete den Lauf sofort. Jetzt pausiert es wie im normalen Lauf.
- Ein zufällig fehlschlagender Test („manual charge": Schwachpunkt lag manchmal zufällig auf dem getesteten Feld) ist deterministisch gemacht. 3 neue Tests.
- Wirtschaft je Lauf (Bot, `tools/ui_soak.gd`): Region-Sieg ~10–12 k Münzen + 8 Schrott (~1 min); Abenteuer 30 k + 20; Große Expedition 50 k + 40; Survival 40 k + 30; Boss-Jagd 30 k + 20; Endlos ~13–16 k Münzen pro Minute, kein Schrott.

## Paket 31 – Destroyer Rush: Pause und Zurück-Taste
- Android-Zurück während eines Rush öffnete das Hauptmenü, während der Rush dahinter weiterlief (Timer lief ab, Bildschirme überlagert). Jetzt verlässt Zurück den Rush sauber.
- App im Hintergrund (Anruf, App-Wechsel) pausiert den 45-Sekunden-Timer; „WEITER" setzt genau dort fort.
- Prestige-Text sagt jetzt, dass nur Classic-Münzen zurückgesetzt werden. 3 neue Tests.

## Paket 32 – Erster Start (neuer Spieler, frisches Profil getestet)
- Der Login-Kalender sprang beim allerersten Start sofort über das Spiel. Jetzt erscheint er erst nach dem ersten World-Eater-Lauf und höchstens einmal pro Sitzung (vorher bei jeder Rückkehr ins Menü, solange nicht abgeholt).
- Auf Touch-Geräten heißt der Starthinweis „Ziehen zum Bewegen" statt „Ziehen / WASD".
- „+1 Bosskern" statt „+1 Bosskerne". 3 neue Tests. Ablauf neuer Spieler per Screenshots geprüft: Start → World Eater → erster Lauf → Ergebnis → Menü → Kalender.

## Paket 33 – Faire Belohnungen bei Niederlage
- Expeditionen, Abenteuer, Boss-Jagd, Survival: der Münz-/EP-Deckel wächst mit geschafften Arenen bzw. Bossen. Vorher zahlte ein Tod in Arena 1 das Dreifache eines Regionssiegs. Siege unverändert.
- Nachschub-Bildschirm zeigt den exakten Extraktionswert („Jetzt extrahieren: 26 000 Münzen"), gleiche Funktion wie die Auszahlung.
- Details und Zahlen: `07_BALANCE.md`.

## Paket 34 – Lesbarkeit auf Handys (Oberflächengröße)
- Das Layout ist auf 640 px Breite ausgelegt; auf einem 360-dp-Handy waren Texte nur ~8–12 dp groß.
- Neu: Einstellung **Oberflächengröße** (Automatisch / Normal / Groß). Automatisch = 1,2× auf Mobilgeräten mit kurzer Seite < 600 dp, sonst 1,0. Groß = 1,25×. Gespeichert als `ui_size` (alte Spielstände → Automatisch; ungültige Werte werden begrenzt).
- Die Arena zeigt weiterhin dieselbe Weltbreite (Zoom folgt), Spielbalance unverändert.
- Gefunden und behoben: der EXPERTE-Schalter (deutsch) brach nicht um und schob die World-Eater-Ansicht über den Bildschirmrand; lange Menübeschriftungen („DESTROYER PASS • 3") werden verkleinert statt abgeschnitten.
- Geprüft per Screenshots 360×780 (EN 1,0/1,2, DE 1,25). **Noch offen:** die automatische Erkennung (DPI unter Android) ist nicht auf einem echten Gerät getestet – in der Beta prüfen; notfalls stellt der Spieler „Groß" manuell ein.
- Neues Werkzeug `tools/layout_check.gd`: öffnet 19 Bildschirme (Menü, World Eater vor/während Run, Werkstatt, Shop, Held, Talente, Pass, Sammlung, Rekorde, Einstellungen, Missionen, Wochenaufgaben, Tagesaufgaben, Belohnungen, Meisterschaft, Karriere, Login, Rush) in EN/DE × Normal/Groß und meldet jedes sichtbare Element, das über den Fensterrand ragt. Braucht ein Display (xvfb); headless sind die Fenstermaße nicht echt und es findet nichts.
- Fund: Login-Kalender bei „Groß" 22 px zu breit (Kacheln 118 px) → Kacheln 100 px. Danach 0 Funde bei 360×780, 320×568 und 1280×720.
- Layout-Check erweitert (Nachschub-Bildschirm, Ergebniskarte, auch vertikale Überläufe). Funde auf 320×568 bei „Groß": Ergebniskarte fest 560 px breit → passt sich jetzt der Bildschirmbreite an; Rekorde-Dialog zu hoch → Text scrollt; deutscher World-Eater-Startbildschirm 16 px zu hoch → Mindesthöhe der Arena-Vorschau 200 → 170 (wächst sonst wie bisher). Danach 0 Funde bei 320×568, 360×780, 1280×720.
- Layout-Check deckt jetzt auch Classic, laufenden Boss-Rush und Tages-Rush ab (22 Bildschirme). Classic war bei „Groß" auf schmalen Handys 60 px zu breit: Upgrade-Knöpfe („KRAFT 1 • +1 SCHADEN") brachen nicht um, Werte-Kacheln hielten die Breite fest → Knöpfe umbrechen, Kacheln einzeilig mit Kürzung, schmale Schrift auf schmalen Bildschirmen. Danach 0 Funde bei 320×568, 360×780, 1280×720.
- Classic passt sich jetzt durch **Messen** an statt über Schwellenwerte: Stufe 0 (großzügig) → 1 (kompakt) → 2 (eng: 5 Spalten, flachere Reihen, kleinere Ränder) → 3 (zusätzlich ohne die informative „+N"-Zeile), jeweils nach einem Layout-Frame geprüft. Gefunden: auf 4:3-Tablets und Foldables ragte Classic schon bei Normalgröße 11–37 px über den unteren Rand (Navigationsleiste HELD/BEUTE/PASS/SHOP teilweise verdeckt).
- Arena-Vorschau im kompakten Modus mindestens 110 px (vorher 140), damit der Startbildschirm auch auf Tablets mit „Groß" passt.
- Layout-Check mit Selbsttest (ein absichtlich zu breites Element muss gefunden werden) und läuft jetzt **blockierend in CI** auf 320×568 unter xvfb. Lokal geprüft: 320×568, 360×780, 412×915, 640×900, 720×720, 768×1024, 884×1104, 900×900, 1280×720 → überall 0 Funde.

## Paket 35 – Lautstärke-Regler
- Eigene Audio-Busse „Music" und „SFX" (beim Start angelegt); Musik, World-Eater-Effekte und Classic-Treffer laufen über ihren Bus.
- Einstellungen: Regler **Musik-Lautstärke** (Standard 80) und **Effekt-Lautstärke** (Standard 100), 0 = stumm. Die bisherigen Schalter bleiben. Gespeichert als `music_volume`/`sound_volume`; alte Spielstände bekommen die Standardwerte, kaputte Werte werden begrenzt bzw. zurückgesetzt.
- Einstellungen scrollen jetzt auf niedrigen Bildschirmen (Querformat, „Groß"). Menü-Fußzeile folgt einem Sprachwechsel.
- Tests: 8 neue Prüfungen (Standardwerte, Migration, Busse, Stummschaltung, halbe Lautstärke, Buszuordnung). Echte Klangprüfung am Gerät steht aus (Server hat keine Audioausgabe).
- **Destroyer Rush hatte keine Töne und keine Vibration.** Jetzt: Treffer, Panzerung/Schild (Metall), Falle (Explosion), Sieg/Auswahl (Belohnung) auf dem SFX-Bus; kurze Vibration je nach Ereignis (12–80 ms). Folgt den Schaltern für Sound und Vibration. Test: „Rush hits play a sound on the SFX bus".
- Classic vibriert jetzt kurz beim Zerstören eines Blocks (10 ms) und beim Stufenabschluss (70 ms) – nie pro Tipp; aus, wenn Vibration oder Effekte abgeschaltet sind.

## Paket 36 – Spielstand-Sicherheit
- Bisher: Speichern über Temp-Datei + Umbenennen, Sicherungskopie, beim Laden Rückfall auf die Sicherung. Lücke: waren beide unlesbar, startete das Spiel neu und überschrieb die beschädigte Datei beim nächsten Speichern endgültig.
- Neu: eine unlesbare `progress.json` wird vor dem Überschreiben einmalig als `progress.corrupt.json` aufbewahrt (für Analyse/Rettung von Hand). Test: „An unreadable save is kept as progress.corrupt.json before it is replaced".
- Tests und UI-Soak räumen ihre Prüfdateien im Nutzerordner wieder auf.

## Paket 37 – Sprachprüfung
- `tools/layout_check.gd -- lang`: öffnet alle 22 Bildschirme auf Deutsch und meldet sichtbare Texte mit englischen Wörtern (Wörter, die in englischen Quelltexten, aber in keiner deutschen Übersetzung vorkommen; Eigennamen wie World Eater/Destroyer Rush ausgenommen).
- Funde und Korrekturen: Menüknopf „MISSIONS" → „MISSIONEN"; Schmiede-Knopf „Upgrade / scrap / coins" → „Verbessern / Schrott / Münzen"; „NEW BEST!" auf der Ergebniskarte blieb nach einem Sprachwechsel englisch → wird jetzt bei jeder Anzeige neu gesetzt. Danach 0 Funde.
- Layout-/Sprachprüfung deckt jetzt auch Shop-Unterseiten (Schmiede, Vorschau) und Held-Abschnitte (Truhen, Inventar) ab (26 Bildschirme). Funde: Shop-Vorschau auf Deutsch 749 px breit (Hinweisknopf zu freiwilligen Videos brach nicht um), Inventar auf Deutsch bei „Groß" 16 px zu breit (Knöpfe auf den Ausrüstungskarten) → Umbruch aktiviert. Danach 0 Funde (320×568, 360×780, 768×1024, 1280×720).
- **Fehler gefunden: Pausenmenü war für deutsche Spieler immer englisch** („PAUSED / RESUME / LEAVE RUN", Hinweis zum Verlassen, „NEW BEST!"). Ursache: die World-Eater-Ansicht baut diese Texte in `_ready`, die Sprache kommt aber erst mit `enter()`. Jetzt werden sie in `enter()` gesetzt. Tests: „Pause menu is German for German players", „Pause menu switches back to English".
- Prüfwerkzeug deckt jetzt zusätzlich Pausenmenü, Upgrade-Auswahl (längste Fusions-/Entwicklungstexte), Wiederbeleben-Angebot und die Routenwahl im Abenteuer ab (31 Zustände). Überall 0 Funde.
- Gegenrichtung `-- lang_en`: englische Bildschirme dürfen keine deutschen Wörter zeigen → 0 Funde; Gegenprobe (deutsche Bildschirme mit dieser Wortliste) liefert 253 Treffer, der Detektor funktioniert. Beide Sprachprüfungen laufen in CI.
- **Fehler gefunden in CI: Sprachwechsel Deutsch → Englisch ließ 4 Texte deutsch** (Zurück-Knopf in Destroyer Rush, Anmeldebonus-Hinweis und Schließen-Knopf, Premium-Vorschau-Schalter im Pass). Ursache: diese Texte wurden beim Aufbau einmal mit `tr()` übersetzt und danach nie neu gesetzt. Jetzt steht dort der Originaltext, die automatische Übersetzung folgt jedem Sprachwechsel. Lokal nachgestellt (DE → EN → DE ohne Zurücksetzen): überall 0 Funde. CI prüft die englische Seite absichtlich direkt nach der deutschen auf demselben Spielstand.
- Spielstand-Lesen nutzt `JSON.new().parse()`: ein beschädigter Spielstand erzeugt keine Engine-Fehlermeldung mehr im Log (die CI-Logprüfung schlug deswegen an), Verhalten sonst unverändert.

## Paket 38 – Doppeltipp- und Ausgabe-Sicherheit
- Neue Tests: jede Belohnung (Wochenmission, Wochenbonus, Anmeldebonus, Karriereziel, Kit-Meisterschaft, Pass-Stufe, Belohnungszentrale) zahlt bei einem zweiten Tipp nichts mehr aus. Geldbörse (Münzen, Kristalle, Schrott, Truhen, XP, Kerne, Pass-XP) bleibt beim zweiten Aufruf exakt gleich. Ergebnis: alle sicher, kein Fehler gefunden.
- Ausgabe-Fuzz: 3000 zufällige Käufe/Verbesserungen/Schmieden/Zerlegen/Truhen auf 30 zufälligen kleinen Geldbörsen, keine Währung wird je negativ (189 echte Ausgaben im Lauf).
- Werkstatt-Kauf nimmt den Kauf jetzt zurück, wenn das Speichern scheitert (wie alle anderen Käufe schon).

## Paket 39 – Play-Store-Anforderung Ziel-API 36
- Google Play verlangt für neue Apps seit 31.08.2026 Ziel-API 36 (Android 16). Godot 4.8 nutzt standardmäßig 36; jetzt fest im Export-Preset (`gradle_build/target_sdk="36"`, `min_sdk="24"`) und per Test abgesichert.
- CI installiert SDK 36 + Build-Tools 36.1.0 (vorher 35, Gradle hat 36 stillschweigend nachgeladen) und prüft am gebauten APK per `aapt2 dump badging`, dass `targetSdkVersion:'36'` drinsteht. Lauf 6a59dec: bestanden.

## Paket 40 – Fortschritt sichtbar: wofür ist Schrott?
- Held-Bildschirm zeigt jetzt den echten Effekt der Ausrüstung im World Eater („+X% Schaden • +Y% Schutz • +Z% Münzen", gleiche Rechnung wie im Lauf, per Test abgesichert) und eine Zeile: Schrott und Kristalle verbessern/schmieden Ausrüstung, Bosskerne verstärken Sockel.

## Paket 41 – Dungeon (neuer World-Eater-Modus)
- 5 Etagen, jede gefährlicher (Bedrohung 1,18 → 1,72), früher Elitegegner pro Etage. Nach jedem Etagenboss: eins von 3 Relikten wählen (Vampirzahn, Glaskanone, Schatzlinse, Flinke Stiefel, Wächterplatte, Überladung, Riesengürtel, Phönixfeder). Relikte halten den ganzen Lauf, keine Doppelten.
- Beute: zusätzlich 12 Schrott + 2 Kristalle pro Etage, beim Sieg +30/+4 (Schatzlinse +50 %). Aussteigen zwischen Etagen sichert Teilbeute. Rekorde: Punkte, tiefste Etage, Siege.
- Bot (3 Durchgänge): 2 von 3 Dungeons geschafft, 130–175 Schrott pro Komplettlauf. 21 neue Tests.

## Paket 42 – Wochenboss (offline, ehrlich benannt)
- Ein Riesenboss pro Woche (5-fache Bossleben, Arena wechselt wöchentlich), 120 s. Schaden schaltet 3 Stufen frei (20 %, 50 %, Sieg), jede Stufe einmal pro Woche: 4.000/8.000/12.000 Münzen, 15/30/50 Schrott, Kristalle, Bosskerne, Truhe. Ausrüstung zählt, Expertenmodus nicht.
- Kein „Weltboss": ein gemeinsamer Boss aller Spieler braucht den Server und echte Spieler (kein Vortäuschen). Kommt mit dem Server.
- Bot ohne Ausrüstung schafft 58–73 % → Stufen 1 und 2; der Sieg braucht verbesserte Ausrüstung. Gespeicherte Daten werden beim Laden bereinigt. 11 neue Tests.

## Paket 43 – Übersicht im Hauptmenü
- Neuer Knopf „NÄCHSTES ZIEL" unter SPIELEN: Belohnungen abholen → Truhen öffnen → Ausrüstung verbessern (wenn genug Schrott) → Wochenboss → Dungeon → Rekord. Tippen führt direkt hin.
- Menüknopf „MISSIONEN" entfernt: Tages-/Wochenmissionen, Karriere, Pass und Meisterschaft liegen gesammelt in „BELOHNUNGEN". World-Eater-Karte nennt die neuen Modi.

## Paket 44 – Schritt-für-Schritt-Freischaltung (gegen Überforderung)
- Rückmeldung: „sehr unübersichtlich, zerstreut, überfordert". Eigener Durchgang als Neuspieler (Screenshots) bestätigt: 13 Modi, 4 Minispiele, Pass, Sammlung, Rekorde, Talente usw. ab Minute 1 offen; Startbildschirm mit Kits, Experte, Werkstatt vor dem ersten Lauf; „Werkstatt & Shop" und „Werkstatt" waren zwei verschiedene Dinge.
- Neu `core/unlocks.gd`: Neuspieler sehen nur SPIELEN + „Nächstes Ziel" (Besiege den Eisenkoloss) + Einstellungen. Nach dem 1. Lauf: Held, Belohnungen, Werkstatt. 1. Sieg: Reaktorkomplex, Shop, Pass, Startkits. 2 Siege: Frachthafen, Überleben, Wochenboss, Minispiele, Sammlung, Rekorde. 3: Frostgießerei, Abenteuer, Endlos. 4: Magmaschmiede, Dungeon. 5: Bossjagd, Großexpedition.
- Gesperrte Modi im Modusmenü abgedunkelt mit „Frei nach X Siegen". Nach dem Lauf: „NEU: … freigeschaltet!". Nächstes Ziel zeigt nie einen gesperrten Modus, sondern „Noch ein Sieg schaltet … frei".
- Bestehende Spielstände verlieren nichts: alles, worin ein Spielstand schon Fortschritt hat (Classic-Stufe, Rekorde, Sammlung, Pass-EP, …), bleibt offen. Getestet.
- Aufgeräumt: Experten-Schalter erst sichtbar, wenn er nutzbar ist; Shop heißt nur noch „Shop"; aktiver Tab im Held-Fenster leuchtet (vorher grau und wirkte gesperrt). 1127 Tests, Layout/Sprache 0 Funde, UI-Soak 0 Probleme.

## Paket 45 – Große Fenster als ganze Seiten (Handy hochkant)
- Weniger Durcheinander: auf dem Handy hochkant öffnen Held, Shop, Belohnungen, Pass, Sammlung, Einstellungen usw. als ganze Seite mit gleichem Rahmen statt als unterschiedlich großes Fenster über dem Menü. „Schließen" sitzt immer an derselben Stelle unten (vorher war der Knopf im Shop teilweise abgeschnitten, weil die Engine Popups unterschiedlich zuschnitt; die Seite hält jetzt ihre Größe).
- Weniger Meldungen nach dem Lauf (neue Freischaltungen in einer Zeile), Anmelde-Hinweis erst nach 2 Siegen, Skin-Auswahl erst bei mehr als einem Skin.
- Auswahlknöpfe im Dungeon/Relikt-Bildschirm passen ihre Höhe an (Tablet 768×1024 lief vorher über).
- Geprüft: 1128 Tests grün; Layout + Sprache bei 320×568, 360×780, 768×1024, 1280×720: 0 Probleme; UI-Soak alle 13 Modi ohne Skriptfehler.

## Paket 46 – Missionen passen zum Hauptmodus
- Vorher zählte der World Eater nur für 2 von 6 Wochenmissionen (Objekte, World-Eater-Siege). „Level abschließen" und „Spezialangriffe" gingen nur in Classic, die erste Missionsseite hieß „Classic-Missionen".
- Jetzt: geschaffte Arenen zählen als Level, OVERDRIVE als Spezialangriff (täglich und wöchentlich, mit Obergrenze, negative Werte ignoriert). Texte: „Level oder Arenen schaffen", „Spezialangriff oder Overdrive"; Seite heißt „Spiel-Missionen".
- Wochenmissionen öffnen auf der Seite mit abholbarer Belohnung; Karriere öffnet auf der ersten abholbaren Seite, sonst auf „World Eater" statt „Classic".
- Bestehende Spielstände unverändert (nur neue Zähler kommen dazu). 1136 Tests grün, Layout/Sprache DE+EN 0 Funde, UI-Soak 13 Modi ohne Fehler.

## Paket 47 – Aufgeräumtes Menü, keine Popups, ruhiger Startbildschirm
- Rückmeldung „alles noch unübersichtlich". Eigener Durchlauf mit 5 Siegen: Hauptmenü hatte 14 Knöpfe (SPIELEN und World-Eater-Karte doppelt, 3 Minispiel-Karten, „Tagesaufgaben" neben „Belohnungen"); das Tageslogin-Fenster sprang von selbst auf; der Startbildschirm zeigte Lebens-/Energiebalken vor dem Lauf, Kit-Statistiken und Stationsdetails.
- Hauptmenü jetzt: SPIELEN, Nächstes Ziel, Belohnungen und 6 Kacheln (Held, Shop, Sammlung, Pass, Rekorde, Minispiele). Einstellungen = Zahnrad oben rechts. Classic, Destroyer Rush, Boss-Rush und deren Tagesaufgaben liegen gesammelt auf der Seite „Minispiele".
- Tageslogin öffnet sich nie mehr von selbst: offener Tag = „Nächstes Ziel: Tagesbonus abholen" + Zeile „Täglicher Login" in Belohnungen + zählt in der Belohnungszahl.
- World-Eater-Startbildschirm: Balken nur im Lauf, Kit-Box nur Beschreibung + „Kits x/7" (Freischaltbedingung nur bei gesperrtem Kit), keine Stationszeile vor dem Start.
- 1139 Tests grün; Layout + Sprache (DE/EN) bei 320×568, 360×780, 768×1024, 1280×720: 0 Probleme; UI-Soak 13 Modi ohne Fehler.

## Paket 48 – Fenster heben sich ab, Schließen ist sofort zu finden
- Rückmeldung: Fenster/Panels unübersichtlich, Schließen kaum zu finden, Tagesbelohnung hebt sich kaum ab.
- Alle Fenster: goldener Rahmen mit Schatten, abgedunkelter Hintergrund solange ein Fenster offen ist, großer roter ✕-Kreis oben rechts (im Code gezeichnet, kein Text im Bild), „Schließen" als kräftiger roter Knopf statt grau-blau.
- Täglicher Login: große Zeile „HEUTE: TAG x" mit Belohnung, heutiges Feld goldgelb gefüllt, erledigte Tage grün mit ✓, kommende Tage gedämpft.
- 1142 Tests grün; Layout + Sprache (DE/EN) 4 Größen 0 Probleme; UI-Soak 13 Modi ohne Fehler.

## Paket 49 – Inhalte sichtbar, fehlende Zeichen, Shop/Schmiede erklärt, Boss-Rush raus
- Rückmeldung mit Handy-Screenshots: „Wo sind Dungeons?", Boss-Rush langweilig, alles schwach angezeigt, Kästchen statt Zeichen.
- 16 Zeichen (▶ → ⛶ ✓ ★ 🔒 …) fehlten in beiden Spielschriften und erschienen im Browser/Handy als leere Kästchen. Ersetzt durch Zeichen der Schrift bzw. gezeichnete Symbole (Vollbild, Schließen). Neuer Test prüft jede Textzeile im Code gegen beide Schriften.
- SPIELEN zeigt (ab dem ersten Sieg) sofort alle Modi als Bildkarten: Arenen, Wochenboss, Dungeon, Endlos, Täglich Endlos, Bossjagd, Überleben, Abenteuer, Großexpedition. Neuspieler starten weiterhin direkt im Schrottplatz.
- Boss-Rush von der Minispiele-Seite genommen (Spielstand bleibt). Die Wochenmission dafür zählt jetzt Bossjagd- und Dungeon-Siege.
- Belohnungen: Zeilen mit Abholbarem leuchten mit Anzahl, leere Zeilen gedämpft. Menükacheln farbig statt einheitlich grau.
- Shop: Materialangebote als Karten (Bild, „+10 SCHROTT", Preis, Knopf „KAUFEN" oder „Noch X Münzen"). Schmiede/Sockel: Knöpfe nennen den Grund („Zuerst Normal besitzen", „Fehlt: …"), Kosten ohne Nullwerte.
- Ranglisten, Gilden, echter Weltboss: brauchen den Server (Code und Tests vorhanden, Betrieb kostenpflichtig, Freigabe offen). Offline wird nichts davon vorgetäuscht.
- 1151 Tests grün; Layout + Sprache (DE/EN) 4 Größen 0 Probleme; UI-Soak 13 Modi ohne Fehler.

## Paket 50 – Rekorde als Karten, Held-Slots lesbar, Rush-Vorschau
- Rekorde/Karriere: statt Textwand vier Karten (World Eater, Modi, Startkits, Minispiele) mit Bezeichnung links und Wert rechts. Arena-Seiten unverändert.
- Held: Ausrüstungsfelder breiter und Umbruch nur zwischen Wörtern (auf dem Handy stand vorher „Legend / är … schade / n").
- Destroyer Rush: vor dem Start zeigt das Feld Beispielziele mit grünem Ring und eine Falle mit rotem Ring statt neun leerer Kästen.
- 1153 Tests grün; Layout + Sprache (DE/EN) 4 Größen 0 Probleme; UI-Soak 13 Modi ohne Fehler.

## Paket 51 – Ergebniskarte sagt warum und was als Nächstes
- Nach dem Lauf standen oben noch Auftrag, Blitz und Tresor des beendeten Laufs. Jetzt: Rekord und Siege.
- Ergebniskarte mit Grund + Tipp: zerstört (Sprint ausweichen, Reparaturen), Zeit ab ohne Boss (Auftrag ruft ihn früher), Zeit ab mit Boss (Rest-% + Ausrüstung verbessern), Wochenboss (Schaden zählt für Stufen), Sieg (Experte/andere Arena/Dungeon).
- 1155 Tests grün; Layout + Sprache (DE/EN) 4 Größen 0 Probleme; UI-Soak 13 Modi ohne Fehler.

## Paket 52 – Neuer Modus „Verteidigung" (Tower Defense)
- Reaktorkern in der Kartenmitte, 4 Bauplätze rundherum. 5 Wellen aus allen Richtungen laufen auf den Kern zu; die letzte Welle bringt 5 schwere Brecher.
- Besiegte Gegner geben Teile (1, schwere 2, Brecher 4). Auf einem Bauplatz stehen baut bzw. verbessert ein Geschütz (5 / 8 / 12 Teile, Stufe 1–3, größere Reichweite und mehr Schaden). Geschütze schießen automatisch.
- Gegner am Kern beschädigen ihn und geben nichts. Sieg: alle 5 Wellen besiegt, Kern steht. Niederlage: Kern zerstört oder Spieler zerstört (keine Wiederbelebung).
- HUD: Welle x/5, Kern %, Teile, verbleibende Gegner, Bau-/Upgrade-Kosten auf dem Feld; Pfeil zeigt auf den nächsten bezahlbaren Bauplatz.
- Balance per Bot geprüft (6 Seeds): stillstehen verliert meist, nur kämpfen ohne Geschütze verliert meist, mit Geschützen 6/6 gewonnen.
- Belohnung wie Überleben, gestaffelt nach gehaltenen Wellen; zählt als Sieg für Freischaltungen. Frei nach 2 Siegen, erste Karte unter „Herausforderungen".
- Speicherstand: neue Felder defense_best / defense_wins / defense_wave_best mit Standardwert 0; alte Spielstände laden unverändert (getestet).
- Nebenbei: Vorschau-Kopfzeile pro Modus (vorher stand bei Überleben/Dungeon usw. „90 Sekunden • Arena-Boss"); „NEU FREIGESCHALTET" zeigt höchstens 3 Namen + „+N weitere" (Ergebniskarte lief auf dem Tablet über).
- 1170 Tests grün; Layout + Sprache (DE/EN) 4 Größen 0 Probleme; UI-Soak 14 Modi ohne Fehler (Verteidigung im echten Bildschirm gewonnen).

## Paket 53 – Event der Woche (offline, ehrlich)
- Wechselt jede Kalenderwoche (gleiche Wochenzählung wie die Wochenmissionen), 4 Events im Kreis: Schrottfest (600 Objekte, Schrottplatz doppelt), Turmwoche (250 Gegner, Verteidigung doppelt), Bosswoche (8 Bosse, Bossjagd doppelt), Elitewoche (12 Elitegegner, Dungeon doppelt).
- Gezählt werden nur echte, abgerechnete World-Eater-Läufe. Der Doppel-Modus zählt erst doppelt, wenn er freigeschaltet ist.
- 3 Stufen (34 % / 67 % / 100 %): Münzen, Kristalle, Schrott, letzte Stufe +1 Truhe. Jede Stufe einmal, nichts kostenpflichtig, nichts zufällig.
- Menü: Event-Banner unter „Nächstes Ziel" (ab dem ersten Lauf), leuchtet orange, wenn etwas abholbar ist; zählt in den Belohnungen mit und wird zum nächsten Ziel. Event-Fenster mit Fortschrittsbalken, 3 Stufenkarten und „SPIELE <Modus>".
- Ergebnis eines Laufs zeigt „Event <Name>: +N".
- Speicherstand: neues Feld event {week, progress, claimed} mit Bereinigung (Grenzen, keine abgeholte Stufe ohne Fortschritt); alte Spielstände laden mit leerem Event; Uhr zurückgestellt spult nichts zurück.
- Ergebniskarte auf kleinen Handys: wenn die Arena zu niedrig ist, erst Bannerbild verkleinern, dann ausblenden, dann den Tipp ausblenden – Belohnungs-, Event- und Freischaltzeilen werden nie abgeschnitten (vorher bei 320x568 abgeschnitten).
- Fortschrittsbalken im Event-Fenster goldorange statt grau.
- 1189 Tests grün; Layout + Sprache (DE/EN) 4 Größen 0 Probleme; UI-Soak 14 Modi ohne Fehler.

## Paket 54 – Verteidigung: zwei Geschütztypen
- Bauplätze oben links/unten rechts: KANONE (ein starker Treffer). Oben rechts/unten links: TESLA (Blitzbogen trifft bis zu 3 Gegner mit 55 % Schaden, etwas kürzere Reichweite). Beschriftung und Farbe auf dem Feld, HUD nennt den Typ beim Bauen.
- Tests: Tesla trifft 3 mit reduziertem Schaden, Kanone 1 mit vollem Schaden; Builder-Bot gewinnt weiterhin alle 5 Wellen.
- 1192 Tests grün; Layout + Sprache (DE/EN) 4 Größen 0 Probleme; UI-Soak 14 Modi ohne Fehler.

## Paket 55 – Persönliche Bestenliste (offline, ehrlich)
- Neue Karte „DEINE BESTEN LÄUFE" in Rekorde: die eigenen 10 besten World-Eater-Läufe aller Modi (Modus + Punkte). Nur echte eigene Läufe, keine fremden oder erfundenen Spieler.
- Ergebnis zeigt „Deine besten Läufe: Platz N!" bei Platz 1–3.
- Speicherstand: neues Feld top_runs (max. 10, bereinigt, alte Stände laden mit leerer Liste).
- Globale Ranglisten mit anderen Spielern weiterhin nur mit Server.
- 1197 Tests grün; Layout + Sprache (DE/EN) 4 Größen 0 Probleme; UI-Soak 14 Modi ohne Fehler.

## Paket 56 – Endlose Verteidigung
- Neuer Modus (Index 14) direkt neben Verteidigung: Wellen ohne Ende, jede stärker, Brecher jede 5. Welle (5, 7, 9 …), Einheiten pro Welle gedeckelt. Läuft bis der Kern fällt, max. 10 Minuten (dann Sieg).
- Frei nach dem ersten Verteidigungs-Sieg (Karte sagt „Gewinne einmal Verteidigung"). Rekord „beste Welle" in Modusvorschau und Rekorden; zählt nicht als Verteidigungs-Sieg.
- Belohnung nach gehaltenen Wellen (voll ab Welle 10). Speicherstand: neues Feld defense_endless_best (0–1000), alte Stände laden unverändert.
- Ab Welle 6 zusätzlich ×1,15 Gegnerstärke pro Welle: der Soak-Bot hielt vorher volle 10 Minuten, jetzt fällt der Kern (Bot-Läufe enden zwischen Welle 5 und 11, Soak bei Welle ~18 nach 447 s).
- 1203 Tests grün; Layout + Sprache (DE/EN) 4 Größen 0 Probleme; UI-Soak 15 Modi ohne Fehler.

## Paket 57 – Lokales Duell (2 Spieler, ein Gerät)
- Echter Mehrspieler ohne Server: Modus „Duell" (Index 15, frei nach dem ersten Sieg). Spieler 1 spielt, danach Spieler 2 dieselbe Arena mit demselben Startwert; mehr Punkte gewinnen. Arena zufällig aus den freigeschalteten Arenen.
- Übergabe-Karte: „SPIELER 1: N PUNKTE", Knopf „SPIELER 2: STARTEN", Hinweis „Gib das Gerät an Spieler 2"; danach Sieger/Unentschieden mit beiden Punktzahlen und „NEUES DUELL". Während des Laufs zeigt das HUD „SPIELER x".
- Belohnungen wie bei normalen Läufen (an diesen Spielstand). Duell-Läufe gehen nicht in die persönliche Bestenliste. Kein Online, keine fremden Daten.
- Fairness: Beide Spieler bekommen Kit-/Karriere- und Ausrüstungsstand vom Duellbeginn (vorher stieg nach Spieler 1 die Kit-Stufe, Spieler 2 spielte stärker). Übergabe-Hinweis und Punktevergleich bleiben auch auf 320x568 sichtbar (statt „Neuer Rekord").
- 1210 Tests grün; Layout + Sprache (DE/EN) 4 Größen 0 Probleme; UI-Soak 16 Modi ohne Fehler.

## Paket 58 – Mehr Wucht: Laser, Treffer, Anzeigen
- Rückmeldung: mehr Effekte, krasser Laser, Anzeigen spürbarer.
- Laser/Plasma-Schüsse, Boss-Strahlen und Ketten: dreilagig (weicher Glow, farbiger Körper, weißer Kern), flackernd, leuchtender Einschlag und Mündungslicht. Kettenblitze zucken jedes Bild neu. Geschütze der Verteidigung schießen orange.
- Schadenszahlen: springen groß auf und schweben hoch, größer und heißer (gelb → orange → rot) je mehr Schaden, ab 90 mit „!".
- Zerstörung: weißer Blitz und sich ausbreitende Schockwelle.
- Overdrive: zwei gegenläufige Energieringe um den Mech, Bildschirmrand pulsiert cyan.
- Wenig Leben (< 30): roter Rand schlägt wie ein Herz, schneller je weniger LP.
- Combo-Zähler poppt bei jedem Kill, wächst mit der Combo, Farbe weiß → gold → rot.
- Punktzahl macht bei großen Sprüngen einen kurzen Punch. Belohnungs-Chips auf der Ergebniskarte poppen nacheinander auf.
- „Weniger Effekte" in den Einstellungen schaltet Glow, Flackern, Pop und Puls weiterhin ab.
- 1210 Tests grün; Layout + Sprache (DE/EN) 4 Größen 0 Probleme; UI-Soak 16 Modi ohne Fehler.

## Paket 59 – Spürbare Balken, Upgrade-Karten, automatische Effektstufe
- LP-Balken blitzt rot und die LP-Zahl färbt sich bei jedem Treffer; Boss-Balken blitzt bei jedem Schadensbrocken auf.
- Upgrade-Karten springen nacheinander mit leichtem Überschwingen ein.
- Messung (gleicher schwerer Kampf, Software-Grafik): vorher 15,7 ms/Bild, mit neuen Effekten 18,5 ms, nach Optimierung (Glow ohne Kantenglättung) 17,3 ms. Neue automatische Effektstufe: bleibt ein Gerät unter ~33 FPS, schalten sich Glow/Flackern/Pop/Overdrive-Ringe ab, ab ~48 FPS wieder an (getestet).
- 1211 Tests grün; Layout + Sprache (DE/EN) 4 Größen 0 Probleme; UI-Soak 16 Modi ohne Fehler.

## Paket 60 – Boss-Momente
- Boss-Ankunft: rote Warnstreifen oben/unten laufen durch, roter Puls über dem Bild, große „WARNUNG"-Schrift, Wackeln und Vibration.
- Boss-Tod: weißer Blitz, vier farbige Druckwellen-Ringe und Splitterstrahlen an der Stelle, wo der Boss fällt, kurzer Hitstop, starkes Wackeln (danach wie bisher Zeitlupe).
- „Weniger Effekte" schaltet alles ab; die automatische Effektstufe reduziert auf zwei Ringe ohne Splitter.
- 1213 Tests grün (2 neu); Layout + Sprache (DE/EN) 4 Größen 0 Probleme; UI-Soak 16 Modi ohne Fehler.

## Paket 61 – Combo-Meilensteine, Evolutions-Druckwelle
- Bei Combo x10/x25/x50/x100 springt groß „x10 RASEREI", „x25 UNAUFHALTSAM", „x50 VERWÜSTUNG", „x100 WELTENFRESSER" ein (jeweils einmal pro Combo, mit Wackeln und Vibration); die Schrift passt sich der Bildschirmbreite an.
- Evolution (MK-Stufe): türkis-goldene Druckwelle um den Mech.
- „Weniger Effekte" schaltet Wackeln und Druckwelle ab; die Ansage bleibt ohne Pop.
- 1214 Tests grün (1 neu); Layout + Sprache (DE/EN) 4 Größen 0 Probleme; UI-Soak 16 Modi ohne Fehler.

## Paket 62 – Musik und Soundeffekte überarbeitet
- Musik neu erzeugt (siehe Tabelle oben): längere Loops mit Aufbau, Drop, Pause, Snare-Wirbel/Tom-Fill und Riser vor dem Wiedereinstieg, Crash am Drop, eigene Melodie pro Track, Echo, Stereo-Breite, pumpender Bass/Pad.
- Soundeffekte neu geschichtet (Ton-Sweep + gefiltertes Rauschen + Sub-Bass, weich begrenzt): eigener Laser, Kill-Crunch, Tesla-Knistern, Turm-Schuss, tieferer Explosions-Bums. Neue Moment-Sounds: Boss-Sirene, Boss-Tod-Explosion, Combo-Fanfare, Evolutions-Riser, Wellen-Horn in der Verteidigung. Momente werden nie durch andere Geräusche verschluckt; laute Ereignisse haben Vorrang vor Laserschüssen; Laser leiser abgemischt.
- Nur technisch geprüft (Pegel, Naht, Unterscheidbarkeit), nicht probegehört: keine Audioausgabe in dieser Umgebung.
- 1217 Tests grün (3 neu); Layout + Sprache (DE/EN) 4 Größen 0 Probleme; UI-Soak 16 Modi ohne Fehler.

## Paket 63 – Ruhigeres Menü, Tutorial-Karte, sichtbare Minispiele
- Hauptmenü: nur SPIELEN ist grün, abholbare Dinge (Belohnungen, fertiges Event) sind gold, alles andere hat dieselbe dunkle Farbe; die Farbe steckt nur noch im Symbol.
- Minispiele-Knopf erscheint schon nach dem ersten Lauf, gesperrt mit „MINISPIELE • AB 2 SIEGEN".
- Erster Lauf: große Tutorial-Karte oben links („TUTORIAL 2/5", Fortschrittspunkte, großer Text) und ein grüner Pfeil, der auf den Knopf zeigt, den man jetzt drücken soll (Sprint, Impuls, Overdrive).
- 1219 Tests grün (2 neu); Layout + Sprache (DE/EN) 4 Größen 0 Probleme; UI-Soak 16 Modi ohne Fehler.

## Paket 64 – NEU-Markierung, Hilfe-Seite, Bedienklänge
- Neu freigeschaltete Bereiche (Held, Shop, Sammlung, Pass, Rekorde, Minispiele) tragen „NEU •" bis zum ersten Öffnen; nur der Bereich, den „Nächstes Ziel" gerade erklärt („NEU • Shop: Münzen und Kristalle gegen Verbesserungen tauschen."), ist gold. Tippen auf die Zeile öffnet ihn. Keine Popups.
- Speicherstand: neues Feld `unlocks_seen` (Liste bekannter Bereichsnamen, beim Laden bereinigt). Alte Spielstände übernehmen alle bereits offenen Bereiche als gesehen, damit nach dem Update keine NEU-Wand erscheint (getestet).
- „?"-Knopf oben im Menü: Hilfe-Seite mit je einem Satz pro sichtbarem Bereich.
- Bedienklänge: leiser Klick auf allen Menüknöpfen, Münzklimpern beim Abholen (nur nach erfolgreichem Speichern), Truhen-Klang, kurze Fanfare bei neuen Modi im Ergebnis.
- 1225 Tests grün (6 neu); Layout + Sprache (DE/EN) 4 Größen 0 Probleme; UI-Soak 16 Modi ohne Fehler.

## Paket 65 – Einheitliche Farben in den Fenstern
- Gleiche Regeln wie im Hauptmenü auch in Held, Belohnungen, Shop, Talenten, Missionen, Pass, Meisterschaft: Navigation neutral, Gold nur bei Abholbarem (Talentpunkte, Truhen, offene Belohnungen), Grün nur für ausführbare Hauptaktionen (Rang kaufen, Stern aufwerten).
- Held: doppelte Kurzwahl „Inventar/Beute" unter dem Profil entfernt (dieselben Tabs stehen oben); „Beute n" erscheint nur noch, wenn Truhen warten.
- 1225 Tests grün; Layout + Sprache (DE/EN) 4 Größen 0 Probleme; UI-Soak 16 Modi ohne Fehler.

## Paket 66 – Einladender: Bilder im Menü und auf den Seiten
- Hauptmenü: großer animierter Bildstreifen (eigener Mech feuert seinen Laser auf einen Boss, Glühen, Funken). Er wechselt alle 4 s zwischen den Bossen, die schon freigeschaltet sind; mit „Weniger Effekte" steht er still. Nur aus vorhandenen Sprites gezeichnet, kein Text im Bild.
- SPIELEN-Knopf mit Mech-Bild, Menükacheln mit größeren Symbolen (46 statt 36).
- Belohnungsseite: Symbole für Login, Tages-/Wochenmissionen, Karriere, Pass, Meisterschaft und eine große Truhe im sonst leeren unteren Bereich; Wochenmissionen und Pass im Shop mit Symbol.
- 1227 Tests grün (2 neu); Layout + Sprache (DE/EN) 4 Größen 0 Probleme (Truhe nimmt nur freien Platz, verschwindet im flachen Querformat); UI-Soak 16 Modi ohne Fehler.

## Paket 67 – Ergebniskarte mit Bildern
- Nach einem Boss-Sieg zeigt die Karte den besiegten Boss (Overlord, Arena-Boss) statt des allgemeinen Banners.
- Neu freigeschaltete Modi erscheinen als kleine Bildkarten mit Namen (bis 4, dann „+n"); nur Menübereiche stehen noch als Textzeile („Minispiele" statt der langen Aufzählung). Freischalt-Fanfare spielt dabei.
- Fehler behoben: Die Karte hat ihren Platzbedarf überschätzt (ausgeblendete Textzeilen melden eine veraltete Höhe von über 1000 px, der Belohnungs-Fließcontainer eine Zeile pro Chip), dadurch verschwand das Bild selbst auf großen Bildschirmen und es entstand eine Lücke. Jetzt wird die Höhe aus Schrift und Breite berechnet, die Chips stehen in einem Raster (max. 3 Spalten), und eine zweite Messung nach 0,12 s holt ausgeblendete Teile zurück. Auf 320×568 rücken zuerst Bild, Begründung, Textzeilen und zuletzt das Rekord-Abzeichen weg, nichts wird abgeschnitten.
- 1229 Tests grün (2 neu); Layout + Sprache (DE/EN) 4 Größen 0 Probleme; UI-Soak 16 Modi ohne Fehler.

## Paket 68 – Arena-Stufen mit 1–3 Sternen
- Jede der 5 Arenen hat 10 Stufen. Über der Karte: „« STUFE 3/10 • Gegner +36% ☆☆☆ »" (Sterne gezeichnet, kein Schrift-Symbol). Mit « » lässt sich jede bereits offene Stufe wählen; vorgewählt ist die neueste.
- Jede Stufe macht die Gegner um 18 % stärker und gibt 12 % mehr Münzen (nur Arena-Läufe, nicht Expedition/Endlos).
- Sterne: 1 = Sieg, 2 = Sieg + Auftrag erfüllt, 3 = zusätzlich mindestens 50 % LP übrig. Ein Sieg öffnet die nächste Stufe; die beste Wertung wird behalten.
- Ergebnis: große Sterne springen nacheinander auf, darunter grün „STUFE 4 »" und neutral „STUFE 3 NOCHMAL" statt nur „Noch einmal".
- Speicherstand: neues Feld `arena_levels` (pro Arena offene Stufe + Sternliste), beim Laden bereinigt; alte Spielstände beginnen bei Stufe 1, nichts geht verloren.
- 1237 Tests grün (8 neu).

## Paket 69 – Klassischer Tower Defense (Weg + Bauplätze)
- Eigener Bildschirm, erreichbar über Minispiele („TOWER DEFENSE • 3 KARTEN • 15 WELLEN • ENDLOS") und direkt aus dem World-Eater-Modus Verteidigung („KLASSISCHER TOWER DEFENSE »", an der Stelle der Stufenzeile). Die bisherige freie Verteidigung bleibt unverändert.
- Gegner laufen eine feste Straße zum Kern; Pfeile auf der Straße zeigen die Laufrichtung. 12 Bauplätze pro Karte, Tippen öffnet die Turmwahl:
  - Kanone (Flächenschaden), Tesla (Blitz springt auf 3+ Gegner), Frost (verlangsamt alles in Reichweite), Laser (lange Reichweite, heizt sich am selben Ziel bis zum 3-fachen Schaden auf).
  - Je 3 Stufen, Verkaufen gibt 70 % zurück.
- Gegner: Läufer, Soldat, Panzer (Panzerung), Schwarm, Boss in Welle 5/10/15 (kostet 5 Leben). Besiegte Gegner bringen Geld, jede geschaffte Welle einen Bonus; die nächste Welle früher zu rufen gibt Zusatzgeld. Tempo 1x/2x/3x.
- 3 Karten (Schrottplatz, Reaktor, Hafen; jede schwerer), die nächste öffnet nach einem Sieg. Sterne: 1 = Sieg, 2 = mindestens 10 Leben übrig, 3 = höchstens 2 Leben verloren. Nach einem Sieg ist ENDLOS auf dieser Karte offen (Rekord je Karte).
- Effekte: Granaten mit Explosion, zuckende Blitzketten, Frostringe, glühende Laserstrahlen, „+Geld"-Zahlen, Welle/Boss-Banner, Bildschirmwackeln und roter Blitz bei Treffern am Kern; mit „Weniger Effekte" ruhiger.
- Belohnung nur aus dem Spiel: Sieg 2500/4000/5500 Münzen + 800 je neuem Stern + 120 XP; Niederlage oder Abbruch zahlt nur die geschafften Wellen. Kein Kauf, keine Werbung.
- Speicherstand: neues Feld `tower_defense` (offene Karten, Sterne, Endlos-Rekorde, Siege), beim Laden bereinigt.
- Balance per Simulation geprüft: ohne Türme verloren in Welle 3; ein solider Aufbau gewinnt Karte 1 mit 3 Sternen, Karte 3 nur knapp.
- 1258 Tests grün (21 neu); Layout + Sprache (DE/EN) 4 Größen 0 Probleme, die drei Tower-Defense-Seiten sind jetzt Teil der Layoutprüfung; UI-Soak 16 Modi ohne Fehler.

## Paket 70 – Tower Defense: Luftschlag und Wellenvorschau
- Eigene Fähigkeit „LUFTSCHLAG" links neben dem Wellenknopf: ab Welle 1 nach 8 s bereit (Knopf wird gold), dann alle 30 s. Antippen → „TIPPE AUF DIE STRASSE", die Straße leuchtet; der nächste Tipp aufs Feld wirft eine Granate von oben: großer Explosionsring, Schockwelle, Brandfleck, Bildschirmwackeln. Schaden in der Mitte voll, am Rand halb, wächst mit der Welle. Kostenlos, kein Kauf.
- Zwischen den Wellen zeigt ein Streifen oben „NÄCHSTE WELLE" mit Gegnerbildern und Anzahl (Boss rot), damit man passend bauen kann.
- Tests: 1262 grün (4 neu).

## Paket 71 – Tower Defense: drei neue Welten (6 Karten)
- Neu: Frostwerk (Eis: Gegner rutschen 15 % schneller), Magmaschmiede (Magma: Gegner +3 Panzerung, Kanonen/Laser helfen), Neon-Stadt (zwei Eingänge links und rechts, die Straßen treffen sich zur Mitte und führen gemeinsam zum Kern).
- Jede Welt hat eigenen Boden, eigene Straßenfarbe mit Leuchtkante (Eis-Schimmer, Lava, Neon), eigene Deko und einen eigenen Boss (Frostwächter, Magmatitan, Overlord). Neuer Boden `art/arena_v070/neon_floor.svg` (gekachelte Leiterbahnen, kein Text).
- Kartenwahl: 2 Spalten mit Sternen unter jeder Karte, Vorschau mit beiden Straßen und eine Zeile, was die Welt besonders macht (plus Endlos-Rekord).
- Technik: Karten können zwei Straßen haben; Gegner wechseln den Eingang, Bosse nehmen die erste Straße; „vorderster Gegner" wird entlang der eigenen Straße gemessen. Alte Spielstände (3 Karten) werden beim Laden auf 6 aufgefüllt.
- Balance per Simulation: Welt 4–6 sind mit einfachen Bauplänen knapp zu schaffen (meist 1–2 Sterne), ohne Türme in Welle 3 verloren.
- 1264 Tests grün (2 neu); Bauplätze müssen jetzt auch in Turmreichweite zur Straße liegen. Kartenvorschau passt sich der Höhe an (Querformat mit großer Schrift); Layout + Sprache 4 Größen 0 Probleme, UI-Soak 16 Modi ohne Fehler.

## Paket 72 – Neue World-Eater-Welt: Neon-Stadt (auch im Endlos-Lauf)
- Sechste Arena „Neon-Stadt" (Modusliste Index 16, Arenengruppe im Modusblatt, Lauf-Region 5). Öffnet nach 5 Siegen; NEU-Hinweis und Freischalt-Bildkarte wie bei den anderen Arenen.
- Eigene Karte (2400×1700) mit Leuchtalleen, Neon-Deko und 9 Neon-Türmen als Landmarken. Gefahr: 5 Lasergitter, die im Takt an- und ausgehen (aus: dunkle Pfosten, Warnung: blinkender Rahmen, an: zitternde Kreuzstrahlen, 13 Schaden). 3 Reparaturzellen, 3 Stationen „GITTER-HACK" (Gitter 16 s aus, +4 Schaden, +30 Energie).
- Boss „Glitch-Tyrann" (eigene Vektorgrafik, kein Text): Phase 1 Laserstrahl, Phase 2 Kreuzstrahlen im Wechsel mit Schussringen, Phase 3 Kreuzstrahlen und große Schussringe. Basis-LP 2300 (über Magma).
- Endlos-Lauf: die Sektoren wechseln jetzt durch alle 6 Welten, Sektor 6 ist Neon-Stadt.
- Mit 10 Stufen und Sternen wie die anderen Arenen, Experte/Hardcore/Albtraum, Medaillen, Rekordseite (Tab „NEON"), Bestenliste, Duell-Arena, Menü-Bildstreifen.
- Speicherstand: Karriere bekommt einen sechsten Arenen-Eintrag, Arena-Stufen eine sechste Arena; alte Spielstände werden beim Laden ergänzt (getestet).
- Unverändert: Expedition, Großexpedition, Bossjagd, Dungeon und Wochenboss bleiben bei den 5 bisherigen Arenen.
- Neue Grafiken: `art/arena_v070/glitch_tyrant.svg`, `neon_tower.svg`, `neon_relay.svg`.
- Menü-Vitrine zeigt den Glitch-Tyrann mit eigenem Leuchten (behobener Indexfehler beim sechsten Boss).
- 1273 Tests grün (9 neu); UI-Soak 16 Modi ohne Probleme; Layout- und Sprachprüfung in 4 Größen × 3 Sprachläufen ohne Befund und ohne Skriptfehler.

## Paket 73 – Tower-Defense-Politur
- Startfenster: Die Kartenvorschau nutzt den freien Platz (bis 420 statt 150 Einheiten hoch) und wird nach jeder Kartenwahl neu eingepasst. Unsaubere Messungen direkt nach einer Größenänderung werden im nächsten Frame wiederholt.
- Neon-Stadt hat im Tower Defense denselben Boss wie in der World-Eater-Arena (Glitch-Tyrann), in Vorschau, Wellen-Vorschau und Spiel.
- Eigener Effekt beim Turm-Aufstieg: Lichtsäule, Ringe, Funken und „LV 2“ bzw. „MAX“ (gold) über dem Turm, mit Ton und kurzer Vibration.
- Kern-Warnung ab 5 Leben: Das Banner „KERN KRITISCH“ erscheint einmal pro Runde, dazu ein pulsierender roter Bildschirmrand (ohne Puls bei reduzierten Effekten). Die Lebensanzeige wird rot.
- Endlos-Modus: Beim Überbieten des eigenen Rekords erscheint das Banner „NEUER REKORD • WELLE n“.
- Leistung gemessen: im Schnitt 0,14 ms pro Rechenschritt, auch bei 86 Gegnern gleichzeitig (Endlos ab Welle 24, alle Türme auf Max).
- 1276 Tests grün (3 neu); UI-Soak 16 Modi ohne Probleme; Layout- und Sprachprüfung in 4 Größen × 3 Sprachläufen ohne Befund.

## Paket 74 – Ergebnisfenster Tower Defense, Prüfungen für alle sechs Arenen
- Tower-Defense-Ergebnis: Das Spielfeld wird abgedunkelt, Wellen-Banner bleiben aus. Münzen zählen hoch (nicht bei reduzierten Effekten), ein Ton pro gelandetem Stern. Ein neues Ergebnis stoppt ein laufendes Hochzählen.
- Der Test „Start nie neben einer Gefahrenzone“ und der Balance-Bot decken jetzt alle 6 Arenen ab (vorher 5, ohne Neon-Stadt).
- Balance-Bot über alle Arenen: Die Neon-Stadt liegt in jeder Schwierigkeit im Band der anderen Arenen (normal 100 %, Experte 95–100 %, Gefahr 1: 54–62 %, Gefahr 2: 45 %). Keine Anpassung nötig.
- 1278 Tests grün (2 neu); UI-Soak 16 Modi ohne Probleme; Layout- und Sprachprüfung in 4 Größen × 3 Sprachläufen ohne Befund.

## Paket 75 – Upgrade-Auswahl mittig, Skill-Leiste mit Ladeanzeige (Wunsch Nutzer)
- Upgrade-Auswahl und „Zweite Chance“ erscheinen als zentriertes Fenster über der abgedunkelten Arena, statt unten unter der Karte. Im Querformat stehen die drei Karten nebeneinander. Die Arena behält ihre Größe (kein Springen mehr).
- Zwischen Sektoren (Nachschub, Relikte, Route) bleibt die Auswahl unter der Karte, damit „Extrahieren“ erreichbar bleibt.
- Skill-Leiste (Impuls, Sprint, Overdrive): Die Knöpfe bleiben während der Auswahl an ihrem Platz, gesperrt. Neu ist eine Ladeanzeige: Der noch ladende Teil ist abgedunkelt, unten füllt sich ein Balken, und ein kurzes Aufblitzen zeigt „bereit“ (bei reduzierten Effekten ohne Blitz). Die volle Abklingzeit wird beim Auslösen gemessen, damit verkürzende Upgrades korrekt dargestellt werden. Overdrive zeigt die Energie bzw. die Restdauer.
- Neue Datei `ui/skill_meter.gd`; `OVERDRIVE_TIME` als Konstante im Regelwerk.
- 1283 Tests grün (5 neu); UI-Soak 16 Modi ohne Probleme; Layout- und Sprachprüfung in 4 Größen × 3 Sprachläufen ohne Befund.

## Paket 76 – Upgrade-Karten mit Kategorie und Wertvorschau
- Jede Upgrade-Karte trägt oben links ein kleines Etikett: WAFFE, WERTE, FÄHIGKEIT, FUSION oder EVOLUTION.
- Werte-Upgrades zeigen den Vorher-/Nachher-Wert, z. B. „LP 47 » 87“ bei Reparatur, „jetzt 30 » 42“ bei schwerer Munition und Turbo. „Impuls sofort laden“ zeigt die verbleibende Ladezeit.
- Bei „Zweite Chance“ und zwischen Sektoren bleiben die Etiketten leer.
- 1285 Tests grün (2 neu); UI-Soak 16 Modi ohne Probleme; Layout- und Sprachprüfung in 4 Größen × 3 Sprachläufen ohne Befund.

## Paket 77 – Neue Turmgrafiken und neue Töne
- Neue Vektorgrafiken (eigene, ohne Text) in `art/td_v080/`: vier Bodenplatten (Kanone orange, Tesla blau, Frost cyan, Laser rot) und fünf Aufsätze. Die Kanone hat ab Stufe 3 einen Doppellauf; dazu kommen eine Tesla-Spule mit Leuchtkugel, ein Frost-Kristall und ein Laser-Emitter mit Kühlrippen.
- Im Spiel dreht sich der Aufsatz zum Ziel, Tesla und Frost rotieren (ruhig bei reduzierten Effekten). Die Kanone federt beim Schuss zurück. Der Aufsatz wächst mit der Stufe, auf Max-Stufe pulsiert ein Ring in der Turmfarbe. Der Laserstrahl startet an der Linse.
- Die Bau-Knöpfe zeigen ein Bild des Turms (zur Laufzeit aus Platte und Aufsatz zusammengesetzt).
- Neue synthetische Töne in `core/arcade_audio.gd`, keine fremden Samples:
  - Bauen (Einrasten), Stufenaufstieg (Funkel-Arpeggio), Verkaufen (fallende Münzen)
  - Pfeifen der Luftschlag-Granate, danach der Einschlag
  - Sieges-Fanfare, Niederlage (Abschalten)
  - Herzschlag bei kritischem Kern
  - Lasergitter-Summen (Neon-Stadt), Dampfzischen der Schlote
- World Eater: Fanfare bzw. Abschalt-Ton am natürlichen Rundenende (nicht beim Verlassen über das Menü). Gitter und Schlote warnen hörbar, wenn sie in der Nähe (unter 720 Einheiten) aktiv werden.
- Messung aller neuen Töne: Spitzen 0,29–0,58, keine Übersteuerung, Lautstärke im Bereich der bestehenden Töne.
- 1288 Tests grün (3 neu); UI-Soak 16 Modi ohne Probleme; Layout- und Sprachprüfung in 4 Größen × 3 Sprachläufen ohne Befund.

## Paket 78 – Spawn-Tore, Mündungsfeuer, Leuchtspur
- Neue Grafiken `art/td_v080/gate_frame.svg` (Ring mit Warnstreifen und vier Klammern) und `gate_core.svg` (Riss-Wirbel). An jedem Eingang steht ein Spawn-Tor, in der Neon-Stadt an beiden. Der Wirbel dreht sich und flackert stärker, solange eine Welle herauskommt (bei reduzierten Effekten ruhig).
- Kanone: Mündungsfeuer an der Laufspitze bei jedem Schuss. Kanonenkugeln haben eine Leuchtspur und einen dunklen Rand.
- Die Tower-Defense-Karte auf der Minispiel-Seite zeigt jetzt das neue Turmbild (Kanone).
- 1289 Tests grün (1 neu); UI-Soak 16 Modi ohne Probleme; Layout- und Sprachprüfung in 4 Größen × 3 Sprachläufen ohne Befund.

## Paket 79 – Minispiel-Seite füllt den Bildschirm
- Hochformat: eine große Karte pro Zeile mit größerem Bild (150 statt 90). Die Seite ist gefüllt statt zur Hälfte leer.
- Breite Bildschirme (ab 1000): alle drei Karten nebeneinander, dazwischen zwei Spalten.
- 1290 Tests grün (1 neu, 1 angepasst); UI-Soak 16 Modi ohne Probleme; Layout- und Sprachprüfung in 4 Größen × 3 Sprachläufen ohne Befund.

## Paket 80 – UI-Rundgang: Heldenseite, Werkstatt
- Rundgang über 12 Bildschirme (Held, Shop, Pass, Belohnungen, Rekorde, Einstellungen, Event, Login, Tagesaufgaben, Werkstatt, Moduswahl, Hilfe) auf Deutsch bei 360×780.
- Heldenseite: Held und Ausrüstungsplätze stehen auf einer beleuchteten Bühne (Schein in Skin-Farbe). Auf hohen Handy-Seiten ist die Figur 280 statt 190 hoch, die Breite bleibt, damit auch große Schrift passt. Die Layoutprüfung hatte einen Überlauf bei breiterer Figur gefunden; er ist behoben.
- Werkstatt: dickere Balken mit Rand und „Stufe n/10“ unter jedem Balken (gold auf Max).
- 1290 Tests grün; UI-Soak 16 Modi ohne Probleme; Layout- und Sprachprüfung in 4 Größen × 3 Sprachläufen ohne Befund (360×780 und 320×568 nach der Korrektur erneut geprüft).

## Paket 81 – Ladescreen, Update-Hinweis (aus), Release-APK, Geld-Plan
- Ladescreen (`boot.tscn`, `ui/boot_loader.gd`) ist jetzt die Startszene. Er erscheint sofort und lädt das Spiel in 14 echten Schritten mit Balken und Prozent. Dazu zeigt er Tipps auf Deutsch und Englisch, die Version, und blendet in 0,25 s ins Menü über. Messung am Desktop: Menü nach etwa 2,5 s.
  - Laden in einem Hintergrund-Thread wurde verworfen: Das Kompilieren der Spielskripte scheiterte dort.
  - Scheitert das Laden, erscheint eine klare Meldung statt eines endlosen Balkens.
  - Die Sprache wird nur aus dem Spielstand gelesen, dabei wird nichts geschrieben.
- Neues Startbild `art/splash.png` (Held vor dem Koloss, ohne Schrift, 53 KB).
- `core/update_check.gd`: Hinweis „neue Version verfügbar" als Nächstes Ziel im Menü, kein Popup. Er ist **ausgeschaltet**: keine Adresse, keine Netzwerkanfrage. Der Versionsvergleich ist getestet.
- Release-Workflow baut zusätzlich eine installierbare APK mit demselben Schlüssel wie das AAB (`apksigner verify`). Er lädt weiterhin nichts hoch.
- Plan für Einnahmen, Google-Anmeldung, Updates, Recht: `docs/08_MONETARISIERUNG_UND_APP.md`. Nichts davon ist live.
- 1298 Tests grün (8 neu); UI-Soak 16 Modi ohne Probleme; Layout- und Sprachprüfung in 4 Größen × 3 Sprachläufen ohne Befund; Start-Smoke-Test (120 Frames) ohne Fehler.

## Paket 82 – Konto, Cloud-Speicher, Shop/Werbung (Test), Admin-Dashboard (lokal)

**Server** (`online/services.py`, `online/admin_api.py`, `online/common.py`)
- Cloud-Speicher:
  - bis 200 KB, 10 Revisionen;
  - Konflikt statt stillem Überschreiben;
  - die Revisionen des Spielers sind nur für ihn sichtbar.
- Konto:
  - Passwort ändern meldet andere Sitzungen ab;
  - Datenexport;
  - Löschen anonymisiert (Gilde geht an das nächste Mitglied, laufende Matches werden aufgegeben).
- Sperren mit Grund: keine Anmeldung möglich, nicht in den Ranglisten.
- Shop:
  - Produkte nur Kosmetik;
  - Testzahlungen nur mit `--test-payments`;
  - Erstattung entzieht die Items;
  - Google-Prüfung antwortet ehrlich 501.
- Werbe-Belohnungen: Tageslimit, Ereignis-ID nur einmal einlösbar.
- Einstellungen: Wartung, Neuigkeiten DE/EN, Shop/Werbung an/aus, Limits, `version.json`.

**Admin-Dashboard** (`online/admin/`)
- Nur von 127.0.0.1 erreichbar, strenge CSP ohne Inline-Skript.
- Eigene Admin-Konten mit Rollen support/admin/owner; 5 Fehlversuche führen zu 5 Minuten Sperre.
- Jede Aktion steht im Protokoll.
- Diagramme mit Tooltip und Tabellenansicht.

**Spiel**
- ONLINE erscheint nur mit der Startoption `--online=http://127.0.0.1:PORT`.
- Konto-Seite mit IN CLOUD SPEICHERN, AUS CLOUD LADEN (zweimal tippen, Sicherung `progress.before-cloud.json`) und KONTO LÖSCHEN (Passwort und zweimal tippen).
- Geladene Stände laufen durch dieselbe Prüfung wie Speicherdateien.

**Tests**
- Server: 39 Tests (13 neu, davon 3 über echtes HTTP).
- Spiel: 1303 Prüfungen (5 neu).
- Ende-zu-Ende Spiel ↔ Server `tools/online_e2e.gd`: 10/10, läuft jetzt auch in der Online-Prüfung.
- Dashboard im Browser durchgeklickt: Anmeldung, Fehlermeldung, Item vergeben, Sperren und Entsperren, Wartung an und aus, alle Seiten, Handy-Breite. Keine Skriptfehler.


## Paket 83 · Vercel-fähiger Server (20.12.2026)

**Ziel:** Server und Admin-Dashboard können auf Vercel laufen, das Spiel kann dort als Web-Version liegen. Nichts davon ist veröffentlicht.

**Server**
- Läuft auf SQLite (lokal, ohne Abhängigkeiten) oder Postgres (`DATABASE_URL`, z. B. Neon). Dafür übersetzt `online/db.py` die Abfragen.
- `online/api/index.py`: WSGI-Einstieg für Vercel.
  - Testzahlungen sind dort immer aus.
  - Live-Arenen antworten ehrlich mit 503.
- Dieselbe Anfrage-Logik für den lokalen Server und Vercel (`respond()`).
- Anmelde-Sperren liegen in der Datenbank, damit alle Instanzen sie sehen:
  - Admins: 5 Fehlversuche, dann 5 Minuten;
  - Spieler: 10 Fehlversuche, dann 10 Minuten.
- Zwei-Faktor-Anmeldung (TOTP, RFC 6238) für Admins:
  - einrichten, anmelden mit Code, ausschalten mit Passwort;
  - jeder Code nur einmal gültig;
  - der Owner kann es bei Handy-Verlust zurücksetzen;
  - `DESTROY_REQUIRE_TOTP=1` macht es zur Pflicht.
- Gefunden und behoben:
  - zwei Abfragen, die auf Postgres mehrdeutig waren;
  - eine GROUP BY-Abfrage;
  - „null“ in der Statusleiste des Dashboards.

**Veröffentlichen** (`.github/workflows/destroy-everything-vercel.yml`)
- Nur von Hand, nur auf main, nur mit dem Wort `VEROEFFENTLICHEN`.
- Nur mit den Secrets des Owners.
- Server-Tests laufen vorher gegen Postgres.
- Hochgeladen wird nur der Web-Export bzw. der Ordner `online/` (ohne Tests).

**Tests**
- 42 Server-Tests auf SQLite und auf Postgres 16; die Online-Prüfung in CI hat jetzt einen Postgres-Dienst.
- WSGI-Test.
- Dashboard im Browser gegen den Vercel-Einstieg mit Postgres: 11/11, inklusive Zwei-Faktor.
- `vercel build` lokal erfolgreich.


## Paket 84 · Neues Startbild (20.12.2026)

- Godot-Startbild (`art/boot_splash.png`, 900×1600):
  - Logo „DESTROY EVERYTHING“;
  - brennende Stadt bei Nacht, zwei explodierende Türme;
  - Held-Mech Mk4 vorne;
  - zwei Sätze: „Ein Mech gegen eine ganze Stadt. / Zerstöre alles – und werde zur Legende!“;
  - unten „Made with Godot“.
- Die Ränder laufen in die Hintergrundfarbe aus. Auf jedem Bildschirmformat gibt es keine Kante.
- Der Ladebildschirm zeigt dasselbe Bild (ohne Sätze und Godot-Logo) an derselben Stelle.
  - Logo und Mech bleiben beim Wechsel stehen.
  - Statt der Sätze erscheinen Fortschrittsbalken und Tipp, jetzt größer und mit Kontur.
- Quelle und Erzeugung: `tools/splash/` (`node tools/splash/render.js`).
  - Godot-Logo: Andrea Calabró, CC BY 4.0.
- Ausnahme von „kein Text in Grafiken“: Das Godot-Startbild erscheint, bevor ein Skript läuft. Deshalb sind die Sätze fest im Bild und nur auf Deutsch.
- Geprüft:
  - echter Start auf 390×844 und 1280×720 aufgenommen;
  - 2 neue Prüfungen im Spieltest.
- Das alte `art/splash.png` ist entfernt.


## Paket 85 · App-Icon und Store-Vorschaubild (20.12.2026)

- **App-Icon:** Mk4-Mech groß vor einer Explosion, ohne Text. Gut erkennbar bis 48 px.
  - Play Store: `docs/store/screenshots/play_icon_512.png`.
  - Spiel: `art/icon/app_icon.png` als Projekt-Icon (Fenster, Browser-Tab). Das alte `icon.svg` ist entfernt.
  - Android: adaptives Startsymbol mit Vorder-, Hinter- und Einfarb-Ebene (Android 13 „Themensymbole“) und 192-px-Symbol für ältere Geräte. In beiden Android-Exporten eingetragen.
- **Store-Vorschaubild:** `docs/store/screenshots/play_feature_1024x500.png`. Logo links, Mech in der brennenden Stadt rechts, sonst kein Text.
- Alles entsteht mit `node tools/splash/render.js` aus `tools/splash/` und nutzt dieselbe Szene wie das Startbild (`scene.js`).
  - Nach dem Umbau ist das Startbild pixelgleich zum vorherigen Stand.
- Grafikwelle 2 braucht damit kein `app_icon` und kein `store_feature` mehr.


## Paket 86 · Leistung auf schwachen Handys (21.12.2026)

- **Messwerkzeug:** `tools/perf_probe.gd` spielt World Eater mit Bild (Bot steuert) und misst pro Modus:
  - Bildzeit (Durchschnitt, 95 %, Maximum);
  - Spiellogik und Zeichnen der Karte, getrennt gemessen;
  - Rendern auf Prozessor und Grafikchip, Draw Calls;
  - wie lange die automatische Effekt-Drosselung aktiv war.
  - Aufruf ohne `--headless`, zum Beispiel unter `xvfb-run`; Anleitung im Kopf der Datei.
- **Befund:** Die Spiellogik kostet unter 1 ms und das Zeichnen der Karte 1–2 ms. Teuer ist das Füllen der Pixel auf dem Grafikchip, und das wächst mit der Bildschirmauflösung.
- **Behoben:**
  - Hinter World Eater, Tower Defense und Online wurde der Menühintergrund weiter voll gezeichnet: Farbe, Bild, Lichter, Schatten, also vier ganze Bildschirmflächen, die niemand sah. Sie sind jetzt ausgeblendet, solange einer dieser Modi offen ist.
  - Unter den Arenaböden lag noch eine Farbfläche. Die Böden sind deckend, die Fläche entfällt.
  - Der dunkle Rand um die Karte wird nur gezeichnet, wenn die Karte den Bildschirm nicht füllt.
- **Ergebnis bei 1080×2340 (Handyauflösung):**

  | | vorher | nachher |
  |---|---|---|
  | Grafikchip pro Bild | 85 ms | 46 ms |
  | ganzes Bild | 103 ms | 60 ms |
  | Draw Calls (höchstens) | 560–670 | 430–500 |

  - Gemessen mit Software-Rendering (llvmpipe) im Container. Ein Handy-Grafikchip ist viel schneller; die Zahlen dienen nur zum Vergleich vorher/nachher.
  - Das Bild ist unverändert (Screenshots verglichen).
- **Tests:**
  - neue Prüfung: Die Arenaböden sind deckend.
  - neue Prüfung: Der Menühintergrund ist hinter World Eater ausgeblendet und im Menü wieder da.
  - neue Prüfung: Der Release fordert nur die Vibration an und bleibt offline, wie die Datenschutzerklärung sagt.
  - Der Spieltest hat jetzt 1308 Prüfungen.
- Noch offen: ein Test auf einem echten, schwächeren Android-Handy.


## Paket 87 · Neuer Menühintergrund, Tower-Defense-Start, Version beta.2 (21.12.2026)

- **Menühintergrund neu** (`art/menu_background.webp`, 75 KB):
  - dieselbe brennende Stadt wie im Startbild: Suchscheinwerfer, getroffene Hochhäuser, Funken, Trümmer mit glühenden Rissen;
  - ohne Logo und Mech, die zeigt schon die Menükarte;
  - quadratisch, damit das Bild hochkant und quer füllt. Auf dem Handy brennen die Türme über der Menükarte, unten liegen die Trümmer.
  - Vorher zeigte das Menü das Weltbild des klassischen Minispiels (Sonne, flache Formen). Das klassische Minispiel behält seine Weltbilder; nur das Menü hat jetzt ein eigenes Bild.
  - Startbild, Ladebildschirm und Menü sehen jetzt wie aus einem Guss aus.
- **Tower-Defense-Start:**
  - Hinter dem Startfenster liegt die Stadt abgedunkelt. Während der Runde ist sie ausgeblendet, damit sie keine Leistung kostet.
  - Das Startfenster nutzt auf dem Handy fast die ganze Breite (vorher etwa 70 %), die Kartenknöpfe sind größer.
- **Store-Screenshots:** Das Menübild (01) ist neu aufgenommen, DE und EN. 02–05 bleiben, die Runden sehen unverändert aus.
- **Version 1.0.0-beta.2** (Versionscode 11), damit Tester die neue APK von der vorigen unterscheiden können.
- Geprüft:
  - Spieltest 1309 Prüfungen;
  - Layout-Prüfung und UI-Soak ohne Probleme;
  - echte Starts auf 390×844 und 1280×720 aufgenommen.
  - Neue Prüfung: Das Menü behält sein Bild, wenn das klassische Spielfeld im Hintergrund die Welt wechselt.


## Paket 88 · Sprache beim ersten Start (22.12.2026)

- **Fehler:** Ein neuer Spielstand startete immer auf Englisch, auch auf deutschen Handys. Deutsche Tester hätten erst in den Einstellungen umstellen müssen.
- **Jetzt:**
  - Ein neuer Spielstand übernimmt die Sprache des Geräts: Deutsch auf deutschsprachigen Geräten, sonst Englisch.
  - Der Ladebildschirm beim ersten Start folgt derselben Regel.
  - Bestehende Spielstände behalten die Sprache, die in den Einstellungen gewählt ist. Am Speicherstand ändert sich nichts.
- **Geprüft:**
  - erster Start mit leerem Spielstand und deutscher Systemsprache aufgenommen: Ladebildschirm und World Eater sind auf Deutsch;
  - alle Hauptseiten auf Deutsch durchgesehen.
  - Dabei behoben: „HELD LEVEL“ heißt jetzt „HELDENSTUFE“ wie im Rest des Spiels, der Minispiel-Knopf „CLASSIC“ heißt „KLASSIK“.
  - neue Prüfung im Spieltest (1310 Prüfungen).


## Paket 89 · Schnellerer Start (22.12.2026)

- **Gemessen:** Der Aufbau des Spiels (nach dem Laden) dauerte am Desktop rund 1 s. Davon entfielen:
  - 370 ms auf die 21 World-Eater-Soundeffekte. Sie werden im Code erzeugt und wurden alle vor dem ersten Bild gebaut; der Ladebalken stand so lange auf „Starte …“.
  - 165 ms auf das Laden von rund 90 Bildern. Das ist nötig und bleibt.
- **Jetzt:** Die Sounds entstehen nach dem Start, einer pro Bild, während das Menü schon zu sehen ist. Wird ein Sound vorher gebraucht, entsteht er sofort.
- **Ergebnis:** vom Erzeugen der Szene bis zum ersten Bild 2,0 s → 1,3 s (Desktop). Auf schwachen Handys ist der Gewinn entsprechend größer.
- **Geprüft:**
  - neue Prüfung: beim Start ist noch kein Sound gebaut, nach wenigen Bildern sind alle da;
  - Spieltest 1311 Prüfungen, UI-Soak ohne Probleme.


## Paket 90 · Oberfläche überarbeitet (22.12.2026)

- **Gemessen:** Auf einem 390 px breiten Handy waren 96 Texte in 43 Bildschirmen kleiner als 10,5 dp. Jetzt sind es auf Deutsch noch zwei („DROHNE AN“ im Klassik-Modus und „Verteidigung“ auf der Ergebniskarte, je 10,2 dp), auf Englisch drei („DRONE ON“ und zwei Modusnamen auf der Ergebniskarte, ab 9,5 dp).
- **Bilder statt Textzeilen:**
  - Belohnungen, Preise und Bestände erscheinen als Bild mit Zahl: Aufgaben, Karriere, Meisterschaft, Event, Pass, Login, Shop, Schmiede, Werkstatt.
  - Dabei werden auch Belohnungen angezeigt, die es schon gab, die aber nirgends standen (z. B. Truhe, Helden-EP und Pass-EP bei der Meisterschaft).
  - Truhen: Chancen als vier Karten, die Garantie als zwei Balken.
- **Route:** Abenteuer zeigt eine Karte mit Wegen, Expedition, Dungeon und Bossjagd zeigen den nächsten Boss groß und alle Bosse als Reihe. Die alte Buchstaben-Anzeige ist weg.
- **Farben:** Grün = spielen, Gold = abholen, Blau = kaufen und gewählter Reiter, Grau = Rest der Menüs.
- **Bedienelemente:** Auswahlfelder, Schalter und Regler haben ein eigenes Aussehen statt des Godot-Standards.
- **Ergebnis eines Laufs:** Die Karte bekommt mehr Platz; vorher wurde sie unten abgeschnitten.
- **Behoben:**
  - kleine Handys mit großer Schrift: „Extrahieren“ lag unter dem Bildschirmrand;
  - Querformat mit großer Schrift: Die Event-Seite war abgeschnitten und scrollt jetzt.
- **Werkzeuge:** `tools/ui_tour.gd` nimmt alle Bildschirme in Handygröße auf und nennt zu kleine Texte. `tools/layout_check.gd -- case=0` bis `case=3` prüft je eine Sprache und Schriftgröße, damit die vier Fälle gleichzeitig laufen können.
- **Geprüft:**
  - Spieltest 1315 Prüfungen, darunter neu: Bilder auf Wochen- und Meisterschaftskarten entsprechen der echten Gutschrift, die gezeichnete Route den erlaubten Wegen;
  - UI-Soak ohne Probleme, Layout ohne Fehler bei 360×780, 360×640 und 844×390 (Deutsch, Englisch, normale und große Schrift), kein unübersetzter Text;
  - nicht geprüft: echtes Handy.


## Paket 91 · Skins, Auren, Shiny, Skills und Kampfkraft (22.12.2026)

- **Befund:** Die alten Pass-Skins (Frost, Nova, Gold) färbten nur ein kleines Bild auf der Heldenseite. Im Kampf sah man sie nie. Die Heldenstufe brachte in World Eater außer Talentpunkten nichts, und die Talente wirkten nur im Klassik-Modus.
- **Skins (Shop, Reiter SKINS):**
  - 14 Mech-Skins, 7 Explosionen, 6 Laser, 7 Auren (je mit Original). Jeder Skin passt auf alle zehn Mechs (`tools/skin_forge.py` erzeugt sie aus der Spielgrafik).
  - Live-Vorschau: Der Mech trägt den Look, schießt und sprengt eine Kiste. Alles lässt sich anprobieren, auch Gesperrtes.
  - Der Look gilt im Kampf, im Hauptmenü und auf der Heldenseite. Er ändert keine Werte.
  - Münzen, Kristalle, Ziele und Pass-Stufen schalten 21 Looks frei. 13 sind für später als Kauf geplant, so beschriftet und in dieser Version nicht erhältlich.
- **Shiny:** 10 Siege mit einem Skin, dann funkelt er dauerhaft. Nicht käuflich.
- **Skills:** Sieben Fähigkeiten auf Heldenstufe 3, 6, 10, 15, 20, 25 und 30, danach alle fünf Stufen ein Rang mehr (bis Rang 5, also Stufe 50). Nicht im Tages-Endlos und nicht im Duell, damit dort alle gleich starten.
- **Talente** wirken jetzt auch in World Eater (+2 % Schaden, +4 % für Raketen, Klingen und Drohne, +2 % Münzen je Rang).
- **Kampfkraft:** eine Zahl im Menü und auf der Heldenseite, mit Aufschlüsselung. Sie dient nur der Übersicht.
- **Ergebniskarte:** Levelbalken füllt sich, ein Aufstieg nennt den neuen Skill, neue Looks und Shiny werden angezeigt.
- **Nächstes Ziel** nennt jetzt auch freie Talentpunkte, bezahlbare Werkstatt-Upgrades und den nächsten Skill.
- **Lesbarkeit im Kampf:**
  - Bosse waren fest 140 px groß, der Mech wächst bis 308 px. Jetzt wird der Boss immer rund ein Drittel größer gezeichnet als der Mech. Trefferzonen und Angriffe sind unverändert.
  - Der rote Treffer-Stern verdeckte den eigenen Mech; jetzt läuft ein Ring mit Funken um ihn herum.
- **Speicherstände:** neuer Bereich `cosmetics`. Alte Stände behalten den getragenen Pass-Skin. Bearbeitete Stände können keine geplanten Kauf-Looks freischalten.
- **Balance (Bot, je 10 Läufe pro Region):** Albtraum ohne Skills 10–80 % Siege, mit Stufe 35 40–90 %. Endlos im Schnitt rund 2 Sektoren weiter. Einzelwerte in `docs/07_BALANCE.md`.
- **Geprüft:** siehe Commit; nicht geprüft: echtes Handy.


## Paket 92 · Online-Ausgabe, Shop-Verwaltung, Webseite, Updates und Klänge (22.12.2026)

- **Shop-Verwaltung:** Artikel und Pakete im Admin-Dashboard anlegen, ändern, planen und abschalten. Dazu Gutscheine, Geschenke ans Postfach, Support-Anfragen, Meldungen und eine Startliste.
- **Webseite:** Startseite, Registrieren, Anmelden, Kontobereich, Downloads (Web, Android, iPhone-Hinweis), Support.
- **Online-Seiten im Spiel:** sechs Reiter (Start, Shop, Freunde, Gilde, Kampf, Ranglisten). Alles wird aus Listen gewählt, niemand tippt eine Nummer ein. Live-Arena mit den echten Mechs, Gegnern und Effekten; getragene Looks sehen auch die Mitspieler.
- **Zwei Ausgaben, automatische Updates:** siehe `docs/10_ZWEI_AUSGABEN.md`.
- **Behoben, Einstellungen im Browser:** Geänderte Einstellungen wurden erst beim Starten eines Laufs gespeichert. Wer die Seite vorher schloss, verlor sie. Jetzt wird nach spätestens einer Sekunde gespeichert.
- **Behoben, stumme Musik:** Zwei Musikwechsel innerhalb von 0,8 s ließen die neue Musik verstummen.
- **Klänge neu (`tools/sfx_gen.py`):**
  - 54 Effekte in 89 Fassungen, selbst erzeugt, ohne Samples und Lizenzen. Häufige Klänge wechseln zwischen zwei bis vier Fassungen.
  - Bisher stumm oder ohne eigenen Klang: Treffer auf Gegner, kritischer Treffer, eigener Schaden, wenig Leben, Knöpfe im Kampf, Upgrade-Auswahl, Aufwertungen, Ausrüsten, Kauf, Geschenk, Gutschein, Stufe, Live-Arena, Öffnen und Schließen von Seiten.
  - Bedienklänge lagen vorher rund 20 dB unter der Musik und waren praktisch unhörbar.
  - Alle Dateien sind auf eine gemessene Lautheit eingestellt (Bereich, den ein Handylautsprecher wiedergibt). `python3 tools/sfx_gen.py --check` misst sie nach.
  - Bei großen Momenten (Boss, Sieg, Evolution) tritt die Musik kurz zurück. Ein Begrenzer verhindert Übersteuern.
  - Die Töne passen zur Tonart der Musik.
  - `core/sfx_player.gd` spielt sie für alle Bildschirme; vorher hatte jeder Bildschirm eigenen Code.
- **Geprüft:** Mitschnitt echter Läufe gemessen (kein Übersteuern, Musik durchgehend hörbar). **Nicht geprüft:** Anhören auf einem echten Handy; diese Umgebung hat keinen Lautsprecher.


## Paket 93 · Die echte App auf Android 7, 11 und 16 (23.12.2026)

Bisher lief nur die Desktop- und Webfassung in den Prüfungen. Jetzt startet GitHub die echte App in Android-Emulatoren und spielt sie an (`.github/workflows/destroy-everything-device.yml`, `tools/android_device_check.py`). Der Lauf startet von Hand oder wenn sich die Prüfdateien ändern; er veröffentlicht nichts.

- **Behoben, Frontkamera:** Das Spiel kannte keine Aussparung für die Kamera. Titel und Schließen-Knopf lagen auf neuen Handys teilweise darunter. Jetzt bleiben alle Knöpfe und Texte im freien Bereich, nur Hintergründe reichen bis zum Rand (`core/safe_area.gd`).
- **Behoben, Zurück-Taste:**
  - Bei offenem Fenster (Shop, Held, Einstellungen) beendete sie das ganze Spiel. Jetzt schließt sie nur das Fenster.
  - Android 16 meldet einen Druck doppelt, rund 20 ms auseinander. Die zweite Meldung wird verworfen.
  - Tower Defense und Destroyer Rush brachen die Runde sofort ab. Jetzt pausieren sie zuerst; Verlassen ist ein zweiter Schritt. Tower Defense hat dafür ein Pausenfenster und pausiert auch bei einem Anruf.
- **Behoben, Querformat:** Bei hohen Fenstern ragte die Titelleiste 16 Pixel aus dem Bild.
- **Spielstand auf neuem Handy:** Die Android-Sicherung war ausgeschaltet. Jetzt nimmt Android den Spielstand in die eigene Sicherung des Spielers auf. Wir haben darauf keinen Zugriff; der Datenschutz-Entwurf nennt es.
- **Tower Defense:** Sind alle Bauplätze belegt, erklärt der Hinweis jetzt das Verbessern und Verkaufen statt weiter zum Bauen aufzufordern.
- **Handy-App:** Der Vollbild-Knopf ist dort ausgeblendet, weil die App immer den ganzen Bildschirm nutzt.
- **Store-Paket:** Der Release-Lauf prüft jetzt Zielversion Android 16 (API 36) und 16-KB-Speicherseiten, beides verlangt Google Play.
- **Store-Bilder:** neu aufgenommen, acht je Sprache, dazu Tower Defense und Abenteuer-Karte.
- **Geprüft je Gerät:** installieren, starten, spielen, Zurück-Taste, fünfmal weg- und zurückwechseln, vom System beendet werden, geänderte Schriftgröße, Einstellungen, Spielstand auf neuem Handy (ab Android 9), keine Abstürze.
- **Einmal aufgefallen (Ursache und Abhilfe: Paket 97):** Im Emulator mit 16-KB-Seiten blieb das Bild nach einem App-Wechsel einmal 25 s schwarz. Danach klappten alle 20 gezielten Versuche. Bitte auf dem echten Handy mit darauf achten; der Lauf protokolliert es, falls es wieder vorkommt.
- **Grenze der Emulatoren:**
  - Sie haben PC-Prozessoren. Geprüft wird deshalb eine Fassung für x86_64 aus demselben Projekt, nicht die Handy-Datei (arm64) selbst.
  - Der Emulator mit 16-KB-Seiten kann Bibliotheken nicht laden, die mitten in einer Seite enden (Absturz in Androids eigenem Ladeprogramm). Für diesen einen Lauf werden sie aufgefüllt.
  - Tempo, Klang, Vibration und Akkuverbrauch lassen sich dort nicht beurteilen. Das bleibt Aufgabe eines echten Handys.


## Paket 94 · Spielstand mitnehmen, Datenschutz im Spiel, Play-Console-Anleitung (23.12.2026)

- **Spielstand mitnehmen (Einstellungen):**
  - Der Spielstand wird zu einem Code (rund 1.000 bis 3.000 Zeichen), den man sich selbst schickt und auf dem anderen Gerät einfügt. Ohne Konto und ohne Server, zum Beispiel vom Browser in die App.
  - Vor dem Laden zeigt die Seite beide Stände (Heldenstufe, Siege, Münzen). Ersetzt wird erst nach dem Knopfdruck. Der ersetzte Stand bleibt auf dem Gerät und lässt sich zurückholen.
  - Abgeschnittene oder veränderte Codes werden abgelehnt; Codes aus einer neueren Version bitten um ein Update. Sprache, Lautstärke und Oberflächengröße des Geräts bleiben.
  - Erlaubt der Browser kein Kopieren, landet der Code als Textdatei in den Downloads. Erlaubt er kein Einfügen, fragt er mit seinem eigenen Eingabefeld.
- **Infos für Fehlermeldung kopieren:** Version, Gerät, Bildschirm, Bildrate, Speicher und Fortschritt in fünf Zeilen. Es wird nichts verschickt.
- **Datenschutz & Lizenzen (Einstellungen):** Google verlangt den Datenschutzhinweis auch in der App, die Godot-Lizenz ihren Text im Spiel. Beides fehlte. Der Text passt sich an Ausgabe (offline/online) und Plattform (App/Browser) an.
- **Datenschutzseite im Web:** `tools/privacy_page.py` schreibt sie beim Web-Build, sobald Name, Anschrift und E-Mail als Repo-Variablen hinterlegt sind. Ohne diese Angaben entsteht keine Seite; im Repo stehen sie nie.
- **Anleitung:** `docs/store/PLAY_CONSOLE.md` führt Schritt für Schritt bis zum geschlossenen Test, mit allen Antworten für die Fragebögen und einem Text für die Tester.
- **Speicher im Dauertest:** Fünf Runden durch alle Modi (rund 80 Läufe): konstant 193 MB, keine wachsenden Objekte. `tools/ui_soak.gd` schlägt künftig an, wenn etwas wächst.
- **Neue Prüfungen:** `tools/web_save_transfer.js` (echter Browser, drei Geräte), Zwischenablage in der echten Android-App (`tools/android_device_check.py`).
- **Zurück-Taste:** Eine offene Auswahlliste schließt sich zuerst allein, danach die Seite. Vorher schloss die Taste die Seite unter der Liste.
- **Missionen:** Statt „Reset 00:00 UTC“ steht dort, wie lange es noch dauert („neu in 16 Std.“, „neu in 5 Tagen“).
- **Schmiede:** Kürzere Bedingung („Benötigt Selten Stufe 3 (jetzt 0)“), Karten halten Abstand zum Rollbalken.
- **Kopieren auf Android ab 9:** Der Code lag in der Zwischenablage, das Spiel meldete trotzdem „hat nicht geklappt“. Grund: Android schreibt einen Moment später, als das Spiel nachsieht. Es wartet jetzt bis zu eine Sekunde. Aufgefallen auf den Bildern aus dem Emulator; der Test prüft die Meldung seitdem mit.


## Paket 95 · Die ersten Minuten (23.12.2026)

Ein Bot spielt mit leerem Spielstand wie ein neuer Tester, jede Station wird fotografiert (`tools/first_session.gd`). Behoben, was dabei auffiel:

- **Tutorial:** Die fünf Schritte kommen der Reihe nach. Vorher sprang die Anzeige von 1 auf 4 und zurück auf 2, sobald die Energie voll war. Ein Schritt endet, wenn er gemacht wurde. Der Boss-Hinweis steht jetzt unter dem Bossbalken, vorher lag er dahinter.
- **Ruhiges Spielfeld:** Events, Blitz-Ziele, Stationen und Tresor stehen als kleine Schilder mit Zeitbalken auf dem Spielfeld. Vorher vergrößerten sie den Kasten darüber und das ganze Feld verschob sich mitten im Kampf. Combo-Zeile und lange Hinweise verschieben ebenfalls nichts mehr.
- **Ergebniskarte:** Nutzt den Platz des Kastens darüber und wird nicht mehr abgeschnitten, auch nicht im Querformat mit großer Schrift. Nach dem ersten Sieg gibt es einen passenden Tipp statt eines Hinweises auf den noch gesperrten Dungeon.
- **Hauptmenü:** „NEU“ und die Zahl offener Belohnungen sitzen als goldenes Schild auf der Ecke. Vorher wurde „NEU • DESTROYER PA…“ abgeschnitten.
- **Lesbarkeit:** Beschriftungen auf dem Spielfeld (Stationen, Gegner, Türme) sind immer gleich groß, egal wie weit die Kamera weg ist. Die Combo-Plakette bleibt im Bild.
- **Offline-Ausgabe:** Der Pass zeigt keine Premium-Vorschau mehr, denn dort gibt es nichts zu kaufen.
- **Prüfung:** `tools/layout_check.gd` meldet jetzt auch Text, den das Spielfeld abschneidet, und prüft die vollste Ergebniskarte (erster Sieg).
- Store-Bilder 01–04 und 08 neu aufgenommen.


## Paket 96 · Stufen, die fordern (23.12.2026)

Ein Bot spielt jetzt ganze Laufbahnen (`tools/career_bot.gd`, Zahlen in `docs/07_BALANCE.md`). Ergebnis davor: 900 von 900 Läufen gewonnen, Aufrüsten war wirkungslos. Neu:

- **20 statt 10 Stufen je Arena.** Gegner halten mehr aus, treffen härter und kommen schneller. Alte Spielstände behalten Sterne und Stufen; wer Stufe 10 geschafft hat, macht bei 11 weiter.
- **Regeln ab Stufe 3:** Pulverfass, Gewitterzellen, Giganten, Raserei, Elitejagd, Meteorregen, Turbo. Jede Stufe hat eine feste Regel, nie zweimal dieselbe hintereinander.
- **Kampfkraft vor dem Start:** „Kampfkraft 1210 • empfohlen 1500", grün, gelb oder rot. Nach einer Niederlage mit zu wenig Kraft nennt die Ergebniskarte beide Zahlen und verweist auf Werkstatt und Held.
- **Werkstatt:** fünfte Linie Panzerung (Treffer tun je Stufe 2,5 % weniger weh). Die Werkstatt ist auf dem Handy eine ganze Seite mit fester Münzanzeige.
- **Bosskerne** steigen mit der Stufe, höhere Stufen lohnen sich mehr als Stufe 1 zu wiederholen.
- **Destroyer Pass:** voll nach etwa einer Woche statt nach 13 Läufen, danach Bonustruhen ohne Ende. Bereits gesammelte Pass-EP und Belohnungen bleiben.
- **Einstieg:** bis zum ersten Sieg tun Treffer 35 % weniger weh.
- **Vorschaubild:** keine überlappenden Schilder mehr vor dem Start.
- **Gerätetest:** wartet jetzt, bis Android seinen lokalen Sicherungsspeicher meldet. Im Lauf 51298275822 schlug die Sicherungsprüfung auf Android 16 (16 KB) deshalb fehl.

## Paket 97 · Herausforderungen mit Stufen, Schutz vor schwarzem Bild (23.12.2026)

- **Je 10 Stufen** für Abenteuer, Großexpedition, Bossjagd, Dungeon, Überleben und Verteidigung: Auswahl, Sterne (Leben am Ende, bei der Verteidigung der Kern) und empfohlene Kampfkraft wie bei den Arenen, +15 % Belohnung je Stufe. Alte Spielstände bekommen die neuen Zeilen, Arena-Fortschritt bleibt.
- **Modusauswahl** zeigt auf jeder Karte die offene Stufe („14/20"). Der lange Text der Verteidigung ist gekürzt.
- **Wochenboss** hält viermal so viel aus: Die letzte Belohnung braucht einen gut ausgerüsteten Helden.
- **Querformat:** Start, Wiederholen und Werkstatt stehen nebeneinander statt übereinander. Dadurch passt die ganze Ergebniskarte auf das Handy.
- **Schwarzes Bild nach dem Zurückkehren:** Der Gerätetest 51303335886 hat es ein zweites Mal gezeigt, diesmal mit Ursache im Protokoll. Kommt man sehr schnell zurück, zeichnet die Engine noch einmal auf eine Fläche, die Android schon entfernt hat (`eglSwapBuffers failed: EGL_BAD_SURFACE`), und wartet danach endlos auf eine neue (`mSurfaceIsBad` in Godots `GLSurfaceView`). `core/picture_guard.gd` bemerkt das nach einigen Sekunden und fordert eine neue Fläche an. Nach jedem Versuch wartet er länger (4, 8, höchstens 16 s), damit er ein langsames Gerät nicht beim Aufbau stört.
- **Gerätetest** prüft das jetzt mit 12 sehr schnellen Rückkehrern und stellt den Fehler zusätzlich von außen nach. Lauf 51309172796: Android 7, 11, 16 und 16 mit 16-KB-Seiten bestanden (71 Prüfungen, 0 Fehler), nach dem nachgestellten Fehler lief das Spiel überall weiter. Auf Android 16 half der Wächter zusätzlich einmal bei einem echten schnellen Rückkehrer. Auf einem echten Handy ist er noch nicht geprüft.
- **Online-Gesamttest:** las eine Zeile zu spät und schlug auf einem langsamen Rechner einmal fehl. Das Spiel war in Ordnung, der Test liest jetzt sofort.
- **Wegweiser im Menü** nennt jetzt die Stufe, die zur Kampfkraft passt („NÄCHSTES ZIEL: Magmaschmiede • Stufe 7"), und zeigt nicht die ganze Woche auf eine Wochenboss-Belohnung, für die der Held noch zu schwach ist.
- **Werkstatt-Knopf** in World Eater wird blau („UPGRADE BEREIT"), sobald die Münzen für eine Verbesserung reichen.
- **Garderobe der Offline-Ausgabe** zeigt nur noch Skins, die man dort auch bekommen kann. Die Hinweise „Geplant, nicht zu kaufen" sind weg.

## Paket 98 · Weiter nach Stufe 20 (23.12.2026)

- **Meisterstufen:** Wer Stufe 20 einer Arena gewinnt, hat sie gemeistert („ARENA GEMEISTERT!"). Danach folgen Meister 1, 2, 3 … mit zwei Regeln auf einmal, mehr Münzen und mehr Bosskernen. Kein neuer Menüpunkt: Es ist dieselbe Stufenauswahl.
- **Meisterkern** in der Werkstatt: langfristige Verbesserung nach den fünf Linien, bezahlt mit Münzen und Bosskernen. Ab halb voller Werkstatt ist er als gesperrtes Ziel zu sehen. „NÄCHSTES ZIEL" und der blaue Werkstatt-Knopf kennen ihn.
- **Neue Looks, nur erspielbar:** Aura „Meisterring" (10 Meisterstufen) und Mech-Skin „Großmeister" in Rot und Gold für alle zehn Mechs (40 Meisterstufen).
- **Drei neue Karriereziele:** 1, 15 und 60 Meisterstufen (jetzt 51).
- **Alte Spielstände:** Neues Feld `eater_master`, `arena_levels` wächst über 20 hinaus. Wer Stufe 20 schon gewonnen hat, findet Meister 1 offen vor. Ohne gewonnene Vorstufe öffnet keine Meisterstufe, ohne volle Werkstatt wirkt kein Meisterkern.
- Zahlen und Messungen: `docs/07_BALANCE.md`.
- **Ergebniskarte:** Bei sehr vollen Karten im Querformat ragten Überschrift und letzte Zeile über den Rand, weil ein gekürztes Textfeld seine alte Höhe behielt. Die Zeilen werden jetzt wirklich entfernt. Wichtiges (neue Bereiche, Looks, Stufen) steht oben, Bestenliste und Event stehen unten und fallen zuerst weg.
- **Geprüft:** Spieltest 1505, Layout in drei Größen und beiden Sprachen, Sprachscan, Dauertest, Online-Gesamttest 49, Server 13/18/16/22, Web-Ausgabe mit Spielstand-Umzug 9/9.

## Paket 99 · Ein Grund, morgen wiederzukommen (23.12.2026)

- **Tagesaufgaben wechseln täglich:** sieben Zusammenstellungen aus acht Arten (Objekte, Gegner, Kette, Stufen, Sterne, Spezialangriffe, Elitegegner, Tresore). Alle ab dem ersten Lauf machbar, der Tag bestimmt die Auswahl, kein Zufall. Code: `core/daily_missions.gd`.
- **Belohnungen wachsen mit der besten Stufe:** Tages- und Wochenaufgaben, Wochenbonus, Event, Login-Münzen. Die Karten zeigen genau den Betrag, der ausgezahlt wird.
- **Sichtbar im Spiel:** „HEUTE: 3 Level oder Arenen schaffen · 2/3" als nächstes Ziel im Menü und „Tagesaufgabe geschafft: …" auf der Ergebniskarte.
- **Klassik-Modus:** zählt weiter für Objekte, Level und Spezialangriffe. Die anderen Aufgabenarten gibt es nur in World Eater. An vier von sieben Tagen geht im Klassik-Modus deshalb nur eine der drei Aufgaben.
- **Fehler in der Online-Arena behoben:** Wer eine laufende Arena verließ, wurde bis zu 90 Sekunden lang wieder hineingezogen und konnte keine neue starten. Gefunden, weil ein GitHub-Lauf einmal rot war. Verlassen ist jetzt endgültig. Wer nur 20 Sekunden nichts tut, sieht weiterhin das Ergebnis.
- **Geprüft:** Spieltest 1516, Layout in drei Größen und beiden Sprachen, Sprachscan, Dauertest, Online-Gesamttest 50, Server 15/18/16/22, Web-Ausgabe mit Spielstand-Umzug 9/9.

## Paket 100 · Beute, die sich lohnt (23.12.2026)

Anlass: Blick auf das Spiel mit Spielständen nach 7, 84 und 450 Läufen statt mit einem vorbereiteten Stand.

- **Seltener ist immer besser:** Ein neues Teil ist sofort stärker als alles darunter. Alte Spielstände werden beim Laden angehoben, Getragenes bleibt getragen.
- **Bessere Funde werden sofort angelegt:** Truhe und Schmiede tun das selbst. Die Truhe zeigt „ANGELEGT: +44 Schaden (vorher +37)", „DOPPELT: jetzt Lv 10" oder dass die jetzige Ausrüstung mehr bringt (Set-Bonus). Vorher stand dort nur der Name.
- **„ALLE ÖFFNEN"** ab drei Truhen, gezeigt wird der beste Fund mit der Summe.
- **„BESTE AUSRÜSTUNG ANLEGEN"** im Heldenprofil und als nächstes Ziel im Menü, nur wenn es wirklich etwas Besseres gibt. Rechnet Set-Boni mit.
- **Schmiede:** zeigt den Wert des Teils neben dem jetzigen, Herstellbares steht oben. Schmieden hat jetzt einen Ton.
- **Farben:** Verbessern und Herstellen sind blau (Ausgeben), Anlegen und Zerlegen neutral, der Wochenbonus gold. Grün bleibt SPIELEN vorbehalten.
- **Karriere** öffnet bei dem Ziel, das am nächsten dran ist (ab der Hälfte).
- Zahlen: `docs/07_BALANCE.md`.

## Paket 101 · Trophäen, Pass-Runden und Kristall-Looks (23.12.2026)

Anlass: Die Spielstände nach 84 und 450 Läufen zeigten drei tote Stellen. Die Sammlung stand für World-Eater-Spieler für immer auf 0/46, nach Pass-Stufe 30 kam nur noch ein Balken bis zur nächsten Truhe, und alle Kristall-Looks zusammen kosteten 180 Kristalle.

- **Trophäen** (`core/trophies.gd`): 30 Stück für Gegner, Bosse und Objekte, je sechs Stufen. Jede Stufe gibt dauerhaft +0,2 % Schaden und Münzen. Abholen muss man nichts, die Ergebniskarte nennt neue Stufen. Unbekanntes ist als dunkler Umriss zu sehen. Im Täglichen Endlos und in Duellen zählt der Bonus nicht, dort soll es gleich zugehen. Die alte Sammlung des Klassik-Modus ist der vierte Reiter.
- **Pass-Runden:** Nach Stufe 30 geht der Pass in Runden weiter. Weiterhin alle 150 Pass-EP eine Truhe, nach 20 Truhen endet die Runde mit Münzen (wachsen mit der besten Stufe), 15 Kristallen, 5 Bosskernen und 3 Truhen. Die ersten vier Runden bringen den Smaragd-Satz (Laser, Explosion, Aura, Mech-Skin), den es nirgends sonst gibt. Kein Ablaufdatum, kein Kauf.
- **Kristall-Satz:** Laser 90, Explosion 140, Aura 180, Mech-Skin 300 Kristalle. Nur Aussehen.
- **Alte Spielstände:** Neues Feld `trophies`; vorher gezählte Boss-Siege werden übernommen. Runden rechnen sich aus dem vorhandenen Feld `bonus_claimed`. Wer schon viele Bonus-Truhen hat, besitzt die Looks seiner Runden sofort. Das Rundenende selbst zahlt nur für Runden, die ab jetzt fertig werden.
- **Fehler behoben – weißes Quadrat statt Mech:** Mit angelegtem Skin wurde der Mech im Lauf ab der ersten Entwicklung zu einem weißen Kasten, ebenso in der Shop-Vorschau nach 5 Sekunden. Ursache: Das Bild wurde beim Zeichnen geladen und vor dem Anzeigen wieder freigegeben. `ui/cosmetic_art.gd` hält jetzt die letzten 24 Skin-Bilder fest. Ein Test sichert das ab, er schlägt ohne die Reparatur an. Die veröffentlichte Fassung hat diese Skins noch nicht und war nicht betroffen.
- **Entwicklungs-Karte** („EVOLUTION MK 2") zeigt den Mech im getragenen Skin.
- **Getrennte Wörter:** `tools/layout_check.gd` meldet jetzt Wörter, die ein zu schmales Feld mitten im Wort trennt. Gefunden und behoben: „Spezialschaden" im Heldenprofil, „Legendary" bei den Truhen, zwei Bossnamen im Querformat.
- Zahlen: `docs/07_BALANCE.md`.
- **Geprüft:** Spieltest 1560, Layout in drei Größen und beiden Sprachen, dazu mit dem Spielstand nach 450 Läufen, Sprachscan, Dauertest, Online-Gesamttest 50, Server 15/18/16/22, Web-Ausgabe mit Spielstand-Umzug 9/9.

## Paket 102 · Die erste halbe Stunde eines neuen Spielers (24.12.2026)

Anlass: Kurz vor dem Start mit leerem Spielstand auf einem deutschen Gerät durchgespielt (Bot, `tools/first_session.gd`), dazu alle Menüseiten so, wie sie nach zwei Siegen aussehen.

- **Ergebniskarte kürzer:** Neue Stufen stehen nur noch auf dem grünen Knopf, Tagesaufgaben in einer Zeile, Medaillen, Event und Bestenplatz zusammen in der letzten Zeile.
- **Fehler behoben – Zeilen fehlten auf der Ergebniskarte:** Die Karte rechnete beim ersten Messen mit einer viel zu großen Höhe der Stufenzeile und ließ deshalb Zeilen weg, die gepasst hätten. Zwei Tests sichern das ab, beide schlagen mit dem alten Code an.
- **Fehler behoben – Schmiede bei großer Schrift:** Der Hinweis „Wenig Schrott? …" brach nicht um und schob die ganze Seite nach rechts aus dem Fenster. Er erscheint nur mit wenig Schrott, deshalb war er mit den bisherigen Prüf-Spielständen nie zu sehen.
- **Layout-Prüfung mit neuem Spieler:** `tools/layout_check.gd -- new` öffnet jede Seite mit dem Stand nach zwei Siegen. Läuft jetzt auch auf GitHub (`destroy-everything-native.yml`).
- **Charaktersterne:** Sind genug Splitter da, zeigt das Menü es als nächstes Ziel, und die Belohnungsseite meldet „STERN BEREIT". Vorher stand der Knopf unbemerkt auf der Meisterschaftsseite. „Alle abholen" setzt keine Sterne, das bleibt eine eigene Entscheidung. Die Seite öffnet bei dem Charakter, bei dem es etwas zu tun gibt.
- **Namen:** Die Stufe eines Charakters heißt jetzt „Charakterstufe" statt ebenfalls „Heldenstufe". Der Menüknopf „Sammlung" heißt „Trophäen". Die Hilfe nennt bei den Minispielen Tower Defense statt Boss Rush. „1 Punkt verfügbar" statt „1 Punkte".
- **Spielstände:** kein neues Feld, nichts wird umgerechnet.
- **Nach einer Niederlage** (Bot, der die meisten Läufe verliert): Die Karte nennt Kampfkraft und Empfehlung und zeigt auf die Werkstatt. Namen neuer Modi stehen jetzt in voller Größe da, wenn Platz ist, mehrere neue Charaktere in einer Zeile.
- **Gerätetest:** Im Lauf 51556309399 kam auf einem von vier Geräten der Spielstand nicht aus der Android-Sicherung zurück. Der Emulator hatte seinen Test-Speicher nicht bereitgestellt („Transport error"), das Spiel war nicht beteiligt. Die Prüfung fordert den Speicher jetzt gezielt an, wiederholt eine gescheiterte Sicherung und nennt den Grund. Bestehen muss sie weiterhin.
- **Geprüft:** Spieltest 1570, Layout in drei Größen und beiden Sprachen, dazu mit neuem Spieler und mit dem Stand nach 450 Läufen, Sprachscan, Dauertest, Online-Gesamttest 50, Server 15/18/16/22, Web-Ausgabe mit Spielstand-Umzug 9/9. Der Durchlauf stammt von einem Bot, nicht von Menschen.

## Paket 103 · Schneller im Spiel: der erste Aufruf im Browser (24.12.2026)

Anlass: Das Spiel ist seit heute in der Fassung 1.0.0-beta.3 live. Nachgemessen, was ein neuer Besucher auf dem Handy erlebt.

- **Halber Download:** erster Aufruf 30,5 statt 57,8 MB. Bei 10 Mbit/s startet das Spiel nach 27 statt 50 Sekunden (Chromium, 390×780, gebremste Leitung, Server packt wie GitHub Pages). Die 323 Bilder wurden bisher verlustfrei eingebaut und waren dadurch dreimal so groß wie ihre Quelldateien (41,3 statt 14,6 MB). Jetzt WebP mit Qualität 0,9: Abstand zum bisherigen Bild im Mittel 40 dB, schlechtestes Bild 35,6 dB, Ränder unverändert. Die App wird um denselben Betrag kleiner.
- **Neue Bilder** bekommen diese Einstellung von selbst (`importer_defaults` in `project.godot`), ein Spieltest achtet darauf.
- **Fehler behoben – endloses Laden:** Brach die Verbindung mitten im Download ab, wartete die Seite für immer. Ursache ist Godots Ladedatei: Sie verschluckt den Abbruch, ihre eigenen vier Versuche greifen nie. `tools/finish_web_export.py` bessert das beim Bauen nach und bricht ab, falls eine neue Godot-Fassung dort anders aussieht. Klappt es auch nach vier Versuchen nicht, erscheint eine deutsche oder englische Meldung mit dem Knopf „Noch einmal laden".
- **Ladebalken** in den Farben des Spiels mit Prozentzahl. Vorher lag ein weißer Balken quer über dem Godot-Logo. Steht die Leitung 12 Sekunden still, sagt er „Warte auf Verbindung".
- **Vorschau beim Teilen:** Titel, Satz und Bild für Messenger (`deploy/web_head.html`, Bild aus der Webseite). Ob WhatsApp und andere es wirklich zeigen, lässt sich erst mit der veröffentlichten Seite prüfen.
- **App-Symbole** für Web und Android liegen nicht mehr zusätzlich in den Spieldaten.
- **Neue Prüfung:** `tools/web_first_load.js` (echter Browser, 30 Sekunden): Balken in vier Größen, stehende und abbrechende Leitung, Obergrenze 36 MB, Vorschau.
- **Spielstände:** kein neues Feld. Ein Browser mit der veröffentlichten Fassung wechselt auf diese, der Spielstand bleibt (`tools/web_update_check.js` 10/10).
- **Geprüft:** Spieltest 1571, Layout in drei Größen und beiden Sprachen, dazu mit neuem Spieler und mit dem Stand nach 450 Läufen, Sprachscan, Dauertest, Online-Gesamttest 50, Server 15/18/16/22, Web-Ausgabe: erster Aufruf 10/10, Update 10/10, Spielstand-Umzug 9/9.

## Paket 104 · Spielen im Handy-Browser: Drehen, App-Wechsel, zwei Finger (24.12.2026)

Anlass: Das Laden war geprüft (Paket 103), jetzt das Spielen selbst im echten Browser mit Fingereingabe. Betrifft nur die Web-Fassung, die App bleibt aufrecht. Version bleibt 1.0.0-beta.4.

- **Fehler behoben – Drehen bei offenem Fenster:** Ein offenes Fenster behielt seine alte Größe. Vom Hoch- ins Querformat lag der Schließen-Knopf außerhalb des Bildes, umgekehrt ragte das Fenster rechts hinaus. Betraf fast alle Menüfenster (30 bis 60 gemeldete Stellen je Durchlauf). Jetzt übernehmen Fenster, Garderobe und Upgrade-Karten sofort die neue Form.
- **Fehler behoben – andere App im Vordergrund:** Godot meldet dem Spiel im Browser nicht, dass der Tab verdeckt ist. Die Musik lief weiter, und nach der Rückkehr ging der Lauf ohne Vorwarnung los. Jetzt stoppt der Ton (`deploy/web_head.html`), und der Lauf wartet mit der Pausenkarte (`core/web_away.gd`), wie in der App. Auch beim Drehen des Handys wartet er.
- **Geprüft und in Ordnung:** Lenken mit einem Finger, Impuls und Sprint mit dem zweiten, in jeder Reihenfolge. Während der Abwesenheit geht keine Laufzeit verloren.
- **Neue Prüfungen:** `tools/layout_check.gd -- turn` öffnet jede Seite, dreht und misst dann (läuft auch auf GitHub). `tools/web_leave.js` prüft App-Wechsel und Drehen im echten Browser. Zwei Spieltests dazu.
- **Nicht geprüft:** ein echtes Handy, Safari auf dem iPhone. Dort kann der Ton nach der Rückkehr erst mit der ersten Berührung wieder einsetzen.
- **Spielstände:** kein neues Feld.
- **Geprüft:** Spieltest 1576, Layout in drei Größen und beiden Sprachen, dazu neuer Spieler, Stand nach 450 Läufen und beide Drehrichtungen, Sprachscan, Dauertest, Online-Gesamttest 50, Server 15/18/16/22, Web: erster Aufruf 10/10, Update 10/10, Spielstand-Umzug 9/9, App-Wechsel 8/8.
- **Gerätetest:** Lauf 51662736443 war auf einem von vier Geräten (Android 16) rot, „Bild kommt nicht zurück". Bild und Protokoll zeigen den Android-Startbildschirm: Android hat den Startbefehl vor der Home-Taste ausgeführt und das Spiel danach weggelegt. Der Test öffnet das Spiel jetzt in diesem Fall ein zweites Mal und zählt mit (höchstens 3 von 12). Ein schwarzes Bild im Vordergrund bleibt ein Fehler.

## Paket 105 · Live-Arena: Online-Mehrspieler in Echtzeit (24.12.2026)

Anlass: „Weitermachen auch online multiplayer". Die Live-Arena gab es nur als Versuch: 150 ms zwischen zwei Bildern, nur über eine Freundes-Lobby, kein Ergebnis, keine Belohnung. Betrifft nur die Online-Ausgabe. Version bleibt 1.0.0-beta.4.

- **Dauerverbindung** (`online/live.py`, `core/live_link.gd`): 20 Bilder pro Sekunde statt etwa 6. Bricht die Leitung ab, verbindet sich das Spiel selbst neu. Lässt ein Netz keine Dauerverbindung zu, läuft es mit normalen Anfragen weiter. Kein Zusatzpaket auf dem Server.
- **Eigene Figur ohne Verzögerung:** Das Spiel bewegt sie sofort, der Server bestätigt. Bei 150 ms Verzögerung mit Schwankungen liegt die Korrektur im Mittel unter 0,1 Pixel, der größte Ausreißer bei 11. Treffer entscheidet allein der Server.
- **Spielersuche:** Koop (startet ab zwei Spielern), jeder gegen jeden, 2 gegen 2. Die Seite zeigt, wie viele wirklich suchen, auch wenn es null sind. Es gibt keine erfundenen Mitspieler. Blockierte Spieler treffen nicht aufeinander. Koop geht auch allein.
- **Lobby mit Code:** fünf Zeichen, auch ohne Freundschaft. Zehn falsche Eingaben sperren für 15 Minuten. Nach dem Kampf ist die Lobby wieder da.
- **Kampf:** Deckung, Reparatur- und Kraftfelder, Schockwelle, Dash, Countdown. Koop mit fünf Wellen, vier Gegnerarten und Boss. Wer ausfällt, wird von Mitspielern zurückgeholt. Treffer, Explosionen und Bossangriffe haben Effekte und Töne.
- **Ergebnis:** Tabelle mit K.o., Schaden und Rettungen, dann „Nächste Runde" oder zurück zur Lobby.
- **Rangliste und Belohnung:** Punkte für die Woche nur aus der Spielersuche, damit sich Freunde keine zuschieben. Die ersten drei Arenen am Tag geben Münzen, die dritte dazu 2 Kristalle, egal ob gewonnen. Nichts davon ist käuflich.
- **Admin-Übersicht** zeigt laufende Arenen, Spieler darin und Suchende.
- **Balance Koop** (Bots, je 40 Läufe): schwach 0 % Siege (Welle 4–5), Gelegenheitsspieler 40–52 %, solide 92–97 %. Ein Kampf dauert 50 bis 134 Sekunden.
- **Last:** 64 Arenen mit 256 Spielern: im Mittel 21 ms je Schritt, schlechtester 37 ms, erlaubt sind 50.
- **Beim Prüfen gefunden und behoben:**
  - Lange Namen brachen in der Rangliste bei großer Schrift mitten im Wort um.
  - Wer über die Suche kam, sah bis zu einer Sekunde lang Mechs ohne Namen und Skin.
  - Auf einer verstopften Leitung wäre das Ergebnis nie angekommen.
  - Eine beschäftigte Datenbank hätte alle Arenen angehalten. Ergebnisse werden jetzt daneben gespeichert.
  - „database is locked" bei gleichzeitigen Anfragen auf dem lokalen Server (alter Fehler).
- **Neue Prüfungen:** `online/test_live.py` (echte Verbindungen), `tools/layout_check.gd -- online` (27 Online-Seiten mit Beispieldaten, läuft auch auf GitHub), Gesamttest mit zweitem Spieler, Leitungsabbruch und Belohnung. `tools/web_leave.js` und `tools/web_save_transfer.js` warten jetzt auf das Bild statt feste Zeiten ab, auf langsamen Rechnern schlugen sie sonst grundlos fehl.
- **Browser:** Web-Ausgabe über verschlüsselte Dauerverbindung gespielt: 20,7 Bilder pro Sekunde, Neuverbindung nach Abbruch. Einmalige Prüfung mit einem lokalen Zertifikat, nicht Teil der automatischen Tests.
- **Gerätetest:** Lauf 51682987776 war auf einem von vier Geräten rot, das Spiel war nach dem ersten Ladebild weg. 36 weitere Emulatoren haben den Grund gezeigt: Dem 16-KB-Emulator ging der Arbeitsspeicher aus, Android beendete dabei auch das Spiel (`LOW_MEMORY`). Für das Ereignis in Lauf 51685829160 steht das im Protokoll, für die früheren ist es wahrscheinlich. Das Spiel selbst belegt rund 215 MB. Der Emulator hat jetzt 6 statt 3 GB, und die Prüfung meldet jedes ungewollte Ende mit Androids Begründung. In Lauf 51687726263 lag auf Android 7 die Meldung über den Absturz einer anderen App über dem Spiel; solche Meldungen schließt die Prüfung jetzt. Schlusslauf 51689560785: 12 von 12 Geräten grün.
- **Bekannte Schwäche:** Wer das Spiel in der ersten Sekunde nach dem Antippen verlässt und sofort zurückkommt, kann ein schwarzes Bild sehen, bis er es noch einmal verlässt (1 von 40 Geräteläufen). Der Schutz aus Paket 97 greift erst, wenn die Engine läuft. Der Spielstand ist nicht betroffen.
- **Nicht geprüft:** echte Menschen, echte Handys, Mobilfunk, ein gehosteter Server.
- **Spielstände:** kein neues Feld.
- **Geprüft:** Spieltest 1593, Online-Gesamttest 70, Server 19/27/13/16/22/5, Layout in drei Größen und beiden Sprachen, dazu Kamera-Aussparung, Stand nach 450 Läufen und die Online-Seiten in fünf Formen, Sprachscan, Dauertest, Web-Ausgabe: erster Aufruf 10/10, Update 10/10, Spielstand-Umzug 9/9, App-Wechsel 9/9.

## Paket 106 · Server-Paket: Zuhause für den Mehrspieler (25.12.2026)

Anlass: „Weitermachen". Der Mehrspieler aus Paket 105 war fertig, hatte aber keinen Ort, an dem er laufen kann. Version bleibt 1.0.0-beta.4. **Gemietet oder veröffentlicht ist nichts.**

- **Fertiges Paket** (`online/host/`): Verschlüsselung (Caddy), Spielserver, Postgres und tägliche Sicherung in einem Ordner. Ein Befehl für alles: einrichten, starten, nachsehen, sichern, zurückspielen, aktualisieren, messen. Für einen neuen Mietserver gibt es einen Text, der alles selbst einrichtet (`cloud-init.yml`). Anleitung mit Kosten: `docs/11_SERVER.md`.
- **Sicherheitslücke geschlossen, bevor sie jemand treffen konnte:** Stand der Server hinter einem Vorschalt-Server auf derselben Maschine, hielt er jeden Besucher für „von hier". Das Dashboard wäre von außen erreichbar und die Grenze für neue Konten aus gewesen. Jetzt zählt die echte Adresse, und ein nicht angemeldeter Vorschalt-Server führt zu mehr Sperre statt zu weniger. Vercel war nicht betroffen.
- **Grenzen je Anschluss:** 30 Anmeldeversuche pro Minute, 40 Live-Verbindungen, 80 Anfragen pro Sekunde. IPv6 zählt je Haushalt (/64). Nur im Arbeitsspeicher, nichts wird aufgeschrieben.
- **Neustart ohne abgebrochene Kämpfe:** Der Server nimmt keine neuen Arenen mehr an, sagt das den Spielern und wartet, bis die laufenden zu Ende sind.
- **Update mit Rückfall:** sichert, baut, wechselt. Läuft die neue Fassung nicht, kommt die alte nach wenigen Sekunden zurück.
- **Zurückspielen:** zuerst in eine zweite Datenbank, eine kaputte Datei ändert also nichts. Seitdem gelöschte Konten bleiben gelöscht.
- **Überlast und Hänger:** Braucht ein Schritt zu lange, starten keine neuen Arenen. Ein Fehler beim Verschicken hält nicht mehr alle Arenen an, und ein stehender Server startet sich selbst neu. Nach einem Neustart stellen sich die Spieler für die Datenbank an, statt sie zu überrennen.
- **Dashboard:** Die Startliste prüft Sicherung und Live-Arenen selbst, die Übersicht zeigt die Auslastung.
- **Spiel:** Geht eine Arena durch einen Absturz des Servers verloren, sagt das Spiel es. Vorher sprang es kommentarlos zurück.
- **Fehler auf der Webseite behoben:** Wer gleich nach dem Tippen auf einen Reiter im Konto schrieb, dessen Eingaben löschte der nachkommende Seitenaufbau. Fiel auf, weil die Klickprüfung in einem von drei Läufen rot war.
- **Neue Prüfungen:** `online/test_gate.py` (17) und `online/host/check.py` (startet das ganze Paket, 40 Punkte). Beide laufen auf GitHub, das Paket mit dem neuesten Docker und mit dem aus Ubuntu 24.04.
- **Browser:** Web-Ausgabe durch das komplette Paket gespielt: 20,2 Schritte pro Sekunde, Neuverbindung nach Abbruch (einmalige Prüfung).
- **Nicht geprüft:** ein echter Mietserver, ein echtes Zertifikat, IPv6. Ein Alarm bei Ausfall fehlt noch.
- **Geprüft:** Spieltest 1595, Online-Gesamttest 70, Server 19/27/13/17/16/22/5 (SQLite und Postgres), Server-Paket 40, Webseite 20 in neun von neun Läufen, Dashboard 19, Online-Seiten in 360x640.
- **Spielstände:** kein neues Feld.

## Paket 107 · Vier Schauplätze und schnelle Zeichen in der Live-Arena (25.12.2026)

Anlass: „Weitermachen". Bisher gab es im Mehrspieler nur einen Platz, und Mitspieler konnten sich nichts mitteilen. Version bleibt 1.0.0-beta.4. **Veröffentlicht ist nichts.**

- **Vier Schauplätze, jeder mit eigenem Aufbau und eigener Gefahr:**
  - Schrottplatz: Deckung, wie bisher.
  - Magmaschmiede: Sechs Krater brechen paarweise aus, 1,1 Sekunden vorher erscheint ein roter Kreis. Das trifft alle, auch Gegner im Koop. Wer sie hineinlockt, spart Schüsse.
  - Frostgießerei: Schnee bremst auf 60 %, ein Dash nicht. Die Reparaturfelder oben und unten liegen mitten im Schnee.
  - Reaktorkomplex: Zwei Laufbänder tragen jeden mit, auch wer stillsteht.
- **Abwechslung:** Spielersuche und Alleinspielen nehmen möglichst einen Platz, den zuletzt niemand aus der Runde hatte. In der Lobby kann der Host einen aussuchen. Name und Hinweis stehen während des Countdowns im Bild.
- **Gerecht:** Jeder Platz sieht um 180 Grad gedreht gleich aus, kein Team startet im Vorteil. Ein Test prüft das, dazu freie Startpunkte und dass jede Ecke erreichbar ist, auch für den Boss.
- **Zeichen statt Chat:** „HALLO!", „HILFE!", „ZU MIR!", „STARK!" mit zwei Fingertipps. Sie erscheinen als Sprechblase über dem Mech, bei Mitspielern außerhalb des Bilds am Rand. Feste Wörter, also nichts zu moderieren. Alle zwei Sekunden eins, die Grenze setzt der Server.
- **Zwei neue Töne:** Ausbruch und Zeichen.
- **Ein Plan für beide Seiten:** Der Server schickt den Aufbau zu Beginn jeder Arena. Vorher stand er doppelt im Code. Die Bewegung im Spiel wird gegen aufgezeichnete Wege des Servers geprüft (`tests/arena_places.json`).
- **Balance Koop** (Bots, 460 Läufe je Platz): Gelegenheitsspieler gewinnen 40 bis 54 %, solide Spieler 90 bis 91 %, schwache nie. Die Frostgießerei war zuerst mit 65 % zu leicht. Dort bremst der Schnee Gegner jetzt nur halb so stark, und die Reparaturfelder brauchen 16 statt 14 Sekunden.
- **Verzögerte Leitung** (rund 150 ms Ping, je Platz ein Kampf): Das eigene Bild liegt im Mittel weniger als 0,1 Bildpunkte neben dem Server, in 95 % der Fälle unter 4.
- **Last:** 64 Arenen mit 256 Spielern auf allen vier Plätzen: im Mittel 13 ms je Schritt, schlechtester 22, erlaubt sind 50.
- **Spielstände:** kein neues Feld.
- **Beim Prüfen gefunden und behoben:** Im Browser meldete der Ladebalken manchmal noch einen Fortschritt, wenn das Ladebild schon weg war (Skriptfehler seit Paket 103, ohne Folgen im Spiel). `tools/web_first_load.js` löst den Fall jetzt bei jedem Lauf aus.
- **Browser:** Online-Ausgabe über eine verschlüsselte Dauerverbindung gespielt (Magmaschmiede): 20,4 Schritte pro Sekunde, Neuverbindung nach Abbruch. Einmalige Prüfung.
- **Nicht geprüft:** echte Menschen, echte Handys, Mobilfunk. Die Balance stammt von Bots, die neuen Töne sind gemessen, aber nicht von einem Menschen angehört.
- **Geprüft:** Spieltest 1602, Online-Gesamttest 73, Server 19/36/13/17/16/22/5, Online-Seiten in drei Größen und mit zwei Kamera-Aussparungen, Sprachscan Deutsch und Englisch, Webseite, Dashboard 19, Web-Ausgabe: erster Aufruf 10/10, Update 10/10, Spielstand-Umzug 9/9, App-Wechsel 9/9.

## Paket 108 · Sieben Instagram-Reels aus echtem Gameplay (25.12.2026)

Anlass: „Erstelle mir ein paar Teaser, Trailer und Gameplay-Videos mit allem Drum und Dran, so dass ich es nur noch posten muss auf Insta." Version bleibt 1.0.0-beta.4. **Veröffentlicht oder gepostet ist nichts.**

- **Sieben Reels** (1080x1920, 30 Bilder pro Sekunde): „Klein wird riesig", Boss-Teaser, Trailer, ein ganzer Lauf, „Welcher Skin?", drei Bosse, Tower Defense. Dazu sieben Titelbilder, ein Profilbild und fertige Texte mit je fünf Hashtags (`docs/social/INSTAGRAM.md`).
- **Alles aus dem Spiel selbst:** Ein Bot spielt nach den normalen Regeln, Musik und Geräusche stammen aus dem Spiel. Gezeigt wird nur, was in der veröffentlichten Offline-Fassung steckt: kein Mehrspieler, kein Kauf-Skin, kein Verweis auf den Play Store.
- **Wiederholbar:** `tools/reels/` nimmt auf, schneidet auf den Takt, mischt und prüft. Die Videos selbst liegen nicht im Repository.
- **Dabei gefunden und behoben:** Der deutsche Boss-Hinweis war im Spielfeld abgeschnitten („… IN BEWEGUN"). Er heißt jetzt „BOSS KOMMT • BLEIB IN BEWEGUNG", und zu lange Hinweise werden kleiner statt abgeschnitten.
- **Spielstände:** kein neues Feld.

## Paket 109 · Render vorbereitet, Google-Käufe eingebaut (25.12.2026)

Anlass: „Ja, bereite Render vor und bau danach die Google-Käufe ein." Version bleibt 1.0.0-beta.4. **Gemietet, veröffentlicht und verkauft ist nichts.**

**Render** (`docs/12_RENDER.md`)
- **Eine Datei für alles:** `online/render.yaml` beschreibt Server, Webseite, Dashboard und Datenbank in Frankfurt. Neue Fassungen gehen nur per Knopfdruck live.
- **Update ohne Rauswurf:** Render startet die neue Fassung neben der alten. Die alte merkt das jetzt, schickt wartende Spieler hinüber und lässt laufende Kämpfe zu Ende gehen.
- **Absturz gefunden und behoben:** Jede Anmeldung behielt 16 MB Speicher. Mit den 512 MB von Render wäre der Server nach rund 30 Anmeldungen abgestürzt. Jetzt braucht er mit 40 Spielern in zehn Live-Arenen rund 45 MB.
- **Abgewiesene Verbindungen behoben:** Der Server ließ nur fünf gleichzeitig ankommende Verbindungen warten, jetzt 256.
- **Datenbank entlastet:** Fertige Verbindungen werden wieder benutzt, statt jedes Mal neu geöffnet zu werden.
- **Besucher werden auch hinter Render unterschieden**, erfundene Adressen helfen nicht. Die Startliste im Dashboard zeigt, ob es klappt.
- **Prüfung:** `online/dev/render_check.py` spielt Render mit denselben kleinen Größen nach, samt Update mitten im Kampf (18 Punkte). Läuft auch auf GitHub.

**Käufe** (`docs/13_GOOGLE_KAEUFE.md`)
- **Im Shop:** Knopf mit dem echten Preis von Google, klare Zustände (ausstehend, wird geprüft, nicht verfügbar, nur in der App) und „KÄUFE WIEDERHERSTELLEN".
- **Bezahlt heißt bekommen:** Die Quittung wird so lange eingereicht, bis der Server sie bestätigt hat. Auch wenn die Bestellung verloren ging, das Angebot vorbei ist oder der Shop gerade zu hat.
- **Erstattungen:** Der Server fragt Google jede Stunde und nimmt erstattete Looks wieder weg.
- **Testkäufe** zählen nicht als Einnahme. Jede Google-Produkt-ID gehört zu genau einem Paket.
- **Getrennt gebaut:** Nur die Online-Ausgabe enthält den Baustein und die Kauf-Berechtigung.
- **Nebenbei:** Die fertige Android-App nimmt keine Server-Adresse mehr per Startoption an.

- **Geprüft:** Server-Tests auf SQLite und Postgres, die Nachbildung von Render, das Server-Paket, 15 Punkte Kaufablauf mit einem Ersatz für Google, sechs Android-Emulatoren (zwei davon mit dem Google-Baustein), beide AAB-Ausgaben. Der erste Lauf mit dem Baustein schlug fehl, weil Android die Test-Adresse nicht an das Spiel weitergab. Behoben und erneut geprüft.
- **Nicht geprüft:** Render selbst und ein Kauf bei Google. Beides braucht deine Konten.
- **Spielstände:** kein neues Feld.

## Paket 110 · Bessere Pakete, Battle Pass, Events und Aktionen (25.12.2026)

Anlass: „Bessere Pakete, Battle Pass, etc., Event-Pakete, Aktionspakete, Werbung etc." Version bleibt 1.0.0-beta.4. **Verkauft und veröffentlicht ist nichts.**

- **Neue Looks (30):** fünf Mech-Stile (Solar, Winter, Kirschblüte, Sommer, Halloween), sieben Explosionen, neun Laser, neun Auren. Alle mit eigener Zeichnung und Bewegung, ohne Text im Bild.
- **Sets:** Mech, Explosion, Laser und Aura im selben Stil, dazu ein Sammler-Paket. Jedes Set lässt sich im Shop in Bewegung ansehen. Der Preis der Einzelteile steht nur da, wenn das Set wirklich billiger ist.
- **Battle Pass:** Premium-Spur mit acht statt sechs Looks, der erste ab Stufe 1. Die Pass-Seite zeigt alle acht oben auf einen Blick, der Shop sagt, wie viele davon sofort dir gehören. Kein Ablaufdatum.
- **Event-Pakete:** hängen am Live-Event. Vier Vorlagen im Dashboard füllen alles aus. Zu jedem Event gibt es einen Laser als Geschenk.
- **Aktionen:** Preis für eine Zeit senken, höchstens 31 Tage. Ein durchgestrichener Preis erscheint nur, wenn er 30 Tage lang galt. Bei Google zählt nur, was Google wirklich weniger verlangt.
- **Werbung im Spiel:** eine ruhige Zeile im Hauptmenü für Geschenk, Event, Aktion oder Neues. Kein Fenster, weg nach dem ersten Ansehen, abschaltbar. Belohnungsvideos sind damit nicht gemeint und bleiben aus.
- **Nicht doppelt zahlen:** Wer ein Teil schon hat, sieht das und muss den Kauf noch einmal bestätigen.
- **„ANZIEHEN"** direkt am gekauften Set.
- **Bestehende Server** bekommen die neuen Angebote einmal dazu. Geänderte Preise und gelöschte Pakete bleiben, wie sie sind.
- **Offline-Ausgabe:** zeigt davon nichts.
- **Geprüft:** Spieltest 1616 Punkte, Online-Durchlauf 73, Kaufablauf 15, Dashboard 22, Server-Tests auf SQLite und Postgres, Layout in Deutsch und Englisch auf vier Bildschirmgrößen, Windows-, Android- und Browser-Bau, sechs Android-Emulatoren.
- **Nicht geprüft:** Aktionspreise bei Google selbst. Das braucht dein Play-Konto.
- **Spielstände:** kein neues Feld. Die Premium-Stufen haben sich verschoben, verkauft war davon noch nichts.

## Paket 111 · Videos auf Englisch (26.12.2026)

Anlass: „Teaser, Trailer und Gameplayvideos etc. bitte auf Englisch erstellen."

- **Alle sieben Reels, Titelbilder und Beitragstexte auf Englisch** (`docs/social/INSTAGRAM_EN.md`). Die deutschen Fassungen bleiben.
- **Neu aufgenommen, nicht überklebt:** Auch Menüs, Upgrades, Bossnamen und Schilder auf dem Spielfeld sind englisch.
- **Geprüft:** 24 Szenen laufen wie in der deutschen Fassung ab, alle Videos 1080x1920 mit 30 Bildern pro Sekunde, rund -14 LUFS, keine schwarzen Bilder. Jedes Video in Einzelbildern angesehen.
- **Wiederholbar:** `REEL_LANG=en` in `tools/reels/`.

## Paket 112 · World Eater in 3D (26.12.2026)

Anlass: „Eine 3D version bauen." Version bleibt 1.0.0-beta.4. Nicht veröffentlicht.

- **Ein Knopf „3D"/„2D"** oben links über der Vorschau, dazu ein Schalter in den Einstellungen. Ab Werk ist 2D eingestellt, 2D ist unverändert.
- **Dieselben Regeln:** `ui/arena_3d.gd` liest nur den laufenden Kampf (`core/world_eater.gd`). Der Spieltest vergleicht sechs Arenen mit und ohne 3D-Bild: gleicher Endstand.
- **Eigene Modelle, im Code gebaut** (`ui/models_3d.gd`, `ui/mesh_kit.gd`): Mech in vier Stufen und 22 Farbstilen, zehn Gegner, sieben Bosse, alle Objekte und Gebäude der sechs Gebiete. Keine fremden Dateien, keine zusätzliche Lizenz.
- **Bewegung:** Beine laufen, der Oberkörper zielt, Besiegte zerfallen in ihre echten Teile. Schatten, Feuer, Rauch, Funken, Laser, Blitze, Raketen, Meteore.
- **Lesbarkeit:** Warnflächen liegen am Boden, Namen, Balken und Zahlen bleiben flach, Häuser vor dem Mech werden durchscheinend.
- **Alle Modi von World Eater** nutzen dieselbe Ansicht. Tower Defense, Destroyer Rush, das klassische Spiel und die Live-Arena bleiben 2D.
- **Langsame Geräte:** weniger Auflösung, keine Schatten. „Partikel und Trefferanimationen" aus gilt auch hier.
- **Looks in 3D:** alle 15 Explosionen werfen eigene Formen (Eissplitter, Edelsteine, Fledermäuse, Blüten …), alle 18 Auren haben eine eigene Gestalt, Shiny ist ein Lichtband mit Sternen. Jede der sechs Ausrüstungen ist als Bauteil am Mech zu sehen (in 2D nur als Farbring). Ein Test prüft, dass kein Look ohne Form bleibt.
- **Spielstände:** ein neues Feld `view_3d` (Gerätesache, wandert nicht mit).
- **Android-Emulator, Befund:** die alte Grafiksoftware des Emulators (SwiftShader 4.0) zeichnet gar kein 3D der Engine, auch keinen einfarbigen Würfel. Der erste Test meldete trotzdem „bestanden", weil er das Upgrade-Fenster mitzählte. Jetzt schaut er nur auf die Arena, dazu gibt es ein Testgerät mit moderner Grafiksoftware (ANGLE), das 3D zeigen muss.
- **Rückfall:** bleibt das 3D-Bild leer, schaltet das Spiel selbst auf 2D und sagt es. Für 3D sind nur noch zwei Lichter reserviert statt 32 (weniger Last für den Grafiktreiber).

## Paket 113 · Tower Defense in 3D (27.12.2026)

Anlass: „Weitermachen." Version bleibt 1.0.0-beta.4. Nicht veröffentlicht.

- **Ein Schalter für beide Spiele:** Der Knopf „3D"/„2D" neben „Endlos", der Knopf in World Eater und der Schalter in den Einstellungen („World Eater und Tower Defense in 3D") sind dasselbe. Ab Werk bleibt 2D.
- **Dieselben Regeln:** `ui/tower_3d.gd` erbt von `ui/arena_3d.gd` und liest nur die laufende Runde (`core/tower_defense.gd`). Der Spieltest spielt alle sechs Karten mit und ohne 3D-Bild: gleicher Endstand.
- **Neue Modelle:** vier Türme in je drei Ausbaustufen (die Lichter am Sockel zeigen die Stufe), Eingangstor und Kern. Gegner und Bosse kommen aus World Eater.
- **Das ganze Spielfeld ist immer zu sehen,** im Hoch- und im Querformat. Der Test prüft Ecken und Bauplätze auf jeder Karte.
- **Tippen:** Der Finger wird auf den Boden umgerechnet, auf Höhe der Türme. Der Test trifft jeden Bauplatz.
- **Balken, Geld und Texte bleiben flach.** Geldbeträge, Wellenvorschau und Meldungen sind wie in 2D.
- **Leistung:** Bis zu 60 Gegner zugleich. Nur Bosse werfen echte Schatten, die anderen einen runden Fleck. Auf langsamen Geräten weniger Auflösung und keine Schatten.
- **Rückfall:** Zeichnet das Gerät kein 3D, wechselt das Spiel auf 2D und sagt es.
- **Weiter 2D:** Destroyer Rush, das klassische Spiel und die Live-Arena.
- **Nicht geprüft:** ein echtes Handy.

## Paket 114 · Mitten im Spiel: Kamera hinter dem Mech (27.12.2026)

Anlass: „Richtige 3D Perspektive, als wäre man im Spiel." Version bleibt 1.0.0-beta.4. Nicht veröffentlicht.

- **World Eater:** Die Kamera steht tief hinter dem Mech, mit Himmel, Horizont und Skyline rundum. Bei Dash und Overdrive weitet sich das Bild.
- **Steuerung folgt der Sicht:** Vorwärts ist, wohin man schaut. Seitlich drücken dreht, zurück läuft auf die Kamera zu. Ein zweiter Finger (oder die rechte Maustaste) schaut sich um. Die Regeln bekommen weiter nur eine Richtung (`_turned`).
- **Nichts greift unsichtbar an:** Nahe Gegner außerhalb des Bilds erscheinen als rote Pfeile am Rand. Die kleine Karte dreht sich mit.
- **Freie Sicht:** Was zwischen Kamera und Mech steht, wird durchscheinend. Am Arenarand rückt die Kamera näher und steigt.
- **Tower Defense:** Tiefe Kamera über dem Spielfeld. Ziehen verschiebt die Sicht, kurzes Tippen baut.
- **Drei Ansichten, ein Knopf:** 3D (mittendrin) → 3D von oben → 2D. Dazu ein zweiter Schalter in den Einstellungen. Neues Feld `view_chase` (Gerätesache). Ab Werk bleibt 2D.
- **Fehler behoben:** In Tower Defense meldete ein Finger sich doppelt (Berührung und nachgeahmte Maus). Ein Bauplatz wurde gewählt und sofort wieder abgewählt. Der Test tippt jetzt wie ein Handy.
- **Nicht geprüft:** ein echtes Handy.

## Paket 115: 3D randlos und neue Optik

- **Randlos:** In World Eater mit der Kamera im Spiel füllt die Arena während des Laufs den ganzen Bildschirm. Die Anzeigen liegen durchscheinend darüber. Startseite, Ansicht von oben und 2D bleiben im bisherigen Feld.
- **Kamera:** Der Mech bleibt auch in den Ecken der Arena mittig und steht im Querformat über den Knöpfen.
- **Welten** (`ui/scenery_3d.gd`, nur Shader, keine Dateien): eigener Himmel je Welt (Sonne, Mond, Wolken, Sterne, Polarlicht, Neonsonne), Boden mit Relief, Pfützen und leuchtenden Linien, Türme mit Fenstern und Leuchtkanten, Lavaberge, Eisberge, Suchscheinwerfer, Flugverkehr, Schnee, Glut und Staub.
- **Modelle:** Panzerfugen, Kratzer und Spiegelung des Himmels. Der Mech hat Düsen, die im Lauf und beim Dash länger werden, und beleuchtet seine Umgebung.
- **Explosionen:** Bodenring, Lichtstreifen und herabregnende Glut. Das Leuchten am Bildrand ist im Vollbild ein weicher Verlauf.
- **Schwache Geräte:** Die Bildschärfe sinkt schrittweise bis 60 %. Im Sparmodus entfallen Wolken, Pfützen, Kratzer, Schatten und Schwebeteilchen.
- **Einstellungen:** Der Schalter für die Kamera erscheint nur, wenn 3D an ist. Vorher schob er "Spielstand mitnehmen" nach unten; dadurch schlug die Geräteprüfung auf vier Geräten fehl.
- **Nicht geprüft:** Tempo und Wärme auf einem echten Handy.

## Paket 116: Tower Defense randlos

- In Tower Defense mit der Kamera auf dem Spielfeld füllt das Bild während der Runde den ganzen Bildschirm. Anzeigen und Knöpfe liegen darüber, oben und unten ist das Bild abgedunkelt.
- Tippen und Ziehen rechnen den Finger auf das große Bild um. Im Querformat steht die Kamera tiefer, damit der Kern über den Knöpfen liegt.
- Auswahl der Karten, Ansicht von oben und 2D bleiben unverändert.

## Paket 117: Kamera-Regie in World Eater

- **Start:** Die Kamera fliegt in 1,5 s um den Mech. Wer sofort steuert, bekommt die normale Sicht früher. Die Richtung des Sticks bleibt immer gleich.
- **Boss:** Er stürzt vom Himmel und schlägt mit Ringen und Staub ein. Die Regeln setzen ihn wie bisher sofort, nur das Bild fällt 0,7 s lang nach.
- **Boss-Sieg:** 2,4 s Zeitlupe mit Lichtsäule, Trümmern und Kameraschwenk. Vorher verschwand der Boss im letzten Moment ohne Explosion, weil der Lauf dann schon beendet war, und ein weißer Blitz verdeckte das Bild.
- **Evolution:** Die Kamera geht kurz zurück.
- Mit abgeschalteten Effekten entfällt das alles. In 2D und in der Ansicht von oben gibt es keine Kameraflüge.

## Paket 118: Mech in 3D im Menü und in der Garderobe

- `ui/showroom_3d.gd` nutzt dieselben Modelle, Auren und Explosionen wie die Arena. Es gibt keine eigenen Regeln.
- **Garderobe und Online-Shop:** Der Mech dreht sich auf einem Podest, schießt mit dem gewählten Laser und sprengt Kisten mit der gewählten Explosion. Ziehen dreht ihn. Alle paar Runden zeigt er eine andere Ausbaustufe.
- **Hauptmenü:** Der eigene Mech kämpft in 3D gegen den Boss einer freigeschalteten Welt, alle 16 s gegen einen anderen.
- Beides gibt es nur, wenn 3D in den Einstellungen an ist. Sonst und auf Geräten ohne 3D bleiben die bisherigen Bilder.

## Paket 119: Auswertung, Serverzustand und Buchhaltung im Admin-Bereich

- **Auswertung** (`online/admin_stats.py`, `online/admin/stats.js`): 7, 30 oder 90 Tage mit Vergleich zum Zeitraum davor. Neue und aktive Spieler, Umsatz, Käufer, Rückkehr nach 1, 7 und 30 Tagen, Käufe je Paket.
- Umsatz zählt nur von Google bestätigte Käufe, vor Googles Anteil und Steuern. Testkäufe zählen nicht mit.
- **Server:** Laufzeit, Größe und Antwortzeit der Datenbank, letzte Sicherung, gesperrte Anmeldungen, Auslastung der Live-Arena.
- **Käufe:** Monatsexport als Tabelle für die Buchhaltung, mit Erstattungen als Minusbetrag und ohne Spielernamen. Jeder Export steht im Protokoll.
- Alle drei Bereiche brauchen die Rolle `admin`.

## Paket 120: Live-Arena in 3D

- `ui/live_3d.gd` zeichnet den Multiplayer-Kampf mit den Modellen, Explosionen und Auren der Arena. Es ist nur das Bild: Regeln, Treffer und Punkte entscheidet weiter der Server, am Protokoll ändert sich nichts.
- Alle vier Schauplätze mit Deckung, Schnee, Förderbändern, Schloten und Abholplätzen. Jeder Mech trägt seinen eigenen Skin, Laser und seine Aura.
- Die Kamera folgt dem Mech, dreht sich aber nicht. So bleibt das Lenken gleich, und im Duell sieht niemand durch Drehen mehr als der andere.
- Der Schalter in den Einstellungen heißt jetzt „3D-Grafik“, weil er für alle Spiele, das Menü und die Garderobe gilt.
- Namen, Lebensbalken, Zahlen und Zeichen bleiben flach und lesbar. Der 3D-Schalter und der Rückfall auf 2D gelten wie überall.

## Paket 121: Live-Arena im Vollbild (1.0.0-beta.5)

- In 3D füllt der Kampf den ganzen Bildschirm, auch hinter Kamera-Aussparung und Gestenleiste. Punkte, Balken und Knöpfe liegen darüber, oben und unten ist das Bild abgedunkelt.
- Der rote Rand bei Treffern läuft um den ganzen Bildschirm. In 2D bleibt alles wie vorher.
- Neue Versionsnummer, weil beta.4 (13) veröffentlicht ist: beta.5 (14).

## Paket 122: 3D überarbeitet

Anlass: „3D-Modus ist kacke", gemeint war: überarbeiten.

- **Steuerung in World Eater:** Der Mech läuft dorthin, wohin der Finger zieht, wie in 2D. Vorher drehte seitliches Ziehen die Sicht. Jetzt folgt sie nur noch langsam. Ein zweiter Finger schaut sich um.
- **Kamera:** höher, mit engerem Blickwinkel, ohne Wippen bei jedem Schritt. Sie rückt mit der Größe des Mechs ab: vorher war MK1 winzig und MK4 verdeckte die Gegner. Ein Test hält den Mech bei jeder Größe zwischen 7 und 27 % der Bildhöhe.
- **Größe:** Kleine Mechs und Gegner werden etwas größer gezeichnet. Trefferflächen und Regeln sind unverändert.
- **Boden:** ruhiger und dunkler als die Figuren, ohne grelle Spiegelungen und schwarze Pfützen. Magma ist nicht mehr einfarbig orange.
- **Aufgeräumt:** Ringe nur noch unter Dingen in der Nähe, Treffer färben Gebäude nicht mehr weiß, Overdrive überstrahlt Mech und Bildrand nicht mehr. Meldungen wie „EVOLUTION" stehen oben neben der Karte.
- **Nicht geprüft:** ein echtes Handy.

## Paket 123: 3D-Arena als eigener Modus

Anlass: „Mir geht es um die Steuerung und Kamera Bewegung, ansonsten 3D so komplett raus und als eigenen Modi bauen".

- 3D ist aus allen bestehenden Modi, dem Menü, der Garderobe und der Live-Arena entfernt. Die 3D-Arena ist ein eigener Modus mit den Regeln von World Eater (Minispiele).
- Linker Daumen läuft, rechter Daumen dreht die Sicht. Die Kamera bewegt sich nie von selbst. Drehgeschwindigkeit in der Pause einstellbar.

## Paket 124: Block-Stadt

Anlass: „Bau mir aus dem 3D destroy all eine realistischere GTA, Minecraft, Fortnite, CS:GO Variante", dazu „Dragonball und Tekken noch vergessen".

- **Eigenes Spiel:** Figuren, Waffen, Namen, Texturen und Stadt sind selbst gebaut, nichts stammt aus den genannten Spielen.
- **Regeln** (`core/city_fight.gd`): du gegen 14 Computer-Kämpfer (so beschriftet), Zone mit fünf Stufen, der Letzte gewinnt.
- **Stadt** (`core/block_world.gd`): 144 x 40 x 144 Blöcke zu einem Meter, bei jeder Runde neu verteilt. Alles außer dem Fels unten ist zerstörbar, und was auf nichts mehr steht, stürzt ein.
- **Waffen:** Pistole, Gewehr, Schrotflinte, Raketenwerfer mit Magazin, Nachladen, Streuung, Rückstoß und Kopftreffern. Sicht über die Schulter oder aus den Augen.
- **Nahkampf:** Schlagfolge, Tritt, Aufwärtshaken aus dem Sprung, Blocken. Der letzte Schlag schleudert Gegner durch Wände.
- **Energie:** aufladen, fliegen, Energiekugeln, großer Strahl, starke Form auf Zeit.
- **Bauen:** Wand, Rampe, Boden, Block aus Material, das zerstörte Blöcke liefern. **Autos:** einsteigen, fahren, rammen, sie können explodieren.
- **Steuerung:** links laufen, rechts umsehen, die Sicht dreht sich nie von selbst (nur der Rückstoß hebt sie leicht). Der Daumen auf dem Feuerknopf zielt mit. Am Rechner Maus und Tastatur.
- **Bild** (`ui/city_blocks.gd`, `ui/city_3d.gd`): Oberflächen aus `tools/make_city_textures.py`, Stücke von 16 Blöcken, im Hintergrund neu gebaut. Schwache Geräte bekommen weniger Bildpunkte, dann keine Schatten.
- **Spielstand:** neues Feld `city` (Spiele, Siege, bester Platz, meiste K.o.). Alte Spielstände bleiben lesbar.
- **Start:** Vor dem Bauen der Stadt prüft das Spiel mit einer roten Probefläche, ob das Gerät 3D zeichnet; wenn nicht, geht es mit einer Meldung ins Menü zurück. Oberflächen, Schatten und Licht werden hinter der Ladeseite vorbereitet.
- **Nicht geprüft:** ein echtes Handy (Tempo, Wärme, Gefühl). Es gibt keinen Mehrspieler in der Stadt.

## Paket 125: Block-Stadt mit Verkehr und Tageszeiten

- **Tag, Abend, Nacht:** jede Runde würfelt die Tageszeit. Nachts leuchten Laternen, Fenster, Leuchtreklamen und Scheinwerfer. Eine zerstörte Laterne ist aus.
- **Verkehr:** sieben Autos fahren von selbst auf der rechten Spur, biegen ab und halten vor Leuten, Autos und Trümmern. Man kann sie übernehmen. Nach einem Treffer rasen sie davon. Steht lange etwas im Weg, bleibt ein Auto stehen und gilt als geparkt.
- **Zusammenstöße:** Autos fahren nicht mehr durcheinander hindurch, das getroffene wird weggeschoben, beide nehmen Schaden.
- **Schwierigkeit:** leicht, normal, schwer (Belohnung x0,6 / x1 / x1,5), auf der Startseite wählbar und im Spielstand gemerkt. Alte Spielstände bekommen „normal".
- **Fairer Start:** kein Gegner beginnt näher als rund 20 Meter, und sechs Sekunden lang greift dich niemand an, außer du beginnst selbst.
- **Bild:** neue Figuren mit Anzug, Panzerplatten, Rückendüsen und Visier; Leuchtreklamen und Lüfter auf Dächern. Ferne Figuren werfen keinen Schatten mehr.
- **Nicht geprüft:** ein echtes Handy.

## Paket 126: Block-Stadt mit vier Modi

- **Letzter steht** (wie bisher), **Team 5 gegen 5** (bis 20 K.o. oder 4 Minuten, nach 3 Sekunden zurück am eigenen Ende der Stadt, keine Treffer im eigenen Team), **Duell** (Fäuste und Energie, zwei Runden gewinnen, der Computer-Gegner deckt sich und setzt den großen Strahl ein), **Frei bauen** (keine Gegner, kein Ende, keine Belohnung).
- Alle Mitspieler und Gegner sind Computer-Kämpfer und werden so genannt.
- Startseite mit Modus-Wahl; Steuerung auf einer eigenen Seite. SPIELEN bleibt beim Wechsel an derselben Stelle.
- Eigene Klänge für Pistole, Gewehr, Schrot, Rakete, Nachladen, Schritte, Motor und Hupe (`tools/sfx_gen.py`).
- Spielstand: `city` um `mode`, `team_wins`, `duel_wins` ergänzt; alte Stände werden aufgefüllt.

## Paket 127: Block-Stadt, neue Grafik

Anlass: „Grafik geht besser und krasser".

- **Licht:** kräftigere Sonne, Sonnenstrahlen bei Gegenlicht, Leuchten um Reklame, Feuer und Laternen, Farbabstimmung und Schärfe über das fertige Bild (`FINISH` in `ui/city_3d.gd`).
- **Oberflächen:** nasse Straßen mit Pfützen und Lichtspiegelung am Abend und in der Nacht, Schmutzläufe an Wänden, Fenster mit gespiegeltem Himmel, Wolken und Häusern, Gras aus einzelnen Halmen im Wind.
- **Effekte:** Explosion mit Feuerball, Staubwand, Funken, Trümmern, Ring und Druckwelle, die das Bild verbiegt; großer Strahl mit zwei Windungen, Ringen und Blitzen; Aura aus Flammen; Mündungsfeuer als Stern; Staub unter Füßen und Reifen; weiche Schatten am Boden.
- **Figuren:** kräftigere Beine, runde Schultern, goldene Kanten, Kampfhaltung im Stand, wehender Schal. Nachts eine helle Kante, damit Gegner sichtbar bleiben.
- **Schwache Geräte:** erst etwas weniger Bildpunkte, dann kein Leuchten und keine Strahlen, dann noch weniger Bildpunkte, zuletzt keine Schatten.
- „Weniger Effekte" schaltet Druckwellen und Sogunschärfe ab.
- **Nicht geprüft:** ein echtes Handy. Das neue Bild kostet mehr Rechenzeit der Grafikeinheit als das alte.
- **Querformat:** Die Stadt dreht das Handy beim Öffnen ins Querformat und beim Verlassen zurück ins Hochformat; der Rest des Spiels bleibt hoch. Im Browser entscheidet, wie das Handy gehalten wird, beides funktioniert.
- **Behoben:** Nach dem Verlassen der Stadt blieb das Menü auf dem Handy verkleinert (Maßstab vom Querformat). Der Spieltest und die Geräteprüfung achten jetzt darauf; die Geräteprüfung lässt nur noch gut 1 % Abweichung zu.

## Paket 128 – Zwei getrennte Spiele, Vorbereitung der Veröffentlichung (28.12.2026)

Anlass: „alles für Release und live veröffentlichung vorbereiten" und „es sind zwei getrennte spiele".

- **Die Block-Stadt ist jetzt ein eigenes Spiel** (`casual-games/block-city`, „Block City") mit eigener App, eigenem Spielstand und eigenem Store-Eintrag. Aus Destroy Everything ist sie entfernt, samt ihren acht Klängen und dem Feld `city`. Sie war hier nie veröffentlicht, kein veröffentlichter Spielstand verliert etwas.
- **Destroy Everything** behält die 3D-Arena (Minispiele). Die Geräteprüfung öffnet sie jetzt über das Menü.
- Store-Texte, Versionshinweise, Fragebögen und Datenschutz auf 1.0.0-beta.5, Store-Bilder neu aufgenommen.
- Die Webseite baut beide Spiele, Block City liegt unter `/block-city/`. Veröffentlicht wird sie weiter nur von Hand.
