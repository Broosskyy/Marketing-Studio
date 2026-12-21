# Runde 3 – Prüfbericht

## Stand und Grenzen

Geprüfter Spielcode **b3c6f3b**, lokaler Branch development/godot auf Basis von Broosskyy/Marketing-Studio, main 065897c. Das GitHub-Konto zeigte keine Organisation. Das gefundene Repository ist öffentlich. Der Stand wurde wegen des gewünschten privaten Zugriffs lokal gesichert. Andere Projekte blieben unangetastet. Es lagen keine gemeinsamen Referenzassets oder verbindlichen Windows-Vergleichseinstellungen vor.

Die Umgebung enthielt Godot 4.7.2 und Blender 4.3.2. Verwendet wurden die offiziellen, per SHA-256 abgeglichenen Godot-4.8-stable-Binaries samt Windows-Exportvorlage, GDScript, Jolt, Git mit LFS, Shell, Python, Xvfb und Mesa llvmpipe. Die Assets entstanden direkt in Godot ohne Blender-Export. Die optionale game-dev-CLI war nicht vorhanden. Keine externen Ausgaben oder bezahlten Asset-Dienste. Ein menschlicher Hinweis zur Repository-Wahl, keine beobachteten manuellen Code- oder Asset-Eingriffe. Tokenverbrauch, Kontingentverbrauch und aktive KI-Rechenzeit sind nicht auslesbar.

Die Cloud-Uhr zeigt für die erste lokale Bestandsaufnahme 06:19:09 UTC und für die finale EXE 06:44:16 UTC am 21.12.2026. Das sind rund 25 Minuten bis zum Build einschließlich Downloads und Tests. Vorherige GitHub-Abfragen, nachfolgende Prüfläufe und Verpackung sind in diesem Intervall nicht enthalten.

## Export und Abnahme

- Windows x86-64 Release, eingebettete Spieldaten, unsigniert. EXE 104.756.592 Byte, Windows-ZIP 37.759.657 Byte. Gemessene Dauer des letzten Exportbefehls mit warmem Cache 6,957 s. Import und Tests laufen separat.
- SHA-256 der EXE `f3724d25b7717bbee7d11c23e92113d259d9754d20f01f8daf6872297191595c`.
- 32 bestandene automatisierte Prüfungen in drei Testskripten. Den kompletten Weg mit Kampf und Kerntransport prüft route.gd. Siehe tests/ für die Protokolle. Der letzte Import und Export liefen ohne gemeldeten Fehler durch.
- Die Windows-EXE lief unter Wine 10.0 in einem Headless-Szenario mit zehn Drohnen und im fünf Frames langen Forward+-Starttest bei 960 × 540, jeweils mit Exitcode 0. Wine meldete einen Fehler beim Erstellen der Windows-DispatcherQueue und eine Warnung zum SDR-Weißpunkt. Der Dummy-Audiotreiber wird jetzt von der Klanggenerierung ausgenommen. Der Test mit Grafik nutzte Software-Vulkan. Native Windows-Lauffähigkeit, SDR-Ausgabe, reale Audioausgabe, haptisches Spielgefühl und Gamepad wurden nicht verifiziert.
- Fünf Spielaufnahmen wurden im Linux-Editor-Binary bei 1280 × 720, High, Forward+ mit Mesa Vulkan 1.4.305, llvmpipe LLVM 19.1.7 geprüft. Die farbigen Silhouetten und die Zielmarkierungen sind sichtbar. In der Stadt fallen wiederholte Fenster und ebene Fassaden auf, am Wasser einfache Bergkulissen. Keine endgültige visuelle Freigabe und keine Punktevergabe.

## CPU-Messung

Debian 13, AMD EPYC 9V74, drei sichtbare logische CPUs, cgroup-Kontingent zwei CPU-Kerne, 8 GiB Arbeitsspeicher. Keine durchgereichte GPU. Pro Fall drei separate Prozessstarts mit tools/headless.sh auf dem finalen Spielcode. Die JSONs der drei Serien liegen in linux-headless/run1 bis run3. Frühere Entwicklungsmessungen sind nicht in dieser Tabelle enthalten.

