# Gezeitenmark · Visual Overhaul

Ausgangspunkt ist der Delta-Prototyp `d52a47f` auf `development/godot`. Alle vorhandenen Modelle, Texturen, Animationen und Systeme sind über diesen Commit abrufbar. Die neue Arbeit liegt auf `development/godot-visual-overhaul`. Änderungen beschränken sich auf `salvage-world/`.

## Gestaltung

- Die ehemalige Hochhausachse wich einer Küstensiedlung mit gedeckten Ziegeldächern, offenen Werkstätten, Mühlen und einem Viadukt aus einzelnen Keilsteinen. Holzstege, Blumenbeete, Kiespfade und ein Segelboot ergänzen die Siedlung.
- Die Figur trägt einen Stoffmantel, Ledertasche, Kompass und ein Halstuch. Das Gesicht ist modelliert und sichtbar. Laufen und Kampf verwenden weiterhin das bestehende Gelenkmodell. Neu sind Landefederung, eine Greifbewegung und geglättete Flächen.
- Stoff, Stein und Holz verwenden prozedurales Pigment und Rauheitswerte. Es wurden keine handgemalten Texturen oder extern generierten Inhalte eingesetzt. Windbewegung, Wasser, Morgenlicht, Tageslauf, Nacht und dichter Nebel werden im Spiel berechnet.
- Die Oberfläche verwendet Alegreya für Überschriften, Barlow für Bedientexte, gedeckte Pflaumentöne und cremefarbene Flächen. Minikarte und Weltkarte zeigen Orientierungspunkte sowie die Spielfigur. Das Inventar verwaltet die Beute. Ausrüstung ist beim Waffenwechsel sichtbar und im HUD benannt. Ein separates Ausrüstungsmenü fehlt.
- Der öffentlich einsehbare Destroy-All-Store-Screenshot `de_02_scrapyard.png` zeigt einen stark umrandeten, gelb-metallischen Kampfanzug, Rastersiedlung aus der Aufsicht und kräftige blaue und gelbe Bedienelemente. Das alte Salvage World teilte die gelb-metallische Figur und Blau-Gelb-Kontraste, mit urbaner Straßenachse aus Third-Person-Perspektive. Die Gezeitenmark verwendet Stoff und Leder, erdige Töne, serifengeprägte Menüs und eine ländliche Silhouette mit Mühlen und Viadukt.

## Spielkern und Grenzen

Erkunden, Gegenstände aufnehmen, Drohnen zerstören, Kern tragen, bei Niederlage ungesicherte Funde verlieren, extrahieren und beim Händler verkaufen. Es gibt weiterhin zwei Waffen und zwei aktive Fähigkeiten. Der Ausgangsstand enthielt keine Gebäudezerstörung oder permanente Fortschrittsspeicherung. Die Änderung übernimmt den bestehenden Funktionsumfang. Die begehbaren Gebäude haben ausgewählte Innenausstattung. Animationspolitur mit Fuß-IK, vollständiges Ausrüstungsmanagement und weiterführende Wettereffekte stehen aus.

## Start und Eingabe

- Web mit aktuellem WebGL-2-Browser und Querformat auf Touch-Geräten. Desktop-Tastatur mit WASD, Maus, E für Interaktion, M für Karte, Tab für Inventar. Bei Browser-Fokusverlust erneut ins Spiel klicken.
- Android mit ARM64 und OpenGL ES 3. Die Test-APK ist debug-signiert. Für Updates dieser Testinstallation wird derselbe Signierschlüssel benötigt.
- Touch mit linkem Bewegungsbereich und rechtem Kamerabereich. Aktionstasten erlauben Angriff, Waffenwechsel, Sprung, Rolle, Interaktion, Ablegen, Impuls, Heilung, Zielbindung, Karte, Beute und Pause. Weites Ziehen am Stick aktiviert Sprint. Interaktion für Extraktion gedrückt halten.
- Desktop nutzt Forward+ mit vier Qualitätsstufen, Android und Web Compatibility. Der Web-Export verwendet keine Threads. Mobile Profile reduzieren Schattenreichweite und Vegetation und deaktivieren Bildschirmraumreflexionen und SSAO. Web reduziert Auflösung und Vegetation und schaltet dynamische Schatten aus, wenn Chromium einen Software-Renderer meldet.

## Reproduktion

