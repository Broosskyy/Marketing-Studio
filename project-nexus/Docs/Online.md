# Online-Modus

Stand: erster Ausbau von V2. Was hier unter „umgesetzt“ steht, gibt es als Code. Was unter „geplant“ steht, gibt es nicht.

**Woran die Aussagen hängen:** Server und Testclients sind echte, getrennte Prozesse und sprechen über echte UDP-Verbindungen, aber alle auf einem Rechner. Verzögerung und Paketverlust werden im Client künstlich zugefügt. Die Unity-Seite wurde gegen Unity 6 übersetzt und in der Simulation aus `Tools/sim` gespielt. In Unity selbst, in einem fertigen Build, über ein Heimnetz oder über das Internet ist der Online-Modus **noch nicht** gelaufen.

## Aufbau

```
Unity-Client                          Server (Konsole oder Thread im Spiel)
Runtime/Net/NetPlay     Eingabe  ──►  Core/Net/Server      Anmeldung, Räume, Suche, Gruppen
Core/Net/Client         Vorhersage    Core/Net/Room        Ablauf eines Raums
        ▲                             Core/Net/Match       Spielregeln, Treffer, Punkte
        └── Zustand, 30 Mal je Sekunde Core/Net/Bank        Konten, Kassenbuch, Handel
```

- **Gemeinsamer Kern ohne Unity.** Bewegung, Waffen, Arenen und Modi liegen in `Core/Net`. Client und Server rechnen mit demselben Code und denselben Daten. Eine Prüfsumme über Regeln und Arenen wird beim Verbinden verglichen.
- **Der Server entscheidet.** Der Client schickt nur Tasten und Blickrichtung. Position, Treffer, Munition, Schaden, Punkte und Belohnungen rechnet der Server.
- **Takt:** 60 Rechenschritte je Sekunde, 30 Pakete je Sekunde in beide Richtungen. Ein Zustand enthält nur die Änderungen gegenüber dem letzten bestätigten.
- **Vorhersage:** Der eigene Körper reagiert sofort. Weicht der Server ab, rechnet der Client ab dieser Stelle neu und gleicht den Unterschied weich aus.
- **Andere Personen** werden um etwa 90 ms verzögert gezeigt, damit fehlende Pakete nicht ruckeln. Beim Schuss stellt der Server die Ziele auf den Stand zurück, den die schießende Person gesehen hat, höchstens 0,3 Sekunden. Für fliegende Geschosse gibt es das nicht.
- **Verbindung:** Der Server legt erst nach einer beantworteten Rückfrage etwas an, gefälschte Absender kosten ihn daher fast nichts. Inhalte sind verschlüsselt und gegen Veränderung geschützt. Das Verfahren ist aus bekannten Bausteinen selbst zusammengesetzt (RSA, AES, HMAC) und **nicht unabhängig geprüft**.
- **Abbruch:** Der Platz bleibt 45 Sekunden frei. Der Client kommt mit seiner Sitzung zurück und setzt das laufende Spiel fort.

## Umgesetzt

**Modi**, jeweils mit Lobby, Countdown, Spiel, Verlängerung oder Unentschieden, Ergebnis, Belohnung und Rückkehr in die Lobby:

| Modus | Plätze | Ende |
|---|---|---|
| Team-Gefecht | 10 | 75 Punkte oder 7 Minuten |
| Jeder gegen jeden | 8 | 30 Punkte oder 7 Minuten |
| Herrschaft | 10 | 200 Punkte aus drei Zonen oder 8 Minuten |
| Waffenleiter | 8 | zehn Waffen, zuletzt die Klinge |
| Brandung | 4 | sechs Wellen, gemeinsam gegen Kreaturen |

- Zwei Regelsätze, unabhängig vom Modus: **Held** (Schild, Doppelsprung, Ausweichen, Schweben) und **Taktisch** (kein Schild, langsamer, genauer).
- Drei Arenen. Das Spiel kleidet dieselben Kollisionsdaten, mit denen der Server rechnet, mit Bauteilen der Stadt ein.
- Schnelle Suche, private Räume mit Code, Gruppen, Freunde, Chat mit Tempobegrenzung, Stummschalten, Meldungen. Freie Plätze füllen Bots, sie heißen überall „BOT“.
- **Konten:** Gastkonto mit zufälligem Geheimnis. Der Server speichert davon nur den Hash. Das Geheimnis liegt auf dem Gerät in `nexus_online.json`, ohne zusätzlichen Schutz. Geht es verloren, ist das Konto weg.
- **Getrennter Fortschritt:** Online-Credits, Stufe und Gegenstände gehören dem jeweiligen Server und mischen sich nie mit dem Einzelspieler-Spielstand. Neue Konten starten mit 500 Credits, mehr als 3000 am Tag lassen sich nicht erspielen. Kaufen kann man Credits nicht.
- **Wirtschaft:** Laden, direkter Tausch und Auktionshaus. Jede Buchung steht doppelt in einem Journal und wird auf die Platte geschrieben, bevor der Client eine Bestätigung bekommt. Jede Anfrage trägt eine Nummer, eine Wiederholung wird erkannt. Gebühren nehmen Geld aus dem Kreislauf: 5 % beim Tausch, 2 % beim Einstellen (mindestens 5), 8 % beim Verkauf.
- **Übung und eigener Server** laufen als Thread im Spiel, mit derselben Serverklasse.
- **Browser:** Die WebGL-Version kann keine UDP-Verbindungen öffnen. Der Menüpunkt erklärt das, statt etwas vorzutäuschen.