Die feste Kamera befindet sich bei (0, 6,65, −3), Neigung −0,25 rad, Blick nach −Z, vertikales Sichtfeld 62°. Der Spieler steht bei (0, 0,05, −12). Die Spawnpositionen folgen einem Raster vor der Kamera. In der KI-Serie verfolgen die Drohnen den Spieler, prüfen Sicht und Reichweite und bewegen sich mit Kollision. Schaden und Schusseffekte sind im Lastmodus unterdrückt. In der Physikserie wirken fortlaufende Kräfte auf schlaflose Starrkörper. Gegner und Lasten werden in getrennten Serien gemessen.

Headless mit festem Zeitschritt 1/60 s, etwa eine simulierte Sekunde Vorlauf und 301 Intervalle je Lauf über rund fünf simulierte Sekunden. Gemessen wird die reale Zeit zwischen Prozessaufrufen. Keine Ausgabeauflösung oder Grafikleistung. Die Tabelle zeigt je Spalte den Median der drei Ergebnisse. P99 ist das 99. Perzentil der Intervalle je Lauf. RSS ist der höchste alle 15 Intervalle erfasste Prozessspeicher aus /proc/self/status. Die Startzeit reicht vom Start des Engine-Zählers bis zum Ende des Szenenaufbaus, ohne erstes gerendertes Bild. Die geteilte CPU verursacht teils erhebliche Streuung.

| Last | Anzahl | Mittel ms | P99 ms | RSS MiB | Start ms |
|---|---:|---:|---:|---:|---:|
| Drohnen | 10 | 1,30 | 5,25 | 166,5 | 1300 |
| Drohnen | 50 | 3,68 | 12,65 | 169,3 | 1805 |
| Drohnen | 100 | 7,50 | 17,67 | 172,6 | 1113 |
| Kisten | 10 | 0,72 | 2,46 | 166,3 | 1117 |
| Kisten | 50 | 0,95 | 3,04 | 168,0 | 1447 |
| Kisten | 100 | 2,44 | 7,84 | 169,2 | 1301 |

## Ausstehender Windows-Vergleich

Für eine vergleichbare Ausgangsbasis unter Windows das mitgelieferte Skript benchmark.ps1 bei 1920 × 1080 ausführen. High verwendet 2× MSAA, SSAO, Glow und eine Schattensichtweite von 73 m. Ultra aktiviert zusätzlich Bildschirmraumreflexionen, 4× MSAA, mehr Vegetation und 112 m Schattensichtweite. Low schaltet Schatten und SSAO ab. Medium nutzt Schatten ohne SSAO. Die Profilwahl beeinflusst auch die LOD-Schwelle und Grasdichte. Die vereinbarte gemeinsame Referenz muss noch auf allen drei Engines abgeglichen werden.

Das Skript fordert in beiden Profilen identische Kamera, Szenarien und Auflösung bei ausgeschaltetem VSync an. Es gibt je 5 s Aufwärmphase und mindestens 30 s Messzeit. Die effektive Fenstergröße aus den JSONs prüfen. FPS berechnen sich aus Bildanzahl und Gesamtzeit, 1%-Low als Kehrwert des mittleren Intervalls der langsamsten aufgerundeten 1 % aller Bilder. Der Prozessspeicher stammt unter Windows aus PeakWorkingSet64. Der Video-Speichermonitor der Engine ist eine Schätzung, kein Treiberprofil.

**Nicht erhoben** wurden native Windows-FPS, 1%-Low, GPU-Framezeiten, VRAM, Windows-RAM, Windows-Ladezeit bis zum sichtbaren Spielbild und die maximale Grafikqualität auf dedizierter Hardware. Die Windows-PowerShell-Automatisierung konnte hier nicht nativ getestet werden. Ein Engine-Ranking wäre verfrüht. Nächste Schritte sind ein manueller Windows-Test mit Maus und Gamepad, ein Abgleich der Referenzansicht und der Vergleich aller zwölf Grafikläufe auf derselben Maschine.
