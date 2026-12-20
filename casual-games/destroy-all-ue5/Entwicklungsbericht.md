# DESTROY ALL · Port Azure
Prototyp 0.6 · Einzelspieler · Zielversion Unreal Engine 5.5

## Spielen
Die Datei **DESTROY ALL.html** herunterladen und in einem aktuellen Browser mit WebGL 2 und WebAssembly öffnen. Alle benötigten Dateien sind eingebettet. Keine Verbindung zu einem Server erforderlich. Wenn der Browser lokale HTML-Dateien sperrt, das Verzeichnis mit `python3 -m http.server 8765 --bind 127.0.0.1` lokal bereitstellen und im Browser `http://127.0.0.1:8765/DESTROY%20ALL.html` aufrufen.

| Eingabe | Funktion |
|---|---|
| WASD | Laufen relativ zur Kamera |
| Links ziehen | Mech unabhängig umkreisen |
| Rechts ziehen | Blick und Mech gemeinsam drehen |
| Beide Maustasten | Vorwärts laufen und steuern |
| Mausrad | Abstand von 5 bis 24 Metern |
| X | Automatische Drohnenabwehr ein- und ausschalten |
| C | Browserkamera hinter dem Mech zentrieren |
| Linksklick / F halten | Einzelschuss / Dauerfeuer in Blickrichtung des Mechs |
| 1 / 2 / 3 | Puls, Raketen ab Stufe 2 und Prisma ab Stufe 3 |
| R | Ausgerüstete Spezialfähigkeit bei voller Ladung aktivieren |
| Leertaste / Q | Rammen / Druckwelle |
| E | 12 Splitter für Reparatur und dauerhaft mehr Schaden sowie Tempo im laufenden Einsatz |
| M | Stadtkarte und Talentverteilung im Browser |
| P | Pause und Fortsetzen |
| Enter | Beginnen oder nach Sieg bzw. Niederlage neu starten |

**Kampf** – AUTO feuert selbständig auf sichtbare Drohnen. Manuelles Feuer hat Vorrang. Das Radar zeigt Gegner in Rot und das Missionsziel in Gelb. Das erste Upgrade schaltet den Kettenblitz der Pulskanone frei. Bis zum dritten Upgrade kommt jeweils ein weiteres Ziel hinzu.

**Mobil im Browser** – AUTO ist anfangs aktiv. Links mit dem Stick laufen, rechts über die Szene wischen und mit zwei Fingern den Abstand ändern. FEUER halten und mit demselben Daumen in jede Richtung ziehen. Alternativ ein Ziel direkt antippen oder für Dauerfeuer gedrückt halten. Die Schaltfläche für den Waffenwechsel ist ab Stufe 2 verfügbar. Bei Bedarf unter Einstellungen „Leistung priorisieren“ wählen. Zum Aufwerten das Splittersymbol links antippen. Querformat bietet mehr Übersicht. Manche mobile Dateivorschauen führen kein JavaScript aus. In diesem Fall ist ein lokaler Webserver im eigenen Netz erforderlich.

**Einstiegstipp** – Vom Startpunkt die roten Fässer am rechten Straßenrand treffen. Explosionen greifen auf Fahrzeuge, Fassaden und Reaktoren über. Für eine Zehnerkette gibt es einmalig 40 Schildpunkte und 60 XP. Der türkisfarbene Ring zeigt den Schild. Splitter werden im Umkreis von sieben Metern angezogen. Ein Stufenaufstieg repariert den Mech und erhöht acht Sekunden lang die Feuerrate.

## Änderungen in 0.6
**Schnellstart** – Mit R oder der violetten ORBIT-Taste die erste Salve auslösen. Für weitere Ladung gibt jedes zerstörte Objekt drei und jede besiegte Drohne acht Prozentpunkte. Eine neue Fähigkeit kann über M oder die mobile Karten- bzw. Stufentaste in der Werkstatt gewählt werden. Der Einsatz startet mit voller Ladung. Ein Wechsel während einer laufenden Fähigkeit wirkt beim nächsten Einsatz der Fähigkeit.

| Spezialfähigkeit | Ab Stufe | Wirkung |
|---|---|---|
| Orbit | 1 | Drei zeitversetzte Einschläge in 7, 11 und 15 Metern Entfernung entlang der beim Auslösen gewählten Richtung |
| Stasis | 2 | Fünf Sekunden Stillstand für Gegner im Umkreis von neun Metern, wiederholter Schaden im inneren Bereich und 25 Schildpunkte |
| Schwarm | 4 | Zwei Begleitdrohnen greifen sieben Sekunden lang abwechselnd den nächsten Gegner in 16 Metern Reichweite an |