## Gemessen

Bedingungen: ein Linux-Rechner mit 4 Kernen, auf dem gleichzeitig andere schwere Aufgaben liefen (Last um 20), .NET 6 aus dem Unity-Editor, alles über `localhost`. Die Bandbreite zählt den Inhalt der UDP-Pakete. Die Paketköpfe kommen mit etwa 7 kbit/s je Richtung dazu.

| | 16 Clients, 3 Räume | 64 Clients, 8 Räume |
|---|---|---|
| Empfang je Client, Mittel | 32 kbit/s | 32 kbit/s |
| Senden je Client, Mittel | 18 kbit/s | 18 kbit/s |
| Rechenschritt des Servers, Median | 0,18 ms | 0,59 ms |
| 95 % darunter | 0,39 ms | 1,13 ms |
| 99 % darunter | 2,6 ms | 3,0 ms |
| längster einzelner Schritt | 108 ms | 149 ms |
| Prozessorzeit | 3,4 % eines Kerns | 4,4 % eines Kerns |

Ein Schritt hat 16,7 ms Zeit. Die langen Einzelschritte fallen vermutlich in den Start, wenn Code zum ersten Mal übersetzt wird. Untersucht ist das nicht. Die Testclients spielten mit Bots, nicht mit Menschen.

**Ganze Spiele mit Störung** (`test.py modes`, fünf Modi mit je zwei Clients, 80 und 40 ms Verzögerung, 20 und 10 ms Schwankung, 2 und 1 % Verlust je Richtung): Beide Clients und das Protokoll des Servers melden in allen Modi dasselbe Ergebnis. 28 bis 33 kbit/s Empfang, 14 bis 16 kbit/s Senden. Der Vorhersagefehler liegt im Mittel unter 2 mm, 99 % der Werte unter 6 cm, der größte einzelne lag bei 0,8 m.

**Schummelversuche** (`test.py cheat`): Vierfach so viele Eingaben bringen keinen Vorteil (19 m statt 43 m in fünf Sekunden) und keine schnellere Schussfolge (34 statt 36 Schüsse). Behauptete Munition und Positionen haben keine Wirkung. 20.000 Zufallspakete stören den Betrieb nicht.

**Harter Abbruch** (`test.py crash`): Der Server wurde während laufender Tauschgeschäfte dreimal mit `kill -9` beendet. In den Läufen mit 190 bis 317 Tauschgeschäften ging nichts verloren und nichts wurde verdoppelt. Ein Stromausfall ist etwas anderes und wurde nicht geprüft.

**Unity-Seite in der Simulation:** Testlauf `online` mit 41 Prüfungen, darunter Übung mit zwei Modi, eigener Server, zweiter Client über UDP, Freunde, Laden und Auktion. Dazu `test.py unity` gegen einen getrennten Server- und Clientprozess im Team-Gefecht und in der Waffenleiter, mit gleichem Ergebnis auf allen Seiten.

## Bekannte Grenzen

- Keine Erkennung von Zielhilfen. Wer den Client verändert, kann außerdem Gegner durch Wände sehen, weil der Server alle Positionen im Raum schickt. Auch die Streuung der Waffen ist berechenbar.
- Die Suche achtet nur auf freie Plätze, nicht auf Spielstärke.
- Fähigkeiten, Flug, Fahrzeuge und die offene Stadt gibt es online nicht.
- Ein Raum lebt im Speicher. Stürzt der Server ab, ist das laufende Spiel weg, Konten und Handel bleiben.
- Auf dem Handy fehlt die Touch-Steuerung für diesen Modus, es braucht einen Controller.
- Windows, Docker-Image, Mono und IL2CPP sowie Heimnetz und Internet sind ungeprüft.

## Geplant, nicht vorhanden

| Thema | Was fehlt |
|---|---|
| Regionen | Verzeichnis der Server, Auswahl nach Ping, zentrale Konten |
| MMO-Welt | Aufteilung der Stadt auf mehrere Server, Übergabe zwischen Zonen, nur Sichtbares senden, Gilden, Dungeons, Raids. Der heutige Aufbau ist für Räume mit bis zu 24 Körpern gemacht und trägt das nicht |
| Sprachchat | alles, samt Meldungen und Jugendschutz |
| Schummelschutz | Auswertung verdächtiger Treffer, Aufzeichnung zum Nachprüfen, Schutz des Clients |
| Moderation | Meldungen landen heute in einer Datei. Es braucht Werkzeuge, Zuständige, Fristen und Einspruch |
| Datenschutz | Rechtsgrundlage, Datenschutzerklärung, Auskunft, Löschung auf Wunsch, Aufbewahrungsfristen, Altersprüfung. Vor einem öffentlichen Server rechtlich prüfen lassen |
| Plattformübergreifend | Anmeldung über verschiedene Geräte, Übertragung und Wiederherstellung von Konten |
| Konsolen | Zugang zu den Entwicklungsprogrammen, vorgeschriebene Anmelde-, Freundes- und Meldesysteme der Hersteller, Zertifizierung |
| Browser | anderer Transportweg, zum Beispiel WebSocket oder WebTransport |

Betrieb und Tests: [Server/README.md](../Server/README.md).
