# 02 · Gesamtkonzept Destroy Everything

## Leitidee

**Zerstören → wachsen → stärker zurückkommen.**
Jede Runde beginnt klein und endet in einem Zerstörungsrausch. Zwischen den Runden wächst ein dauerhaftes Arsenal aus Helden, Ausrüstung, Basis und Forschung. Beide Ebenen bleiben getrennt: Die Runde muss sich immer wie ein Neustart von klein auf anfühlen.

Zielgruppen:
- **Kurzspieler (2–5 Min.):** World-Eater-Runde, Rush, Daily.
- **Sammler/Farmer (Wochen bis Monate):** Helden, Ausrüstung, Basis, Welten, Erfolge.
- **Wettkampfspieler:** Ranked World Eater, PvP, Gildenwettbewerbe, alles ohne Kaufvorteile.

## Zwei Fortschrittsebenen (verbindliche Regel)

| | Temporär (pro Runde) | Permanent (Konto) |
|---|---|---|
| Was | Masse, Größe, MK-Stufe, Runden-Upgrades, Fusionen, Energie | Helden, Heldenlevel/Sterne, Ausrüstung, Talente, Werkstatt, Basis, Forschung |
| Reset | Bei Rundenende | nie |
| Einfluss | groß: von Kiste zu Gebäude zu Festung | begrenzt: **höchstens ~+60 % Startstärke im Endgame** |
| Ranked/PvP | gilt | **aus** (normierte Werte) |

Damit bleibt das Wachstum innerhalb der Runde immer das Herzstück, egal wie stark das Konto ist.

## Spielmodi: wenige, klar unterschiedliche

Prüfregel: Ein Modus braucht eine eigene Frage, die er beantwortet. Varianten teilen eine technische Basis (`core/world_eater.gd`, Modus = Regelsatz).

| Gruppe | Modus | Identität | Status → Plan |
|---|---|---|---|
| **World Eater** (Kern) | Standard | 90-s-Arena, Boss, Belohnung | ✅ bleibt |
| | Adventure | Weltkarte mit Kapiteln: Gebiete freischalten, 3 Sterne pro Level | ❌ V1.30, ersetzt Expedition 3/5 |
| | Endless | wie weit kommst du? | ✅ |
| | Survival | Wellenverteidigung 180 s | ✅ |
| | Hardcore | ein Leben, keine Revives, doppelte Beute | ❌ V1.30, Regelflag |
| | Boss Hunt | nur Bosse, Bossmaterialien farmen | ❌ V1.30, ersetzt Boss Rush langfristig |
| | Farming | entspannter Ressourcenlauf ohne Boss, gezielte Materialien | ❌ V1.40 |
| | Sandbox | ohne Zeit/Tod, Zerstörung pur, kein Lohn | ❌ V1.90, sehr günstig |
| | Koop | 2–4 Spieler, eine Karte | ❌ V1.70 |
| | Ranked | Tagesseed, normierte Werte, serververifiziert | 🟡 Daily Endless ist die Vorstufe, V1.60 |
| **Arcade** | Classic | Klick-Idle-Zerstörung, Prestige | ✅, wird zur „Factory“-Säule (V1.80) |
| | Rush / Daily Rush | 45–55 s Highscore | ✅ |
| **Online** | Duell (rundenbasiert) | Taktik 1v1 | ✅ lokal |
| | FFA, Koop-Arena, 2v2 TDM | Echtzeit-Arena | ✅ lokal (WebSocket, Paket 105) |
| | Domination | Zonen halten 3v3 | ❌ V1.60, nutzt Stationslogik |
| | Dungeons / Raids | Koop-PvE mit Bossmechaniken | ❌ V1.70 |
| | Guild Wars | wöchentlicher Gildenpunktewettbewerb | ❌ V1.70 |
| | Battle Royale | 16+ Spieler, schrumpfende Zone | ❌ nicht vor V2.x: Serverkosten und Matchmaking zu teuer für den Nutzen |