Der violette Prismalaser trifft Gegner und Objekte entlang einer bis zu 23 Meter langen Linie. Jede durchquerte Hülle wird pro Schuss einmal gewertet. Mobil schaltet die Waffentaste durch die freigeschalteten Waffen. Die automatische Drohnenabwehr lässt sich mit AUTO bzw. X abschalten. Artilleriedrohnen in den Verstärkungswellen und der Wächter können Bodenangriffe markieren. Vor dem Einschlag bleiben rund 1,2 Sekunden zum Verlassen des roten Kreises. Rammen kann den Treffer abfangen.

**Darstellung** – Der Browser und die APK verwenden dasselbe WebGL-Spiel. Die Hochbahn und der holografische Rochen bewegen sich über dem Zentrum. Im Westen steht ein Riesenrad, am Hafen sind Portalkräne und ein Frachter zu sehen. Diese Kulissen sind dekorativ. Die zerlegbaren Raffineriebauten im Nordwerk und die runden Türme im Osten verwenden vereinfachte Kollisionsflächen. Beleuchtung und Nebelfarbe ändern sich je nach Viertel. Leuchtende Kristalle kennzeichnen Beute, unregelmäßige Bruchstücke ersetzen die würfelförmigen Trümmer. Die Option Kamerabeben schaltet auch die Bildverzerrung von Druckwellen ab.

**Technik** – Spezialfähigkeiten, Artillerie und Waffenschaden laufen in City.h. In der UE-Desktopfassung wechselt T die Fähigkeit. Zusätzliche Effekte, die Werkstatt und animierte Wahrzeichen gehören zum Web-Client. Der UE-Quellstand enthält eine vereinfachte Darstellung, wurde in dieser Umgebung ohne Unreal Engine weder gebaut noch gespielt. Die signierte Testversion liegt unter `Android/DESTROY-ALL-0.6.apk`. Der Schlüssel stimmt mit 0.5 überein.

**Prüfungen** – Die C++-Tests decken Durchschüsse, Ladung, Freischaltungen, alle drei Spezialfähigkeiten und das Ausweichen vor Artillerie ab. Der WebGL-Test übt die mobilen Waffen- und Fähigkeitswechsel sowie die Tastatursteuerung. `Test/gallery.py` setzt für die zusätzlichen Aufnahmen definierte Kamerastandorte in den fünf Vierteln. Dabei werden Position und Blickwinkel vorgegeben. Die Kampfbilder aus `Test/browser_check.py` entstehen durch Spielereingaben.

## Änderungen in 0.5
Im Browser und in der Android-Testfassung schaut die Kamera leicht über die rechte Schulter. Das Fadenkreuz bleibt oberhalb des Helms. Türkis zeigt ein mögliches Ziel, ein kleines orangefarbenes Signal weist auf ein vorgelagertes Hindernis hin und ein helles X bestätigt den Treffer. Ein gestrichelter Kreis markiert das AUTO-Ziel. Manuelles Feuer unterbricht AUTO kurzzeitig. Zieltempo, vergrößerte Trefferfläche und AUTO werden bei verfügbarem lokalem Speicher gespeichert.

Ein kurzer Tipp schießt direkt auf die angetippte Stelle. Nach 275 Millisekunden Stillhalten beginnt Dauerfeuer, das beim Verschieben dem Finger folgt. Sofortiges Wischen dreht die Kamera. Auf FEUER beginnt der Beschuss sofort und Ziehen dreht die Kamera mit reduzierter Empfindlichkeit. Der C++-Kern prüft den Strahl der Kamera und anschließend den Weg vom Mech zum ermittelten Punkt. Die Kollisionsvolumen sind vereinfachte Quader. Schaden in der Umgebung des Treffers bleibt flächenbasiert. Die native UE-Touchversion übernimmt das Ziehen auf der Feuertaste und die Schussprüfung. Die direkten Tippgesten und die Schulterkamera sind im Web-Client umgesetzt.

Port Azure hat eine neue Abendbeleuchtung. Regen, Fahrzeuglichter, Reflexionen auf nassem Asphalt und die Beleuchtung durch Explosionen sind im Web-Client und in der APK enthalten. Der Desktop-Browser verwendet bei Unterstützung ein HDR-Zwischenbild. Mobil sind Regendichte und Auflösung der Spiegelungen reduziert. Regen kann in den Einstellungen ausgeschaltet werden.

Im simulierten Querformat wurde ein Fass seitlich angetippt und zerstört. Ein Schuss mit FEUER auf das Fahrzeug vor dem Mech traf innerhalb von sechs CSS-Pixeln um das Fadenkreuz. Weitere Tests decken Dauerfeuer, Ziehen über den Tastenrand, Bewegung mit gleichzeitigem Zielen und Zwei-Finger-Zoom ohne Schuss ab. Der C++-Test prüft Schüsse über und gegen ein Hindernis und die optionale Toleranz am Zielrand.

