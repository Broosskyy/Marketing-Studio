# Nexus-Server

Eigenständiger Server für den Online-Modus. Er rechnet alle Spiele, verwaltet Konten, Räume, Gruppen und Handel und braucht weder Unity noch eine Datenbank. Die Regeln kommen aus denselben Quelldateien wie im Spiel (`Unity/Assets/Nexus/Core`), Server und Spiel müssen deshalb aus demselben Stand gebaut sein. Passen Version oder Spieldaten nicht zusammen, lehnt der Server die Verbindung mit einer klaren Meldung ab.

Aufbau, Messwerte und offene Punkte: [Docs/Online.md](../Docs/Online.md).

## Ohne eigenen Server spielen

- **Übung mit Bots:** im Titelmenü „Online“, dann „Übung mit Bots“. Läuft ohne Netzwerk, ohne Belohnungen, es wird nichts gespeichert.
- **Im Heimnetz:** eine Person wählt „Auf diesem PC hosten“, die anderen tragen die angezeigte Adresse ein und wählen „Verbinden“. Fragt die Firewall nach, UDP-Port 27960 im privaten Netz erlauben.

## Bauen

Mit einem .NET SDK ab Version 8, im Ordner `project-nexus`:

```sh
dotnet publish Server/NexusServer.csproj -c Release -o Server/out
dotnet Server/out/nexus-server.dll --data Server/data
```

Ohne SDK, mit Compiler und Laufzeit einer Unity-Installation (`UNITY_DATA` zeigt auf `Editor/Data`):

```sh
python3 Server/build.py
$UNITY_DATA/NetCoreRuntime/dotnet Server/out/nexus-server.dll --data Server/data
```

Unter Windows sind die Befehle gleich, nur mit `\` in den Pfaden und `python` statt `python3`. Der Server ist dort bisher nicht getestet.

Docker:

```sh
docker build -f Server/Dockerfile -t nexus-server .
docker run -it -p 27960:27960/udp -v nexus-data:/data nexus-server
```

Das Docker-Image wurde noch nicht gebaut, hier stand kein Docker zur Verfügung.

## Einstellungen

| Option | Standard | Bedeutung |
|---|---|---|
| `--port` | 27960 | UDP-Port |
| `--data` | `data` | Ordner für Konten, Journal, Schlüssel und Meldungen |
| `--name` | Nexus server | Name, den die Spielenden sehen |
| `--max` | 128 | Höchstzahl der Verbindungen |
| `--max-per-host` | 16 | Verbindungen je IP-Adresse |
| `--local` | aus | nur von diesem Rechner erreichbar |
| `--lobby`, `--countdown`, `--result` | 10, 5, 8 | Sekunden für Lobby, Countdown und Ergebnis |
| `--grace` | 45 | so viele Sekunden bleibt der Platz nach einem Verbindungsabbruch frei |
| `--time`, `--score` | nach Modus | kürzere Spiele zum Testen |
| `--fast-key` | aus | kleinerer Schlüssel, nur für Tests |

Befehle in der Konsole: `status`, `people`, `audit`, `grant <Konto> <Gegenstand> <Anzahl>`, `kick <Konto>`, `mute <Konto> <Minuten>`, `ban <Konto>`, `unban <Konto>`, `quit`. `audit` rechnet das ganze Kassenbuch nach.

## Im Internet betreiben

Es gibt keinen offiziellen Server, und nichts davon wurde bisher ins Netz gestellt. Wer selbst einen betreibt, sollte Folgendes tun:

1. Nur **UDP 27960** nach außen öffnen, zu Hause als Portweiterleitung im Router. Manche Anschlüsse (DS-Lite, CGNAT) lassen keine eingehenden Verbindungen zu, dann hilft nur ein gemieteter Rechner.
2. Den Server unter einem eigenen Benutzer ohne besondere Rechte laufen lassen.
3. Den Datenordner regelmäßig sichern. Er enthält `server.key`. Geht dieser Schlüssel verloren, warnt das Spiel alle bisherigen Gäste vor einem falschen Server.
4. Adresse und Fingerabdruck des Schlüssels über einen vertrauenswürdigen Weg weitergeben. Der Server zeigt den Fingerabdruck beim Start. Das Spiel merkt sich den Schlüssel bei der ersten Verbindung und prüft ihn danach jedes Mal, die allererste Verbindung ist also Vertrauenssache.
5. Vor einem öffentlichen Betrieb die rechtlichen Punkte in `Docs/Online.md` klären (Datenschutz, Meldungen, Moderation).

Beispiel für systemd:

```ini
[Service]
User=nexus
WorkingDirectory=/srv/nexus
ExecStart=/usr/bin/dotnet /srv/nexus/nexus-server.dll --data /srv/nexus/data
Restart=on-failure
[Install]
WantedBy=multi-user.target
```

Diese Datei ist ein Beispiel und wurde hier nicht erprobt. Getestet ist, dass der Server auf `SIGTERM` sauber endet.

## Testen

```sh
python3 Server/test.py modes          # einzelne Teile
python3 Server/test.py all            # alles, nacheinander
python3 Server/test.py unity gun      # Spielcode in der Simulation gegen echten Server und zweiten Client
```

| Teil | Prüft |
|---|---|
| `rules` | alle Modi und Regelsätze ohne Netz: jedes Spiel endet nach seinen eigenen Regeln |
| `modes` | fünf Server mit je zwei Clients in eigenen Prozessen, mit Verzögerung und Paketverlust, ganze Spiele |
| `cut` | Verbindungsabbruch mitten im Spiel und Rückkehr |
| `social` | Gruppen, Freunde, Chat, Stummschalten, Meldungen, private Räume |
| `cheat` | zu schnelle Eingaben, gefälschte Werte, Zufallspakete, falsche Version, falscher Schlüssel |
| `eco` | Laden, Tausch, Auktionen, doppelte und veraltete Anfragen |
| `crash` | Server wird während laufender Tauschgeschäfte hart beendet, danach muss alles stimmen |
| `load16`, `load64` | Bandbreite und Rechenzeit |
| `unity` | die Unity-Seite des Spiels, aber in der Simulation aus `Tools/sim` und nicht in Unity |

`NEXUS_SERVER` und `NEXUS_CLIENT` testen andere Builds, zum Beispiel `NEXUS_SERVER="dotnet Server/out/nexus-server.dll"`.