**Gestrichen bzw. zusammengelegt:** Expedition 3/5 → Adventure; Boss Rush → Boss Hunt; Daily Rush + Daily Endless → „Tägliche Herausforderungen“ (ein Menüpunkt, zwei Einträge).
**Ergebnis:** 13 Modi bzw. Varianten, innerhalb des Ziels von 12–16.

## World Eater: Ausbau

- **Materialien und Widerstand:** Holz, Metall, Beton, Kristall, Energie. Jedes Material hat einen Widerstand und eine Schwäche, z. B. Frost gegen Metall und Feuer gegen Holz. Das zeigt sich durch Farbe und Splitter.
- **Kettenreaktionen:** Explosive Objekte (Fässer, Tanks, Reaktorkerne) lösen Flächenschaden aus, Gebäude stürzen auf Nachbarn.
- **Größenstufen der Zerstörung:** Kleinkram → Fahrzeuge → Gebäude → Industrieanlagen → Festungen → Megastrukturen (Endless und späte Welten).
- **Geheimnisse:** versteckte Tresore, seltene „goldene“ Gegner, Easter-Egg-Räume.
- **Zufallsherausforderungen pro Runde:** „Zerstöre 3 Tanks in 10 s“, Bonusbelohnung.
- **Schwierigkeitsgrade:** Normal, Expert (vorhanden), Nightmare (Endgame, Weltstufe 3).
- **Build-Entscheidungen:** Das bestehende Upgrade- und Fusionssystem wird um Element-Upgrades (Feuer, Frost, Elektro, Gravitation) erweitert. Kombinationen ergeben Fusionen, z. B. Frost + Elektro = Supraleiter-Kette.

## Welten (vereinheitlicht für alle Modi)

| # | Welt | Status | Identität | Zerstörungsstufe | Ressource |
|---|---|---|---|---|---|
| 1 | Schrottplatz | ✅ | Einstieg, Bauwerke aus Schrott | Kleinkram, Autos | Schrott |
| 2 | Reaktorkomplex | ✅ | Energiezonen, Reparaturfelder | Anlagen | Energiekerne |
| 3 | Industriehafen | ✅ | LKW, Container, Schockwellen | Fahrzeuge, Container | Schrott, Gold |
| 4 | Frostgießerei | ✅ | Eisfontänen, Wärmerelais | Industrie | Kristalle |
| 5 | Magmaschmiede | ✅ | Lava, Kühlung | Festungen | Bossmaterial |
| 6 | Cyber City | ❌ V1.90 | Hochhäuser, Drohnenschwärme | Stadt | Module |
| 7 | Mondkolonie | ❌ V1.90 (Classic hat „Moon base“) | geringe Schwerkraft, Krater | Basen | Kristalle |
| 8 | Alienwelt | ❌ V1.90 | lebende Strukturen, Sporen | Organismen | Heldensplitter |
| 9 | Raumstation | ❌ V2.x | Druckverlust, Schwerelosigkeit | Megastrukturen | Endgame-Material |
| 10 | Dimension Null | ❌ V2.x | Glitch-Welt, Regeln ändern sich | kosmisch | Endgame-Material |

Die 8 Classic-Welten werden auf diese Liste abgebildet (Junkyard → 1, Robot factory → 2, Winter workshop → 4, Magma works → 5, Moon base → 7, Cosmic scrapyard → 10, Crystal cave und Sunken laboratory bleiben Classic-Bonuswelten).

## Helden

- Ausbau der 7 Kits zu **echten Helden** mit eigenem Level, Sternen (1–5), Evolution (3 sichtbare Stufen), 1 aktiver + 2 passiven Fähigkeiten und Skins.
- Start-Roster (V1.40): Standard („Breaker“), Scout, Bulwark, Engineer, Demolisher, Reactor, Phantom + neu Sentinel, Titan, Gravity, Devourer, Frost = **12 Helden**. Ausbau auf 30+ in V1.90/V2.x.
- **Heldensplitter** droppen gezielt in bestimmten Welten und Modi. Sie sind nicht kaufbar.
- **Balance-Regel:** Seltenheit erhöht Spielraum (mehr Sterne bzw. Evolution), nicht den Grundwert. Jede Rolle (Tempo, Tank, Fläche, Einzelziel, Unterstützung, Kontrolle) hat Helden jeder Seltenheit.
- Migration: Der bestehende Held wird Held Nr. 1 und behält Level, XP, Ausrüstung und Talente.

