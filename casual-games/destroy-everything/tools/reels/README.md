# Instagram-Reels aus echtem Gameplay

Erzeugt die acht Reels, den Trailer im Querformat (`render wide`), die Titelbilder und das Profilbild. Alles entsteht aus dem Spiel selbst: Ein Bot spielt nach
den normalen Regeln, Godot zeichnet Bild für Bild auf (nie in Echtzeit, daher immer ruckelfrei), Musik und Geräusche
kommen aus dem Spiel. Fertige Texte stehen in `docs/social/INSTAGRAM.md` (Deutsch) und `docs/social/INSTAGRAM_EN.md` (Englisch).

```bash
export GODOT=/pfad/zu/godot REEL_WORK=/tmp/destroy-reels
tools/reels/reels.sh setup                      # Kopie des Projekts, Bildebenen, Profilbild
tools/reels/reels.sh record                     # alle Szenen aus jobs.txt (etwa 15 Minuten auf 4 Kernen)
tools/reels/reels.sh covers                     # Titelbilder
tools/reels/reels.sh render grow boss trailer run skins bosses defense arena wide
tools/reels/reels.sh check /tmp/destroy-reels/out/*.mp4
```

**Trailer und Teaser (1 bis 6)** kommen aus der 3D-Arena, gefilmt mit einer eigenen Kamera (`film.gd`, `film_arena.gd`). Der Kampf, die
Modelle und die Effekte sind die des Spiels, nur die Kamera ist nicht die der Spieler. Hochformat und Querformat werden getrennt aufgenommen:

```bash
tools/reels/reels.sh film tall; tools/reels/reels.sh film wide          # Szenen aus film_jobs.txt, etwa 40 Minuten auf 4 Kernen
tools/reels/reels.sh cinema tall trailer arrive bigger six looks last_hit
tools/reels/reels.sh cinema wide trailer arrive six last_hit
```

Der Schnitt steht in `cinema.py`. Die Filmszenen enthalten keine Wörter und gelten für beide Sprachen.

**Englische Fassung:** `REEL_LANG=en` vor `record`, `covers` und `render` setzen. Auch die Szenen ohne Anzeigen müssen neu
aufgenommen werden, weil auf dem Spielfeld kleine Wörter stehen (WARNUNG, KÜHLRELAIS). Gleicher Lauf, gleicher Schnitt; die Dateien
liegen in `out/en`. Neue Wörter im Schnitt immer als `L("deutsch", "englisch")` eintragen.

- `jobs.txt`: eine Zeile je Szene. Gleiche Werte ergeben immer denselben Lauf, deshalb lässt sich derselbe Moment mit
  verschiedenen Skins aufnehmen. `reels.sh try region=0 stage=4 seed=6 …` spielt eine Szene ohne Bild und sagt, wie der
  Bosskampf ausgeht.
- `edits.py`: der Schnitt. Zeiten der Aufnahme in Sekunden, alles andere in Taktschlägen der Musik.
- `kit.py`: Schrift, Endkarte, Musik, Mischung (-14 LUFS), 1080x1920 mit 30 Bildern pro Sekunde.
- Wichtiges bleibt zwischen y=270 und y=1500, darüber und darunter liegen Instagrams eigene Knöpfe und Texte.

Regeln: nur Inhalte zeigen, die in der veröffentlichten Fassung wirklich stecken. Kein Mehrspieler-Bild, solange er nicht
live ist, kein Verweis auf den Play Store vor der Veröffentlichung dort. Videos und Aufnahmen gehören nicht ins Repository.

## 2D trailer and teasers

`flat_jobs.txt` are close shots of the 2D arena without words (`reels.sh flat tall|wide`), `flat.py` cuts them together with
the large pictures of the game: boss duels, the four stages of the mech, the skins (`reels.sh flat_cut tall|wide trailer giant
duels shot_of_you boom towers`, covers with `flat_covers`). Which seconds of a run are worth filming tells
`record.gd -- scout=3 region=0 seed=3 stage=6 level=20 gear=2 secs=50` with `--headless`. The tower defense shots (`td_*`) are in `jobs.txt`.
The picture of the Glitch Tyrant has to lie in `$REEL_WORK/art/tyrant.png` (900 px, from `art/arena_v070/glitch_tyrant.svg`).
