# Plattformstrategie

Grundsatz: **eine Code- und Inhaltsbasis.** Unterschiede stehen in Profilen, nicht in Kopien des Projekts.

| Rang | Plattform | Stand | Nächster Nachweis |
|---:|---|---|---|
| 1 | Windows | Build 0.3.1, auf RTX 5060 geprüft, Bildzeiten von 0.3.0 | schwächerer PC mit eingebauter Grafik |
| 2 | Android, native APK | Bau vorbereitet, Touch-Bedienung und Handy-Profile auf Windows geprüft. Noch keine APK, siehe [ANDROID_BUILD_AND_MOBILE.md](ANDROID_BUILD_AND_MOBILE.md) | erste APK, dann Start auf einem echten Gerät |
| 3 | Gemeinsames Spiel PC und Handy | nicht vorhanden | Schritt S4 in [MULTIVERSE_MULTIPLAYER_ARCHITECTURE.md](MULTIVERSE_MULTIPLAYER_ARCHITECTURE.md) |
| 4 | Steam und Steam Deck | nicht begonnen | Windows-Build unter Proton auf einem echten Deck, Bedienung nur mit Controller |
| 5 | Linux | Baumethode vorhanden, nie gebaut | Modul installieren, Start prüfen |
| 6 | macOS, iOS | nicht begonnen | braucht einen Mac und einen kostenpflichtigen Apple-Zugang |
| 7 | Browser | Baumethode vorhanden, nie gebaut | rund 500 MB Inhalte sind zu viel. Höchstens als kleine Kostprobe |
| 8 | PlayStation, Xbox, Nintendo | nicht begonnen | Zugang der Hersteller, Verträge und Geräte |

**Konten, Gebühren und Veröffentlichungen** passieren nie ohne deine ausdrückliche Freigabe.

## Regeln für alle Plattformen

1. Jede neue Funktion ist mit Tastatur, Controller **und** Berührung bedienbar oder begründet ausgenommen.
2. Speicher, Shader-Varianten und Bildzeit haben je Profil ein Budget. Wer es überschreitet, muss kürzen oder begründen.
3. Optimierungen für das Handy greifen über Profile *Very low* bis *High*. *Ultra* bis *Cinematic* bleiben unberührt.
4. Text ist ab 1280 × 720 auf 6 Zoll lesbar.
5. Fenster mit 4:3, 16:9, 20:9 und 21:9 gehören zur Bildprüfung.

## Zielwerte, noch keine Messungen

| Profil | Zielgerät | Bildrate | Speicher des Spiels |
|---|---|---|---|
| Very low, Low | Mittelklasse-Handy ab etwa 2022, 6 GB | 30, wahlweise 60 | unter 1,5 GB |
| Medium | gutes Handy, eingebaute PC-Grafik, Steam Deck | 60 (Deck 40) | unter 2 GB |
| High | übliche Spiele-PCs | 60 bis 120 | unter 4 GB |
| Ultra bis Cinematic | RTX 5060 und stärker | 60 in 1440p, 4K gemessen statt geschätzt | unter 6 GB |