## Änderungen in 0.4
Die Insel ist 198 × 198 Meter groß. 64 Blöcke verteilen sich auf Zentrum, Hafen, Palmenhain, Skyline und Nordwerk. Sechs Reaktoren müssen fallen. Autos fahren auf festen Spuren und warten vor dem Mech. Transporter, Straßenwagen und Sportwagen haben eigene Aufbauten. Teile der Fassaden treten zurück, Balkone, Leuchtreklamen und Dachaufbauten verschwinden beim Abtrag. Die Spielwelt bleibt stilisiert.

Pro Stufe bis Level 16 gibt es einen Talentpunkt für Reaktor, Panzerung oder Antrieb. Die Werkstatt öffnet sich über M oder die mobile Taste KARTE bzw. +LV. Im UE-Desktopcode entsprechen die Tasten Z, H und J den drei Talenten. Der Browser speichert, falls lokaler Speicher verfügbar ist, den höchsten erreichten Rang bis 16. Ab Rang 4, 8 und 12 starten spätere Einsätze mit 4, 8 und 12 Splittern. Der übrige Fortschritt gilt für den einzelnen Einsatz.

Browser und APK enthalten eine synthetisierte Stereoschleife mit 114 BPM und getrennte Lautstärkeregler für Musik und Effekte. Der Ton startet nach der ersten Interaktion. Der Lichtkern des Lasers hat einen animierten Rand. Explosionen hinterlassen Rauch und Brandspuren. Beim Stockwerkverlust fallen Fassadenstücke. Die zusätzlichen Effekte und die Werkstattoberfläche sind spezifisch für den Browser und die APK.

## Android-Testversion
Die signierte APK enthält dieselbe HTML-Datei als Offline-Asset. Sie verwendet die System-WebView im Querformat, benötigt Android 8 oder neuer mit aktueller WebView und WebGL 2 und fordert keine Internetberechtigung an. Es ist kein nativer Unreal-Build. Geprüft wurden das Manifest, die APK-Signaturen v2/v3, die Ausrichtung mit zipalign und der bytegleiche Inhalt des Spielassets. Ein Gerätetest war nicht möglich.

Für eigene Test-Builds in einer Shell mit Java, zip und Android SDK die Umgebungsvariablen TOOLS (Build Tools 35), ANDROID_JAR (Pfad zur Plattformbibliothek), SIGNING_KEY (eigene Keystore-Datei) und KS_PASS (Passwort) setzen. APK_OUT kann einen absoluten Ausgabepfad vorgeben. Dann `sh Android/build.sh` ausführen. Alternativ zu javac kann ECJ auf die Compiler-JAR verweisen. Die Testschlüssel liegen außerhalb des Repositories.

## Vorherige Version 0.3
Als Referenz dienten World Eater und die Kampfeffekte aus Destroy Everything im Branch `claude/serene-tesla-m4znho` (c240850). Der Prototyp kombiniert die eigene 3D-Kamera mit dynamischem Abstand, automatischer Zielwahl, Combo-Anzeigen und Kettenblitzen. Die Zielwahl berücksichtigt Hindernisse. Die Blitze springen über höchstens acht Meter.

Die Browserdarstellung hat eigene Erweiterungen. `Test/sentinel.js` animiert die Gelenke und den Waffenrückstoß. `district.js` erzeugt Ladenfronten, Skyline und Straßenbelag. `optics.js` berechnet die Spiegelungen und Lichtüberstrahlung. `feedback.js` steuert Radar, Kameradämpfung, Leuchtspuren und Trefferpausen. Diese Details wurden im Browser entwickelt. Die native UE-Fassung verwendet ihre eigene Darstellung und teilt die C++-Simulation, den dynamischen Kameraabstand und die Kampflogik.

## Umsetzung
Die 198 Meter breite Insel hat 64 Blöcke mit Geschäften, Parkflächen, Fahrzeugen und sechs Reaktoren. Der Mech kann Straßen folgen oder Gebäude abtragen, um direkte Wege zu öffnen. Drohnen verfolgen ihn, Zivilisten fliehen und nach 26 Sekunden kommt die erste Verstärkung. Der letzte Reaktor ruft den Wächter. Eine Mission mit zwei Phasen, eine Ketten-Challenge und fünf Upgrade-Stufen sind enthalten. Talente gelten pro Einsatz.

