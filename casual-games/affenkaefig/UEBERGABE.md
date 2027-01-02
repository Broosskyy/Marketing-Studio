# Übergabe (Stand 02.01.2027)

3D-Spiel „Affenkäfig: Mendig“, Godot 4.8. Branch: `claude/youthful-keller-x58mkh`, Ordner `casual-games/affenkaefig/`.
Technik, Bau und Quellen stehen in `README.md`. Hier steht, wo die Arbeit gerade ist.

## Was gewünscht ist

- Offene Welt Mendig nach echten Geodaten, Festival am Flugplatz 11./12. Juni 2027, Story, Battle Royale, Online.
- Zuletzt: „Ich brauche ein grafisches Update in Richtung GTA 5/6“ und „Ohne Browser, aber mobile und PC“.
- Nachfragen „Sicher Godot?“ und „Und Unity?“: Antwort war, auf dem PC sähe Unreal am besten aus, dann Unity, dann Godot. In der Cloud lässt sich nur Godot bauen und prüfen,
  ein Wechsel hieße den Spielcode neu schreiben. Verabredet: erst sichtbarer Sprung in Godot, Vorher/Nachher zeigen, dann entscheidet der Nutzer. **Diese Entscheidung steht aus.**

## Grafik-Update: fertig

- Pflanzen: Laubbäume, Fichten, Büsche, Hecken und Wiese aus gescannten Zweigen. `tools/modell/` (hol.py, blattkarten.py, baum.py, pack_natur.py) erzeugt `godot/data/natur/`,
  `natur.gd` lädt es, Shader `baum_neu`, `blatt`, `gras_neu`, `laub.gdshaderinc`. Drei Stufen: nah einzeln, `_m` (PC), `_k` (Handy). Ganz fern noch die alten Bildkarten.
- Häuser: Fenster mit Tiefe (`haus.gdshader`), dazu `zierde.gd`: Rinnen und Fallrohre, nur auf dem PC auch Fensterbänke und Klappläden.
- Licht (ACES, weniger Dunst), Himmel ohne Lila, dunklerer Asphalt mit Rissen, Klarlack, Radhäuser und runde Spiegel an den Autos.
- 943 Schornsteine und Gauben, unter denen kein Haus steht, werden nicht mehr gezeichnet.

- Autos: sieben neue Fahrzeuge ohne echte Vorbilder (Kombi, Kleinwagen, Limousine, SUV, Sportwagen, Festival-Van, Shuttlebus). `tools/modell/auto.py` schneidet sie als Volumen
  (numpy, scipy, manifold3d), `godot/tools/autobacken.gd` macht daraus `godot/data/autos/*.res`, `autonetz.gd` setzt sie ein. Nah mit Innenraum und Glas (rund 30.000 bis 43.000 Dreiecke),
  fern grob (rund 5.000, Bus 8.000), Wechsel bei 38 m am PC und 20 m am Handy. Ansehen im Studio: `godot --path godot -s tools/schau_auto.gd -- bild.png kombi:0.02,sport:0.3 0.6`.
  Im Browserpaket fehlen sie, dort zeichnet weiter `karosse.gd`.

## Grafik-Update: offen

1. Figuren sind einfach gebaut und der größte Abstand zu GTA. Trecker, Kart, Motorrad und Monstertruck-Fahrwerk sind noch die alten Formen.
2. Kurzes Gras zeigt von oben noch kantige Büschel. Ferne Bäume (`baumbild.bin`) sind noch die alten.
3. Straßen sind leer: Straßenmöbel aus Poly Haven (hydrant, utility_box, street_lamp, trash_can ...).
4. Feinere Oberflächen (2k) für den PC, plastische Dachkanten und Haustüren.

## Geprüft und nicht geprüft

- Alle Spieltests bestanden, nach der letzten Spieländerung gelaufen: 1 (45), 2 (51), 3 (31), 4halle 17, 4platz 11, 4drift 7, 5 (71), 6 (31), 6hoch 10, 7 (25), 10 (70), 11 (50), 12 (49), 13 (26), dazu 8 (36) und 9 (26) gegen einen lokalen Server.
- Dreiecke auf Handystufe fast wie vorher (Festival 1,30 zu 1,29 Mio., Bahnhof 0,61 zu 0,68 Mio.), gemessen vor der letzten Gras- und Heckenverdichtung. Bildspeicher etwa 40 MB mehr.
- Windows- und Android-App sind gebaut, aber nicht gestartet. Nie geprüft: echtes Handy, echter PC mit Grafikkarte (also auch die Bildrate), Gamepad, Internetbetrieb, Ton nach Gehör.
- Die Browserfassung ist nicht neu gebaut. Sie blieb absichtlich beim Stand vor dem Grafik-Update; `data/natur` und `data/autos` sind vom Web-Export ausgenommen.
  Artifact: https://claude.ai/artifact/57dBYoGnZwta8dcCo4TARb (letzte eigene Version `1798484381-af87`).

## Wartet auf den Nutzer

- Bei Godot bleiben oder wechseln (siehe oben).
- Soll der Branch nach `main`? Gefragt, keine Antwort. Es gibt keinen Pull Request.
- Das Repo ist öffentlich. Wie man es privat stellt, wurde erklärt.
- Server und Webadresse für Online, offizielle Logos und Okay der Partner (die Schriftzüge sind eigene Entwürfe), fester Android-Schlüssel, für iPhone ein Mac mit Apple-Konto.

## Arbeitsumgebung

- Weg mit dem alten Container: Godot 4.8 samt Exportvorlagen, Android-SDK, Blender-Umgebung, Poly-Haven-Downloads und der Test-Signaturschlüssel.
  Eine neu signierte Android-App lässt sich deshalb nicht über die alte installieren, die alte muss vorher runter.
- Blender kommt als Python-Modul von PyPI (`bpy` 5.3.1). Poly Haven war erreichbar, `ambientcg.com` und `download.blender.org` waren gesperrt.
- Tests: `GODOT=... tools/spieltests.sh "1 2 3 5"`. Bilder: `GODOT=... tools/ansicht.sh neu 1,4,6`, Handy-Ansicht mit `M=gl_compatibility Q=1`. Ohne Grafikkarte dauern PC-Bilder 2 bis 3 Minuten, Handy-Bilder unter einer.

## Fallen

- Handy-Renderer: MultiMesh mit `use_custom_data` ohne `use_colors` liefert zufällige Farben (Bäume wurden schwarz). Farbe ausdrücklich weiß setzen. Änderungen an Pflanzen und Licht in beiden Renderern ansehen.
- Rückseiten: Godot dreht bei `cull_disabled` die Normale um, Blattkarten müssen das zurückdrehen, sonst werden sie schwarz.
- GDScript: Einzeiler `for/if/while: a; b` nehmen den Rest der Zeile mit, danach darf nichts eingerückt folgen. `var x := <ohne Typ>` ist ein Fehler.
- Godot-Skripte mit `-s` brauchen am Ende `quit()`, sonst hängen sie.
