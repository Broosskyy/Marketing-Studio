# Startbild, Menühintergrund, App-Icon und Store-Vorschaubild

- `splash.html` ist das Bild: Logo, Hintergrund, Held-Mech (`art/wave01/player/player_mk4.webp`), brennende Stadt mit Explosionen, zwei Sätze, „Made with Godot“.
- `menu.html` ist der Hintergrund des Hauptmenüs: dieselbe brennende Stadt, ohne Logo und Mech, die zeigt die Menükarte. Quadratisch (1600×1600), damit er hochkant und quer den Bildschirm füllt. Die getroffenen Türme stehen in der Mitte, so sieht man ihr Feuer auf dem Handy über der Menükarte.
- `icon.html` ist das App-Icon (Play-Store-Icon und Android-Ebenen für adaptive Icons), `feature.html` das Store-Vorschaubild (1024×500).
- `scene.js` enthält die gemeinsame Szene (Stadt, Explosionen, Funken). Alles ist zufällig, aber mit festem Startwert, deshalb ergibt jeder Lauf dasselbe Bild.
- `node tools/splash/render.js` schreibt alle Bilder:
  - `art/boot_splash.png`: Godot-Startbild;
  - `art/boot_background.webp`: dasselbe Bild ohne Sätze und Godot-Logo, Hintergrund des Ladebildschirms;
  - `art/menu_background.webp`: Hauptmenü (und abgedunkelt hinter dem Tower-Defense-Start);
  - `art/icon/*`: App-Icon und Android-Startsymbol;
  - `docs/store/screenshots/play_icon_512.png` und `play_feature_1024x500.png`.
- Die Sätze stehen fest im Bild, weil Godot das Startbild zeigt, bevor irgendein Skript läuft. Sie sind deshalb nur auf Deutsch.

Godot-Logo (`godot_icon.png`, `godot_word.png`, aus dem Godot-4.8-Programm entnommen): Andrea Calabró, Lizenz CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Unverändert verwendet, nur verkleinert.
