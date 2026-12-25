# Abgleich mit dem Portal

`nexus-sync.cmd` bringt Bilder, Filme, Berichte, Messwerte und Dokumente von Nexus Ascension ins Portal. Es braucht nur das Python des Projekts (mit PIL) und ffmpeg.

## Einmal einrichten

1. `nexus-sync einrichten` legt den Einstellungsordner `project-nexus/.pipeline/portal` an. Er liegt nicht im Git.
2. In `einstellungen.json` unter `adresse` die Adresse des Portals eintragen.
3. In `schluessel.txt` den Schlüssel des Werkzeugs ablegen, denselben wie `NEXUS_SYNC_KEY` auf dem Server.

Weitere Einstellungen: `wurzeln` sind die Projektordner, der erste mit einem Ordner `Docs` liefert Dokumente und Prüfrunde, der letzte die Archive. `fertig` nennt die abgeschlossenen Versionen: Steht eine Version dort, gelten ihre Inhalte als final, vorher als Zwischenstand. `grenze_mb`, `warnung_mb`, `prozesse` und `ruhezeit_s` begrenzen Speicher, Rechenlast und Wartezeit, `ffmpeg` darf leer bleiben, wenn es im Suchpfad liegt.

Eine abgeschlossene Version kommt mit Build und Bildern nach `Unity/Builds/Archiv-<Version>/Windows` und `…/Shots`. Gibt es diesen Ordner für die Version des Projekts, liest das Werkzeug Prüfrunde und Build nur von dort. Ein späterer Versuchsbuild in `Unity/Builds/Windows` gilt deshalb nie als die fertige Version. Trägt das Projekt eine neue Versionsnummer, zählt wieder `Unity/Shots`.

## Von selbst

- **Nach jedem Commit:** `post-commit` aus diesem Ordner nach `.git/hooks/post-commit` kopieren. Neue Dokumente und Bilder gehen dann im Hintergrund ins Portal, der Commit wartet nicht darauf.
- **Nach einer Prüfrunde:** ans Ende des Skripts, das die Runde startet:

      nexus-sync.cmd nach-pruefung <Projektordner>/Unity/Shots

Beides braucht den laufenden PC. Ist er aus, holt der nächste Lauf alles nach. Von selbst gilt nur die Obergrenze von 800 MB, die Rückfrage ab 600 MB entfällt.

## Wenn der Speicher knapp wird

Eine neue Version ersetzt viele Bilder. Passt sie nicht mehr hinein, geben abgelöste Fassungen ihre großen Dateien ab, die ältesten zuerst: zuerst Bilder in voller Auflösung und Filme, danach bei Fassungen, die zwei oder mehr zurückliegen, auch die mittlere Größe. Ganz bleiben die aktuelle Fassung, die zuletzt freigegebene und alles in gültigen Review-Paketen. Texte, Werte, Vorschaubilder und Beurteilungen bleiben immer. Die Originale am PC rührt das Werkzeug nie an.

## Befehle

| Befehl | Was er tut |
|---|---|
| `nexus-sync` | sucht, wandelt um und lädt hoch, was neu ist |
| `nexus-sync --probe` | zeigt nur, was geschehen würde |
| `nexus-sync --nur waffen` | nur ein Bereich |
| `nexus-sync --ja` | auch dann, wenn das Portal über 600 MB käme. Bei 800 MB ist immer Schluss |
| `nexus-sync --alle-bilder` | auch fast unveränderte Bilder als neue Fassung |
| `nexus-sync kopplung` | einmaliger Link für ein neues Handy, auch als QR-Code |
| `nexus-sync rueckmeldungen` | schreibt Freigaben, Änderungswünsche und Kommentare in `rueckmeldungen.md` und `.json` |
| `nexus-sync antwort <inhalt> <text>` | antwortet zu einem Inhalt, mit `--ueberarbeitet` gilt der Wunsch als erledigt |
| `nexus-sync speicher` | Belegung im Portal und am PC |
| `nexus-sync aufraeumen` | blendet aus, was es am PC nicht mehr gibt. Gelöscht wird nichts |
| `nexus-sync neu-aufbauen` | vergisst den gemerkten Stand und gleicht alles neu ab |
| `nexus-sync nach-pruefung <Shots-Ordner>` | für das Ende eines Builds oder einer Prüfrunde. Endet immer ohne Fehlerwert, damit das Portal nie einen Build aufhält |

## Was hochgeladen wird

Nur, was in `freigabe.json` steht. Jede Regel nennt Quelle, Muster, Bereich, Art, Herkunft, Stand und Titel. Alles andere wird gezählt und bleibt am PC. Danach prüft `nexus/guard.py` noch einmal: Schlüssel, Namen, Adressen und Protokolle halten einen Inhalt an, Pfade des PCs werden aus Texten entfernt und das steht im Protokoll.

Neue Bilder einer Prüfrunde kommen über die Regeln von selbst hinein, sobald der Bericht ihres Teils fertig ist. Bilder, die sich kaum verändert haben, behalten ihre Fassung und damit ihre Freigabe.

## Aufbau

- `nexus/catalog.py` sammelt die Inhalte, `nexus/parts/` liest dafür die Dokumente und Berichte.
- `nexus/run.py` vergleicht mit dem letzten Stand, wandelt um (`media.py`) und lädt hoch (`api.py`), in kleinen Päckchen. Nach einer Unterbrechung geht es beim letzten Päckchen weiter.
- `nexus/quiet.py` wartet, solange eine Messung des Spiels allein laufen will.
- Tests: `python -m unittest discover -s tests` in diesem Ordner.
