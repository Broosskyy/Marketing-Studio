# Technische Architektur für Rollenspiel und MMORPG

> **Archiv.** Abgelöst am 24. Dezember 2026 durch [MULTIVERSE_MULTIPLAYER_ARCHITECTURE.md](../MULTIVERSE_MULTIPLAYER_ARCHITECTURE.md). Der Text bleibt unverändert als Vorgeschichte.

Stand: Vorschlag. Was vorhanden ist, steht jeweils dabei.

## Ausgangslage

| Teil | Umfang | Eignung für den Ausbau |
|---|---|---|
| `Core` (ohne Unity) | 47 Dateien: Regeln, Kampagne, Gegenstände, Talente, Netzwerk, Konten, Handel | sehr gut, sauber getrennt und getestet |
| `Runtime` (Unity) | rund 110 Dateien: Held, Gegner, Welt, Oberfläche | Umfang gut, aber stark verflochten. `Game.Hero` wird überall direkt angesprochen |
| `Art` (Python) | 66 Generatoren | Stärke des Projekts, siehe [ASSET_PRODUCTION_PIPELINE.md](../ASSET_PRODUCTION_PIPELINE.md) |
| Inhalte | alles unter `Resources`: 434 Modelle, 562 Texturdateien, 237 Klangdateien, zusammen rund 500 MB | Grenze erreicht. Unity packt alles in jeden Build, Nachladen einzelner Welten geht so nicht |
| Netzwerk | eigener Server für Räume bis 24 Körper | gute Grundlage für Kämpfe in Räumen, **keine** offene Welt |

## Fünf Entscheidungen, die jetzt teure Umbauten später vermeiden

### 1. Eine Bewegung statt zwei

Heute gibt es **zwei getrennte Bewegungsprogramme**: `Player/HeroMotor.cs` für das eigentliche Spiel und `Core/Net/Mover.cs` für den Online-Modus. Fliegen, Klettern, Ausweichen und Verwandlungen gibt es nur im ersten. Bliebe das so, müsste jede Bewegung aus Phase 1 später ein zweites Mal gebaut werden.

**Vorschlag:** Die neue Bewegung entsteht als Regelkern in `Core/Motion`: Eingabe und Zustand hinein, neuer Zustand heraus, ohne Unity-Aufrufe außer einer schmalen Abfrage für Kollisionen. Unity zeigt nur an, was der Kern sagt. Das ist die wichtigste einzelne Weiche in diesem Plan.

### 2. Figuren als Daten

```
Body      Skelettfamilie, Größe, Kapsel, Masse, Kamera, Bewegungsprofil, Griffprofil
Class     Rolle, Talentbaum, erlaubte Waffenarten
Form      Body + Fähigkeiten + Vorgang der Verwandlung + Porto + Ausrüstungsprofil
Loadout   Ausrüstung je Platz
Actor     Body, Class, höchstens eine aktive Form, Loadout, Zustand
```

Heute sind Körper und Anzug fest in `Suit.cs` und `Hero.cs` eingebaut (`enum Form { Civilian, Suit, Overdrive, Ascended }`). Diese vier Zustände werden die ersten vier Datensätze, ohne sich im Spiel zu ändern. Erst danach kommt eine neue Form dazu.

### 3. Fähigkeiten als Bausteine

15 Kräfte sind heute eigene Klassen. Neue Fähigkeiten bestehen aus **Auslöser, Ziel, Wirkung, Darstellung**. Wirkung ist Regelkern, damit ein Server sie rechnen kann, Darstellung ist Unity. Bestehende Kräfte bleiben und werden nur umgestellt, wenn man sie ohnehin anfasst.

### 4. Welten als Pakete

- Jede Region bekommt ein eigenes Datenpaket: Aufbau, Modelle, Licht, Klang, Aufgaben.
- Weg: Addressables für alles Neue. Die vorhandenen Inhalte ziehen gebietsweise um, `Kit.Spawn` bleibt als einzige Stelle zum Laden und verbirgt den Unterschied.
- Region ist zugleich Einheit für Speicherbudget, Test und später Server.

### 5. Stabile Kennungen und Spielstände

- Gegenstände, Formen, Aufgaben und Bewohner haben feste Kennungen, die nie neu vergeben werden.
- Der Spielstand hat bereits eine Versionsnummer (3) und Reparaturen. Neu ist ein **Archiv alter Spielstände**, das jeder Build laden muss.
- Einzelspieler- und Online-Fortschritt bleiben getrennt, wie heute.

## Schnittstellen für parallele Arbeit