## Ausrüstung

- Bestehend: 3 Slots × 5 Seltenheiten plus Sets. **Ausbau auf 6 Slots:** Waffe, Panzerung, Reaktor, Antrieb, Drohne, Artefakt. Schild und Modul werden Unteroptionen (Panzerung bzw. Sockel).
- Neu: Gegenstandsstufe 1–10, Aufwertung, 1–3 Sockel, Zerlegen → Schrott, Baupläne aus Bossen, Vergleich, Filter, „Bestes ausrüsten“, 3 gespeicherte Sets.
- Migration: Waffe → Waffe, Rüstung → Panzerung, Amulett → Artefakt.

## Wirtschaft (bewusst schlank)

| Währung/Material | Quelle | Verwendung | Status |
|---|---|---|---|
| Münzen (Gold) | alles | Werkstatt, Basis, Upgrades | ✅ |
| Schrott | Zerlegen, Schrottplatz/Hafen | Crafting, Basisbau | ✅ |
| Kristalle | Bosse, Frost, Erfolge | Evolution, Sockel | ✅ |
| Heldensplitter | weltspezifisch | Helden freischalten, Sterne | ❌ V1.40 |
| Bossmaterial | Boss Hunt | Baupläne, Legendär | ❌ V1.40 |
| Energiekerne | Reaktor, Basis-Generator | Forschung | ❌ V1.80 |

**Keine weiteren Währungen.** PvP- und Gildenbelohnungen sind kosmetisch oder Titel.
Schutzmechanismen: Pity-Zähler bei Truhen (spätestens nach 10 Truhen „Episch“), Duplikate werden zu Splittern, tägliche Soft-Caps für Farming statt harter Sperren, Kostenkurven werden in Simulationen geprüft (wie das Balancing in V1.06).

## Basis, Forschung, Idle

- Die Werkstatt (vorhanden) wird zum ersten Gebäude der **Basis**.
- Gebäude: Werkstatt, Schmiede, Schrottpresse, Generator, Labor, Drohnenfabrik, Lager, Hangar.
- **Classic wird zur „Factory“:** Der Classic-Idle-Ertrag (vorhanden, inkl. Offline) produziert Ressourcen für die Basis. So ist Classic sinnvoll mit dem Rest verknüpft.
- Heldenexpeditionen: Helden, die du nicht spielst, gehen für 1–8 h auf Missionen.
- Offline-Ertrag ist auf 8 h gedeckelt und kleiner als aktives Spielen.

## Online

- ✅ WebSocket-Server (Python, ohne Zusatzpaket: `online/live.py`), bestehende HTTP-API bleibt für Konten, Freunde und Gilden.
- Cloud-Spielstand mit Konflikterkennung (Zeitstempel + Versionszähler).
- Ranked: Daily Endless und Wochen-Seeds, der Client sendet Eingabeprotokolle, der Server simuliert nach (die Simulation ist deterministisch per Seed).
- Gilden: Level, Missionen, Gildenboss (asynchron, Schaden summiert sich), wöchentliche Gildenwertung.
- Hosting erst nach deiner Freigabe (Kostenrahmen ~5 €/Monat zum Start).

## Monetarisierung (fair)

- Kosmetik: Mech-Skins, Explosionseffekte, Spuren, Rahmen, Titel.
- Destroyer Pass Premium: **nur Kosmetik plus Komfort** (z. B. zusätzlicher Ausrüstungsset-Speicher), keine Stärke.
- Rewarded Ads: Revive, ×2 Münzen. Immer freiwillig, nie während der Runde unterbrechend. Maximal 1 Revive pro Runde.
- Unterstützerpaket („Founder“): Kosmetik plus Name in den Credits.
- **Entfernt werden:** Münzpakete im aktuellen Shop-Katalog (Pay-to-win, siehe Bestandsaufnahme).
- Keine bezahlten Zufallsbelohnungen. Serverseitige Kaufprüfung ist Pflicht vor jeder Live-Schaltung.
