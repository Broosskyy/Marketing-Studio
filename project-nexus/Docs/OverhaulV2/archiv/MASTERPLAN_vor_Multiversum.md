# Nexus Ascension 0.3: Full Game Overhaul V2

Masterplan, Stand 23. Dezember 2026. **Dies ist ein Vorschlag zur Freigabe.** Umgesetzt sind bisher nur Sicherung, Messung und das kleine Korrekturpaket 0.2.4.

## Kurzfassung

1. **Deine Kritik stimmt in allen Punkten, und die Ursachen sind bekannt.** Figuren gleiten seitwärts, weil es keine Seitwärtsschritte gibt. Waffen liegen schräg in der Hand, weil nur die Waffe gedreht wird. Verwandlungen ähneln sich, weil alles ein Skelett und eine Bewegungssammlung teilt.
2. **Das Fundament ist gut.** Regeln, Aufträge, Steuerung, Produktion und Tests tragen den Ausbau. Neu gebaut werden Bewegung, Griffe, Licht und Einstieg, nicht das ganze Spiel.
3. **Reihenfolge:** erst das Gefühl, dann der Einstieg, dann neue Figuren, dann neue Welten, dann MMORPG.
4. **Idee:** Kurierin zwischen Welten mit eigenen Gesetzen. Siegel dieser Welten machen Verwandlungen möglich. Das gibt Fantasy, Moderne und Kosmischem denselben Ursprung.

## Die Dokumente

| Frage | Dokument |
|---|---|
| Was ist der Stand, was wurde korrigiert? | [CURRENT_STATE_AUDIT.md](../CURRENT_STATE_AUDIT.md) |
| Was für ein Spiel wird das? | [GAME_VISION.md](../GAME_VISION.md) |
| Was stört am meisten, was wird zuerst besser? | [CORE_GAMEPLAY_QUALITY.md](../CORE_GAMEPLAY_QUALITY.md) |
| Bewegung | [MOVEMENT_AND_ANIMATION_OVERHAUL.md](../MOVEMENT_AND_ANIMATION_OVERHAUL.md) |
| Waffen | [WEAPON_GRIP_AUDIT.md](../WEAPON_GRIP_AUDIT.md) |
| Licht und Grafik | [LIGHTING_AND_GRAPHICS_OVERHAUL.md](../LIGHTING_AND_GRAPHICS_OVERHAUL.md) |
| Spielbeginn | [NEW_PLAYER_EXPERIENCE.md](../NEW_PLAYER_EXPERIENCE.md) |
| 56 Figuren, 10 Piloten | [CHARACTER_AND_TRANSFORMATION_CONCEPTS.md](../CHARACTER_AND_TRANSFORMATION_CONCEPTS.md) |
| Welten | [WORLD_AND_REGION_CONCEPTS.md](../WORLD_AND_REGION_CONCEPTS.md) |
| Geschichte | [STORY_AND_CAMPAIGN.md](../STORY_AND_CAMPAIGN.md) |
| Technik für den Ausbau | [MMORPG_ARCHITECTURE.md](../MMORPG_ARCHITECTURE.md) |
| Mehrspieler | [MULTIPLAYER_AND_CROSSPLAY.md](../MULTIPLAYER_AND_CROSSPLAY.md) |
| Produktion und Atelier | [ASSET_PRODUCTION_PIPELINE.md](../ASSET_PRODUCTION_PIPELINE.md) |
| Android | [ANDROID_BUILD_AND_MOBILE.md](../ANDROID_BUILD_AND_MOBILE.md) |
| Plattformen | [PLATFORM_STRATEGY.md](../PLATFORM_STRATEGY.md) |
| Abnahme und Tests | [QUALITY_GATES.md](../QUALITY_GATES.md) |
| Phasen und Pakete | [IMPLEMENTATION_ROADMAP.md](../IMPLEMENTATION_ROADMAP.md) |

## Phasen auf einen Blick

| Phase | Version | Ergebnis, das du selbst spürst |
|---|---|---|
| 0 Bestandsaufnahme | 0.2.4 | hellere Untergeschosse, Helligkeitsregler, richtige Inventarbilder |
| 1 Kernspiel | 0.3 | Füße stehen, Waffen sitzen, nachts erkennt man etwas |
| 2 Einstieg | 0.4 | eine erste Stunde, die neugierig macht |
| 3 Figuren | 0.5 | Eidritterin, Torwächter und Papierfalter, spielbar und unverwechselbar |
| 4 Welt | 0.6, 0.7 | Harrenmark, eine helle Fantasy-Region, danach Corrow |
| 5 Rollenspiel | 0.8 | Klassen, Berufe, erstes Verlies |
| 6 Mehrspieler | 0.9 | zu zweit durch ein Kapitel, danach eine gemeinsame Zone |
| 7 Modi | danach einzeln | je Modus eine eigene Freigabe |
| 8 Feinschliff | 1.0 | bereit für Fremde |

Android läuft ab Phase 1 nebenher.

## Ehrliche Einordnung

- Ein vollständiges MMORPG mit offener Welt, vielen Regionen und Betrieb rund um die Uhr ist ein Vorhaben, an dem sonst große Teams über Jahre arbeiten. Mit Generatoren und KI geht vieles schneller. **Was sich nicht abkürzen lässt:** Menschen, die testen, Betrieb und Moderation, rechtliche Pflichten, laufende Serverkosten.
- Der Plan ist deshalb so gebaut, dass **nach jeder Phase ein gutes Spiel dasteht**, auch wenn danach nichts mehr käme. Bis Phase 5 braucht es keinen Server.
- Zwei Dinge können Messungen und ich nicht beurteilen: ob es **Spaß** macht und ob es **gut klingt**. Dafür braucht es dich und einige Neulinge.

## Größte Risiken

| Risiko | Gegenmittel |
|---|---|
| Zu viel gleichzeitig | eine Phase, dann Halt |
| Viele Varianten statt echter Vielfalt | sechs Prüffragen, Umrissvergleich, deine Freigabe vor dem Bau |
| Neue Bewegung fühlt sich träge an | Reaktionszeit wird mitgemessen |
| Bewegung wird für Online ein zweites Mal gebaut | gemeinsamer Kern zuerst |
| Generator schafft keinen natürlichen Gang | Aufnahmen mit freier Lizenz prüfen, deine Entscheidung |
| Paketgröße, vor allem Android | Regionspakete ab Phase 4 |
| Messungen täuschen | Bilder immer mit ansehen |

## Was von dir freizugeben ist

| Nr. | Entscheidung | Meine Empfehlung |
|---:|---|---|
| 1 | Phase 1 beginnen | **ja**, unabhängig von allen anderen Punkten möglich |
| 2 | Grundidee mit Gesetzen, Siegeln und Porto | ja |
| 3 | Weltaufbau: zusammenhängende Regionen je Welt, dazwischen Nahttore | ja |
| 4 | Einstieg A „Erster Tag“ | ja |
| 5 | Die ersten drei Pilotfiguren: Eidritterin, Torwächter, Papierfalter | ja, zuerst nur Umrisse |
| 6 | Pilotregion Harrenmark | ja |
| 7 | Neuer Handlungsbogen ersetzt die beiden alten Pläne | ja, alte Dateien bleiben |
| 8 | Android-Modul installieren (Administrator-Abfrage) | ja |

Für den Anfang genügt Punkt 1. Punkte 2 bis 7 werden erst ab Phase 2 oder 3 gebraucht.