Der Spielkern in `Source/DestroyAll/City.h` verarbeitet Eingaben, Kollisionen, Beschuss, Beute und Zustandswechsel. Eine eigene vereinfachte Physik berechnet Flugbahnen, Schwerkraft, Rückprall und zeitversetzte Explosionen. Gebäude verlieren Stockwerke. Es gibt keine Chaos-Fraktur, keine Trümmerstapel, keine begehbaren Innenräume und keine Verkehrssimulation mit Routenplanung. Straßen, Hafenkräne und Untergrund bleiben intakt.

Der Mech trägt mehrteilige Panzerplatten und einen ringförmigen Energiekern. Profiles.h erzeugt die Dreiecke für Panzerung, Fahrgastzellen und Palmblätter. Die Kameralogik in City.h blendet verdeckende Türme, Reaktoren, Laternen und Palmen bis auf den Sockel aus. Am Desktop feuern die Waffen horizontal. Beim manuellen Touch-Zielen wird auch die Höhe ausgewertet. Im Browser berechnet ein Shader Asphaltkörnung, feuchte Oberflächen, Fensterfarben und Himmelsverlauf. Die HTML-Version nutzt Three.js r160 (MIT, Lizenz in Test/LICENSE), Web Audio und den zu WebAssembly übersetzten C++-Kern. Unreal nutzt instanzierte Engine-Meshes, dynamische Materialien, Licht, eine frei drehbare Verfolgerkamera, Canvas-HUD und synthetisierte PCM-Effekte. Die Darstellung unterscheidet sich, insbesondere bei den abgerundeten Formen und dem Menü. Keine gekauften Inhalte oder externen KI-Generatoren.

## Unreal starten
Auf einem Rechner mit UE 5.5 und C++-Toolchain für Unreal die Projektdateien für `DestroyAll.uproject` generieren, das Ziel `DestroyAllEditor` in Development Editor kompilieren, das Projekt öffnen und **Play** starten. Das Projekt verwendet die Engine-Map Entry. Die Stadt wird erst zur Laufzeit erstellt, weshalb Content leer ist. Im UE-Menü mit Enter starten, P pausiert und O öffnet die Optionen. Pfeiltasten ändern Lautstärke und Kameraabstand.

**Prüfgrenze** – In der Arbeitsumgebung fehlten UnrealEditor und UnrealBuildTool. Das UE-Modul konnte weder kompiliert noch gestartet oder paketiert werden. Insbesondere Engine-API, Farbparameter, Belichtung, Ton und Performance sind dort ungeprüft. Der spielbare Teststand und alle Screenshots stammen aus Chromium. Das Ausgangsprojekt wurde nicht verändert. Der GitHub-Branch enthält Quellcode und Teststand. Es gibt eine private Cloud-Vorschau.

## Tests und Ausbau
- Kamera und Touch-Bedienung im Chromium-Testprofil, einschließlich Mehrfingergesten. Die Tests simulieren mobile Eingaben. Die Bildrate auf echten Smartphones, mobile Safari und die nativen Android- und iOS-Eingaben im UE-Quellcode sind ungeprüft. Die Cloud nutzt Software-Rendering und war bei hochauflösenden Aufnahmen langsam.
- `python Test/browser_check.py` verwendet Playwright und Chromium mit kontrollierter Bildfolge für reproduzierbare Screenshots bei 1120 × 660, 844 × 390 und 390 × 844. Die Bilder sind kein Leistungstest. Am Ausgang des Audiomixers wurde ein Tonsignal gemessen. Keine akustische Prüfung am Gerät.
- `node Test/run.js` spielt einen vollständigen Lauf mit festen Eingaben im WebAssembly-Kern. Zusätzlich im Browser ausgeführt. Sieg bei 6 Reaktoren, 201 zerstörten Objekten, 37 Gegnern inklusive Wächter und Stufe 12. Der optimierte Lauf dauert rund 101 Simulationssekunden. Kein Langzeit-Balancing.
- `g++ -std=c++20 -O1 -fsanitize=address,undefined Test/check.cpp -o checkcore && ./checkcore` prüft unter anderem Niederlage, Neustart und 90.000 Simulationsschritte. In der Cloud war LeakSanitizer wegen ptrace deaktiviert. Ein Fehler beim erneuten Erzeugen des Wächters und eine Sichtbehinderung im Hauptmenü wurden behoben.
- Zum Neubau der HTML-Datei mit Zig 0.13 und Python 3 im Suchpfad `sh Test/build.sh` ausführen.
- Der vom Renderer getrennte Kern verwendet Eingabebits, einen reproduzierbaren Startwert und begrenzte Objektpools. Für Multiplayer müssen die aktuell lokal im HUD aufgerufene Simulation auf den Server verlagert, Spielerzustände getrennt und Eingaben, Objekt-IDs und Zustandsänderungen repliziert werden. Es gibt noch keinen Netzwerkmodus, keine Controllersteuerung und keine geprüften Konsolen-Builds.
