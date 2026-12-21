# Salvage World · Kranichbucht

Unity-Quellprojekt für eine Einzelspieler-Expedition. Ziel ist Unity **6000.3.31f1 LTS** mit URP 17.3.0 und Input System 1.14.2. Stand der Prüfung und Vergleichswerte stehen im [Prüfbericht](Vergleich.md). Es gibt noch keinen in Unity ausgeführten oder visuell abgenommenen Player. Die Bilder im Ordner Proof sind Modellproben aus Blender.

## Projekt öffnen

Im Unity Hub diesen Ordner mit Assets, Packages und ProjectSettings hinzufügen. Nach dem Paketimport die Szene `Assets/Scenes/Kranichbucht.unity` öffnen und Play drücken. Der Editor erzeugt beim ersten Import das Renderer-Asset, drei URP-Profile und die Signal-, Himmels- und Pigmentmaterialien unter `Assets/Resources/Settings`. Das Menü **Kranichbucht → Projekt einrichten** wiederholt die Einrichtung bei fehlenden Assets. Die Szene enthält den Einstieg Harbour. Kamera, Gelände, Licht, Gegner und Menüs entstehen zur Laufzeit.

## Erste Expedition

1. Im Hafen starten und unter den Wimpeln nach Norden laufen. Den ersten leuchtenden Behälter links mit E aufnehmen.
2. Zum türkisfarbenen Ring zurücklaufen und E dort 1,6 Sekunden gedrückt halten. Die erste Lieferung Kupferdraht bringt am Handelsterminal rechts vom Start 14 Credits.
3. Für eine größere Lieferung die Wächter auf dem Weg zum Windrad ausschalten. Der gelb gefasste Kern ist 180 Credits wert. Beim Tragen sind Sprung, Sprint, Waffen und Fähigkeiten gesperrt. Mit G die Last vor dem Kampf abstellen.
4. Eine Niederlage kostet den Rucksackinhalt. Das Lager, die abgeschlossenen Bergungen und die Credits bleiben bis zum Ende der Sitzung erhalten.

| Aktion | Tastatur und Maus | Gamepad |
|---|---|---|
| Bewegen und sprinten | WASD und Umschalt | linker Stick und L3 |
| Blick und Zoom | Maus und Rad | rechter Stick für Blick |
| Springen, ausweichen, rutschen | Leertaste, Alt, Strg | A, B, RB |
| Schultermodus und Seite | V, C | Steuerkreuz oben, unten |
| Zielen und Angriff | rechte und linke Maustaste | LT, RT |
| Zielbindung und Werkzeug | F, Q | R3, Y |
| Impuls und Reparatur | 1, 2 | LB, Steuerkreuz links |
| Bergen und abstellen | E, G | X, Steuerkreuz rechts |
| Rucksack und Pause | Tab, Esc | View, Start |
| Menü | Pfeiltasten und Enter oder Klick | Steuerkreuz und A |
| Laufende Bildintervalle | F3 oder Einstellungen | Einstellungen |

Touch ist für Querformat ausgelegt. Links ziehen zum Laufen und ganz auslenken zum Sprinten. Rechts wischen zum Drehen, alternativ direkt über Feuer ziehen. E im Ring halten. Touch hat Schaltflächen für Springen, Ausweichen, Ausrüstung, Zielbindung, Fähigkeiten und Menüs. Rutschen, Zoom und Schulterwechsel sind auf Touch noch nicht belegt.

## Bauen und prüfen

Einen aktivierten Editor mit dem jeweiligen Modul verwenden. Für Android die vom Hub angebotenen SDK-, NDK- und OpenJDK-Komponenten einschließen. Das Projekt braucht keinen Kontoschlüssel im Repository. Für interaktive Builds erst die Plattform wechseln und das passende Untermenü **Kranichbucht → Build** wählen. Unter Linux kann der geschlossene Editor per Shell gestartet werden.

```bash
export UNITY="$HOME/Unity/Hub/Editor/6000.3.31f1/Editor/Unity"
Tools/build.sh web
python3 Tools/serve.py
```

Der Server prüft zuerst den exportierten Loader, die Dateiverweise, Gzip-Streams und die WASM-Kennung. Er liefert nur Builds/Web auf dem lokalen Port 3000 aus. Das Template enthält den Starter für createUnityInstance. Die Spielsimulation läuft in C#. Ein externes Deployment ist nicht eingerichtet.

```bash
Tools/build.sh android
Tools/build.sh linux
Tools/measure.sh
```

Der Android-Schritt prüft ZIP-Integrität, Manifest und beide ARM64-Bibliotheken in Builds/Kranichbucht.apk. Falls apksigner im PATH liegt, prüft er zusätzlich die Signatur. Für die Abnahme sind ein realer Installations- und Spieltest erforderlich. Die Linux-Messung erwartet eine Grafikausgabe und GNU timeout. Sie beginnt mit einer headless gesteuerten Laufroute für Kupferdraht, Ring und Verkauf. Anschließend erfasst sie pro Profil den Hafen und sechs Lastfälle. Vorhandene Ergebnisordner bleiben erhalten. Die Skripte wurden hier noch nicht mit Unity ausgeführt.

## Tests und Modelle

```bash
dotnet run --project Tools/Tests
python3 Tools/Tests/assets.py
python3 Tools/Tests/headers.py
```

Die Regeltests verwenden .NET 8. Der Asset-Test prüft die Binärdateien, die Szenenverknüpfung und bei vorhandenem Nachbarprojekt den Godot-Katalog. Der HTTP-Test verwendet kurzlebige Testdaten auf Loopback. Er startet kein Spiel.

Die vorgefertigten Modelle stehen unter Assets/Resources/Art. Sie enthalten lokale Positionen in Metern, RGBA-Farben je Vertex und Dreiecksindizes. `python3 Tools/atelier.py` erzeugt diese Dateien neu und benötigt NumPy. Aus dem Ordner Proof erzeugt `blender -b --python ../Tools/proof.py` die beiden Modellproben neu. Die Blender-Szenen prüfen Form und Zusammenbau. Kameras, Material und Beleuchtung sind dort separat eingerichtet.

Barlow SemiBold und Barlow Condensed ExtraBold Italic von Jeremy Tribby stammen aus dem Godot-Projekt. Die SIL Open Font License 1.1 liegt neben den Schriften. Die Modelle, Bewegungen und Shader wurden für diesen Zweig erstellt. Editor-Bibliotheken und Unity-Lizenzen sind nicht enthalten.