Mit Godot 4.8 stable und passenden Exportvorlagen. Für Web zuerst `mkdir -p build/web` ausführen und dann `godot --headless --export-release "Web Preview" build/web/index.html`. Das Verzeichnis per HTTP bereitstellen. Für Android in Godot JDK 21, Android SDK und einen Debug-Keystore hinterlegen. Dieser Lauf nutzte Android SDK 36 und Build Tools 36.1.0. Export mit `godot --headless --export-debug "Android ARM64" build/SalvageWorld-Gezeitenmark.apk`.

Alegreya von Juan Pablo del Peral und Huerta Tipográfica aus dem Google-Fonts-Archiv, SIL OFL 1.1. Die Lizenz liegt bei der Schrift in `godot/ui/alegreya-OFL.txt`. Die neue Geometrie, Materialien und Oberfläche wurden im Projekt erstellt.

## Technische Prüfung

- 32 vorhandene Headless-Prüfungen waren erfolgreich. Hinzu kamen drei Prüfungen für Kartenaufruf per Touch, Halten und Loslassen der Interaktion sowie Bewegung und Zurücksetzen des Touch-Sticks. Die komplette Kernbergung lief weiterhin ohne Teleportieren durch. Protokolle stehen in `tests/`.
- Chromium 156 unter Debian 13 lud den WebAssembly-Export. Geprüft wurden Hauptmenü, Spielstart, Tastaturbewegung, Karte und eine querformatige Touch-Emulation. Im Web meldet Godot die fehlende Occlusion-Culling-Unterstützung des Exporttemplates. Andere Browser sowie physische Touch-Geräte und Gamepads waren nicht verfügbar.
- WebAssembly umfasst 32.012.415 Byte ohne Kompression und 9.979.007 Byte per Gzip. Die Vorschau liefert Gzip aus. Der HTTP-Dienst ist an Port 3000 konfiguriert und startet beim Aufwachen der Cloud-Umgebung erneut. Der öffentliche Endpunkt erfordert die Authentifizierung des Workspace-Inhabers. Der nicht authentifizierte Abruf lieferte HTTP 401. Am internen Listener wurden HTTP 200, WASM-Content-Type und Gzip geprüft.
- Android `com.marketingstudio.salvageworld.gezeitenmark`, Version 0.2.0, ARM64, ab API 24. Die APK wurde lokal mit `apksigner` anhand der Signaturschemata v2 und v3 geprüft. Das Binärmanifest enthält den Android-Launcher und `userLandscape`. Ein Installations- und Starttest auf echter Android-Hardware steht aus.

### Browser-Messung

Cloud-System mit AMD EPYC 9V74, zwei CPU-Kernen im cgroup-Kontingent und 8 GiB RAM. Kein durchgereichtes Grafikgerät. Chromium nutzte ANGLE mit Mesa llvmpipe. Gemessen wurde in der Siedlung aus dem gestarteten Spiel über etwa zehn reale Sekunden mit `requestAnimationFrame`. Die Zeit in der Startspalte reicht vom JavaScript-Start bis zur Auflösung von `engine.startGame`, ohne die zusätzliche Zeit bis zum Screenshot. RSS ist der höchste zum Messende erfasste Wert unter den Renderer-Prozessen des Browserkontexts. Browser-Hauptprozess, Grafikspeicher und vollständiger Prozessbaum sind darin nicht enthalten. Die kleine Stichprobe und andere Aufgaben auf der Cloud-CPU begrenzen den Vergleich.

| Test | Browserfenster | Intervalle | Mittlere FPS | Mittleres Intervall | Start | Renderer-RSS |
|---|---:|---:|---:|---:|---:|---:|
| Erste Web-Fassung | 1152 × 648 | 4 | 0,38 | 2662 ms | 33,2 s | 277 MiB |
| Reduzierte Web-Fassung | 1152 × 648 | 11 | 1,10 | 912 ms | 37,3 s | 267 MiB |
| Touch-Emulation | 844 × 390 | kleine Stichprobe | 0,23 | 4267 ms | 34,2 s | 275 MiB |

Die Web-Messungen stammen aus der Fassung direkt vor der Korrektur des Touch-Kartenbuttons. Die Szene und die Renderer-Einstellungen sind gleich. Das Spiel blieb unter Software-Rendering zu langsam für eine flüssige Expedition. Die gemessenen Intervalle eignen sich nicht als GPU-Benchmark. Native Android- und GPU-Frametimes, 1%-Low-Werte und VRAM wurden nicht erhoben.

Die Ortsaufnahmen in `captures/` wurden mit Godot Compatibility und llvmpipe bei 1152 × 648 erzeugt. Die ergänzenden Dateien `browser-map.png`, `browser-outpost.png` und `touch.png` zeigen den tatsächlich geladenen Web-Export.
