# Online-Ausgabe auf Render (Anleitung)

Stand 25.12.2026. **Es ist nichts gemietet und nichts veröffentlicht.** Alles, was Render braucht, steht in `online/render.yaml`: Spielserver, Webseite, Dashboard und Datenbank in Frankfurt.

## Was es kostet

| Was | Kosten |
|---|---|
| Spielserver (halber Kern, 512 MB) | 7 $ im Monat |
| Datenbank (256 MB, 1 GB Platz) | 6,30 $ im Monat |
| Datenverkehr | 5 GB im Monat frei, danach 0,15 $ je GB. Ein Spieler in der Live-Arena braucht rund 65 MB je Stunde. 5 GB sind also rund 75 Spielstunden. |
| Eigene Adresse (Domain) | je nach Anbieter |

Preise laut render.com im Dezember 2026, **vor dem Bestellen dort prüfen**. Die Gratisstufe reicht nicht: Sie schläft nach 15 Minuten ein, und dabei gehen laufende Kämpfe verloren.

## Vorher nötig

- Render holt den Server aus `main`. Der Stand vom Entwicklungszweig muss also zuerst übernommen werden. Das passiert nur auf deine Freigabe.
- Impressum und Datenschutztext (`docs/store/DATENSCHUTZ_ONLINE.md`). Render ist ein Unternehmen aus den USA, die Daten liegen in Frankfurt. Beides gehört in den Text, dazu der Vertrag zur Auftragsverarbeitung mit Render.

## Einrichten

1. **Konto** auf render.com anlegen, Zahlungsart hinterlegen, GitHub verbinden. Dabei nur das Repository `marketing-studio` freigeben.
2. **New → Blueprint**, das Repository wählen, Zweig `main`. Bei **Blueprint Path** eintragen: `casual-games/destroy-everything/online/render.yaml`.
3. Render zeigt, was es anlegt, und fragt nach zwei Werten: `GOOGLE_CLIENT_ID` und `GOOGLE_PLAY_SERVICE_ACCOUNT`. Beide dürfen vorerst leer bleiben. Verlangt Render einen Wert, ein Minus eintragen und später ersetzen. **Prüfen, dass genau ein Server und eine Datenbank angelegt werden**, dann bestätigen. Ab hier kostet es Geld.
4. In den Einstellungen des Blueprints **Auto Sync auf No** stellen. Sonst ändert eine neue `render.yaml` auf `main` die Einrichtung von selbst.
5. Warten, bis der Server „Live" anzeigt, und seine Adresse öffnen (`https://….onrender.com`). Die Webseite des Spiels erscheint.
6. **Admin anlegen**, einmalig: beim Server auf **Shell**, dann `python3 server.py --create-admin chef`. Es fragt nach einem Passwort (mindestens 12 Zeichen).
7. **Dashboard** öffnen: Adresse plus `/admin`. Beim ersten Anmelden verlangt es eine Authenticator-App. Die **Startliste** zeigt, was noch fehlt. Dort muss auch „Besucher werden einzeln erkannt" grün sein.
8. **Eigene Adresse:** beim Server unter Settings → Custom Domains eintragen und beim Domain-Anbieter den angezeigten CNAME setzen. Das Zertifikat holt Render selbst. Liegt die Domain bei Cloudflare, dort „DNS only" wählen, sonst sieht der Server falsche Absender.
9. **Spiel verbinden:** auf GitHub die Repo-Variable `DE_ONLINE_URL` auf die endgültige Adresse setzen. Sie steckt danach fest in der App, also erst die eigene Domain einrichten und dann bauen.
10. In Render unter Notifications die **E-Mail bei Ausfall** einschalten.

## Alltag

- **Neue Fassung:** beim Server auf **Manual Deploy → Deploy latest commit**. Von selbst passiert nichts. Render startet die neue Fassung neben der alten. Neue Spieler landen auf der neuen, laufende Kämpfe gehen auf der alten zu Ende.
- **Zurück zur alten Fassung:** unter Events beim früheren Eintrag auf **Rollback**.
- **Sicherungen:** Render kann die Datenbank auf jeden Zeitpunkt der letzten Tage zurückholen (im kleinsten Tarif 3 Tage). Zusätzlich einmal pro Woche bei der Datenbank unter Recovery einen **Export** anlegen, herunterladen und verschlossen aufbewahren, denn er enthält Spielerdaten. Exporte, die älter als 14 Tage sind, löschen. So steht es im Datenschutztext.
- **Nach dem Zurückholen** legt Render eine neue Datenbank an. In der Shell des Servers `python3 server.py --db NEUE_ADRESSE --forget-from ALTE_ADRESSE` ausführen, damit gelöschte Konten gelöscht bleiben. Danach beim Server `DESTROY_DB` umstellen.
- **Nie mehr als eine Instanz einstellen.** Live-Arenen liegen im Arbeitsspeicher, zwei Server wüssten nichts voneinander.

## Später: Google

`GOOGLE_CLIENT_ID` und `GOOGLE_PLAY_SERVICE_ACCOUNT` (der ganze Schlüssel in einer Zeile) werden beim Server unter Environment eingetragen, nie im Repository. Wie du daran kommst, steht in `docs/13_GOOGLE_KAEUFE.md`.

## Geprüft und nicht geprüft

`python3 online/dev/render_check.py` baut den Server genau nach `render.yaml` und startet ihn mit denselben kleinen Größen in Docker: 40 Spieler in zehn Live-Arenen, dazu ein Update mitten im Kampf. Dauer rund eine Minute.

- 40 Spieler gleichzeitig: jeder bekommt rund 20 Schritte pro Sekunde, der Server braucht dafür 45 von 512 MB.
- Dabei gefunden und behoben: Jede Anmeldung behielt 16 MB Speicher. Nach rund 30 Anmeldungen wäre der Server auf Render abgestürzt. Und bei vielen gleichzeitigen Verbindungen wurden einige abgewiesen.

**Nicht geprüft:** Render selbst. Dort gibt es noch kein Konto. Ob Render jede Zeile der `render.yaml` annimmt, zeigt sich erst in Schritt 3, und dort wird vor dem Bestätigen nichts angelegt. Ein halber Kern bei Render kann langsamer sein als der im Nachbau.