| Bereich | Liefert | Darf nicht anfassen |
|---|---|---|
| Figuren | `Body`-Datensatz, Modell, Skelettkarte, Griffpunkte | Bewegungscode |
| Animation | Clips je Skelettfamilie mit Geschwindigkeit, Fußkontakten, Ereignissen | Modelle |
| Waffen | `Grip`-Datensatz, siehe [WEAPON_GRIP_AUDIT.md](../WEAPON_GRIP_AUDIT.md) | Haltung im Code |
| Licht | Lichtplan je Region und Raum | Belichtung in Missionen |
| Welt | Regionspaket mit Ankern | gemeinsame Baustein-Bibliothek ohne Absprache |
| Oberfläche | Ansichten, die nur lesen und Befehle senden | Spielregeln |
| Klang | Ereignisnamen, Lautheit nach Tabelle | Auslöser im Code |
| Netzwerk | Regelkern, Pakete, Server | Unity-Objekte |
| Android | Profile, Berührung, Budgets | eigene Spielfassung |
| Produktion | Generatoren, Prüfsummen | fertige Dateien von Hand |
| Prüfung | Messteile, Referenzbilder, Schwellen | Schwellen ohne Begründung lockern |

## Rollenspiel-System

| Thema | Vorhanden | Ziel |
|---|---|---|
| Stufe | 1 bis 50 | bleibt, 50 = Ende der ersten Kampagne |
| Talente | 27 Talente in drei Wegen, alle regulär erreichbar | werden der Baum der Klasse *Kurier* |
| Klassen | keine | zunächst **vier**: Wächter, Klinge, Weber (Magie), Techniker. Je zwei Spezialisierungen |
| Kräfte | 15, frei belegbar auf Plätze | bleiben als Kurier-Kräfte, neue je Klasse |
| Ausrüstung | 14 Gegenstandsarten, 6 Seltenheiten | zusätzlich 9 sichtbare Körperplätze, Schild, Schmuck |
| Sets | keine | erst ab Phase 5, höchstens 2 und 4 Teile |
| Berufe | Werkbank und Terrassen-Rezepte | Sammeln: Kräuter, Erz, Fang. Fertigen: Schmied, Schneider, Mechaniker, Alchemist |
| Ansehen | Beziehungen zu Rook, Teo und Ondra | zusätzlich je Fraktion |
| Gruppeninhalte | Brandung online (4 Personen) | Verlies für 1 bis 4, Raid für 8 nach belegter Serverlast |
| Begleiter | einer (Motte) | Begleiter und Reittiere auf Skelett V |

**Freischaltung in kleinen Schritten:** Ein System erscheint in Menü und Anzeige erst, wenn es zum ersten Mal gebraucht wird. Berufe also ab Harrenmark, nicht in der ersten Stunde.

**Prüfregel:** Jeder Fortschritt muss einmal von einem Testspieler **ohne zugewiesene Punkte oder Gegenstände** erreicht werden.

## Kampfregeln, gemeinsam für alles

- Eine Schadensformel im Regelkern: Grundwert × Fähigkeit × Schwachstelle × Rüstung. Obergrenzen je Quelle.
- Sechs Schadensarten statt einer je Element: Wucht, Schnitt, Geschoss, Hitze, Kälte, Geist. Alles andere ist Darstellung.
- Vier Zustände, die jeder versteht: *gebremst, gebunden, entflammt, offen* (nimmt mehr Schaden).
- Jeder Angriff hat Ankündigung, Treffer und Erholung mit festen Mindestzeiten. Farbe und Klang der Ankündigung sind in allen Welten gleich.
- Rollen durch Fähigkeiten, nicht durch Zwang: Allein trägt jede Klasse genug Heilung und Schutz.

## Von Räumen zur offenen Online-Welt

| Schicht | Aufgabe | Stand |
|---|---|---|
| Gateway | Anmeldung, Version, Verteilung | Anmeldung im Server vorhanden, keine Verteilung |
| Region-Server | eine Region oder Kopie, 30 Schritte je Sekunde | fehlt |
| Raum-Server | Arena, Verlies, Rennen, 60 Schritte je Sekunde | **vorhanden**, bis 24 Körper, lokal gemessen |
| Sichtbarkeit | nur Nahes und Sichtbares senden | fehlt, heute bekommt jeder alles im Raum |
| Übergabe | Wechsel zwischen Regionen ohne Verlust | fehlt |
| Konten und Handel | doppelte Buchung, Wiederholungsschutz | **vorhanden** als Journal auf einer Platte, für mehrere Server braucht es eine Datenbank |
| Betrieb | Überwachung, Sicherung, Moderation | fehlt |

**Größenordnung, bewusst klein:** Ziel der ersten offenen Zone sind 40 Personen in einer Kopie von Harrenmark. Mehr wird erst geplant, wenn das gemessen ist. Einzelheiten in [MULTIPLAYER_AND_CROSSPLAY.md](MULTIPLAYER_AND_CROSSPLAY.md).

## Aufräumen, das dazugehört

`Runtime` enthält viele Zeilen mit mehreren hundert Zeichen, in denen ganze Abläufe stehen. Das erschwert Durchsicht und paralleles Arbeiten. Regel: **Wer eine Datei fachlich ändert, bringt sie in lesbare Form.** Kein eigenes Großprojekt dafür.
