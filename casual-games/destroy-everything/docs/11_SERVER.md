# Eigener Server für die Online-Ausgabe (Anleitung)

> **Geplant ist Render, siehe `docs/12_RENDER.md`.** Diese Anleitung bleibt als zweiter Weg.

Stand 25.12.2026. **Es ist nichts gemietet und nichts veröffentlicht.** Das Paket in `online/host/` ist fertig und wird bei jeder Prüfung auf GitHub einmal komplett gestartet, benutzt und wieder weggeworfen.

Du brauchst das erst für die Online-Ausgabe (`docs/10_ZWEI_AUSGABEN.md`). Die Offline-Ausgabe läuft ohne Server.

## Was es kostet

| Was | Wofür | Kosten |
|---|---|---|
| Kleiner Mietserver, Ubuntu 24.04, 2 Kerne, 4 GB RAM, Standort Deutschland | Spielserver, Datenbank, Dashboard | rund 6 € im Monat (z. B. Hetzner CX23: 5,99 € mit IPv4 laut Vergleichsseiten vom Herbst 2026; **vor dem Bestellen beim Anbieter prüfen**, auch ob die Mehrwertsteuer dazukommt) |
| Eigene Adresse (Domain) | nötig für die Verschlüsselung | je nach Anbieter und Endung, wird meist jährlich bezahlt |
| Zertifikat | Verschlüsselung | kostenlos (Let's Encrypt, holt und erneuert der Server selbst) |

Loot Launch bleibt getrennt: eigener Server, eigene Datenbank, eigene Schlüssel.

## Einrichten

1. **Server bestellen:** Ubuntu 24.04. In das Feld „Cloud config" oder „User data" den Text aus `online/host/cloud-init.yml` einfügen und vorher die zwei Zeilen unter **ANPASSEN** ändern:
   - `ADRESSE`: die Adresse des Servers, zum Beispiel `spiel.example.de`;
   - `SPIELSEITE`: wo das Spiel im Browser liegt, ohne Pfad (`https://broosskyy.github.io`).
2. **Adresse eintragen:** beim Domain-Anbieter einen A-Eintrag auf die IPv4-Adresse des Servers setzen (bei IPv6 zusätzlich einen AAAA-Eintrag). Das Zertifikat kommt erst, wenn der Eintrag stimmt.
3. **Ein paar Minuten warten**, dann `https://DEINE-ADRESSE/` öffnen. Klappt es nicht, steht der Grund in `/opt/destroy-everything/erster-start.log` oder in `destroy protokoll`.
4. **Admin anlegen**, einmalig auf dem Server: `destroy admin chef`. Es fragt nach einem Passwort (mindestens 12 Zeichen).
5. **Dashboard öffnen:** `https://DEINE-ADRESSE/admin`. Beim ersten Anmelden verlangt es eine Authenticator-App. Die **Startliste** in der Übersicht zeigt, was noch fehlt (Impressum, Datenschutz, Links).
6. **Spiel verbinden:** auf GitHub die Repo-Variable `DE_ONLINE_URL` auf `https://DEINE-ADRESSE` setzen. Erst danach die Online-Ausgabe bauen.

Außerdem nötig: mit dem Anbieter den Vertrag zur Auftragsverarbeitung abschließen und Anbieter und Standort in die Datenschutzerklärung schreiben.

## Alltag

| Befehl auf dem Server | Was passiert |
|---|---|
| `destroy status` | Läuft alles? Wann war die letzte Sicherung? Wie viel Platz ist frei? |
| `destroy update` | Sichert, holt die neue Fassung von `main`, wartet auf laufende Kämpfe und wechselt. Läuft die neue Fassung nicht, kommt die alte von selbst zurück. |
| `destroy sichern` | Sichert sofort. Von selbst passiert es jeden Tag. |
| `destroy zurueckspielen backups/NAME.dump` | Holt eine Sicherung zurück. Fragt vorher nach und sichert erst den heutigen Stand. |
| `destroy messen` | Misst, wie viele Live-Arenen die Maschine schafft. Nur, wenn niemand spielt. |
| `destroy stop`, `destroy start` | Anhalten (Kämpfe dürfen zu Ende gehen, höchstens gut vier Minuten) und starten. |

- **Sicherungen** liegen auf demselben Server unter `online/host/backups/` und werden nach 14 Tagen gelöscht. Geht die ganze Maschine verloren, sind sie mit weg. Deshalb einmal pro Woche die neueste herunterladen und verschlossen aufbewahren, denn sie enthält Spielerdaten. Auch diese Kopien nach 14 Tagen löschen.
- **Gelöschte Konten** bleiben gelöscht, auch wenn eine ältere Sicherung zurückgespielt wird. Das geht nur, solange die bisherige Datenbank noch da ist.
- **Updates kommen nie von selbst.** Ein Push auf `main` ändert auf dem Server nichts.
- Die Datei `online/host/.env` enthält das Datenbank-Passwort. Sie bleibt auf dem Server.

## Später: Google-Anmeldung und Käufe

Schlüssel gehören in die Datei `online/host/google.env` auf dem Server, nie ins Repository: `GOOGLE_CLIENT_ID=…`, `GOOGLE_PLAY_PACKAGE=…`, `GOOGLE_PLAY_SERVICE_ACCOUNT=…` (in einer Zeile). Danach `destroy start`.

## Wie es abgesichert ist

- Von außen erreichbar sind nur Port 80 (leitet weiter), 443 und SSH. Spielserver und Datenbank sind es nicht.
- Der Spielserver läuft ohne Rechte und kann seine eigenen Dateien nicht ändern.
- Dashboard nur mit zweitem Faktor. Fünf falsche Passwörter sperren ein Konto für fünf Minuten.
- Je Anschluss höchstens 30 Anmeldeversuche pro Minute, 20 neue Konten am Tag und 40 Live-Verbindungen. Eine erfundene Absenderadresse hilft dabei nicht.
- Es gibt keine Zugriffsprotokolle. Adressen von Besuchern stehen nur kurz im Arbeitsspeicher; für die Kontengrenze wird ein Prüfwert gespeichert, der täglich wechselt.

## Geprüft und nicht geprüft

`python3 online/host/check.py` startet das Paket auf einem Rechner mit Docker und probiert alles durch: Einrichten, Verschlüsselung, Konto, Live-Arena, Dashboard, Sichern, Zurückspielen, Absturz, Neustart der Datenbank, Update während eines Kampfes und eine absichtlich kaputte Fassung. Dauer gut eine Minute.

**Nicht geprüft:** ein echter Mietserver, ein echtes Zertifikat, der Text für die Ersteinrichtung in einer echten neuen Maschine (nur sein Aufbau und seine Befehle), IPv6, Angriffe mit sehr vielen Rechnern gleichzeitig. Einen Alarm bei Ausfall gibt es noch nicht.
