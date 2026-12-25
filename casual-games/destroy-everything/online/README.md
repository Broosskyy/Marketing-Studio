# Destroy Everything server (lokal) · Konto, Cloud-Speicher, Admin-Dashboard

## Schnellstart (nur auf deinem Rechner, kostet nichts)

```
cd casual-games/destroy-everything/online
python3 server.py --create-admin chef                      # einmalig: Admin anlegen (fragt nach Passwort, mind. 12 Zeichen)
python3 server.py --test-payments                          # Server starten: http://127.0.0.1:8080
```

- **Admin-Dashboard:** http://127.0.0.1:8080/admin, nur von diesem Rechner erreichbar (auf Vercel mit `DESTROY_ADMIN_REMOTE=1` über HTTPS).
- **Spiel mit Server (Desktop):** `godot --path casual-games/destroy-everything -- --online=http://127.0.0.1:8080`. Dann erscheint im Menü ONLINE mit Registrieren, Anmelden, Cloud-Speicher und Konto löschen.
  - Ohne diese Startoption und in allen Release-Builds bleibt das Spiel offline.
- **Demo-Daten:** `DESTROY_ADMIN_PASSWORD=... python3 dev/seed_demo.py` (Server mit `--test-payments` auf Port 8787 bzw. `DESTROY_URL`).
- **Webseite:** http://127.0.0.1:8080/ (Registrieren, Anmelden, Konto, Downloads, Support).
- **Tests:** `python3 -m unittest test_server test_arena test_live test_gate test_services test_store test_google`. Klick-Prüfungen im Browser: `dev/admin_ui_check.js`, `dev/site_ui_check.js`. Der Ende-zu-Ende-Test im Spiel ist `tools/online_e2e.gd` (siehe Kopf der Datei).

### Was der Server kann

| Bereich | Stand |
|---|---|
| Konto | Registrieren, Anmelden, Abmelden, Passwort ändern, Daten-Export (DSGVO-Auskunft), Konto löschen. Beim Löschen werden Name, Passwort, Cloud-Stände, Items, Freunde und Gilde entfernt; Matches bleiben anonym. Passwörter werden mit scrypt gespeichert. |
| Cloud-Speicher | Bis zu 200 KB pro Stand, die letzten 10 Revisionen bleiben erhalten. Ein älteres Gerät überschreibt nie unbemerkt (Konflikt mit Rev.-Nummer). Im Spiel wird vor dem Laden eine Sicherung angelegt. Der geladene Stand läuft durch dieselbe Prüfung wie eine Speicherdatei. |
| Shop | Artikel und Pakete (nur Kosmetik und Materialien gegen erspielte Münzen) im Dashboard bearbeitbar: Preis, Inhalt, Zeitraum, Grenzen. **Nur Testzahlungen** mit `--test-payments`, ohne echtes Geld. Die Google-Play-Prüfung ist vorbereitet und gegen nachgebaute Google-Antworten getestet. Erstattung entzieht die Items. |
| Gutscheine, Postfach | Codes mit Laufzeit und Mengengrenze, Geschenke und Nachrichten an einzelne oder alle Spieler. Jedes Geschenk wird genau einmal gutgeschrieben. |
| Freunde, Gilden | Anfragen, Einladungen, Blockieren, Melden; Gildenwand, Rollen, Wochenziel mit Belohnung. |
| Live-Arena | Koop gegen fünf Wellen und einen Boss (1–4 Spieler), jeder gegen jeden, 2 gegen 2. Vier Schauplätze mit eigener Gefahr, vier schnelle Zeichen statt Chat. Spielersuche, Lobby-Code, Wochenrangliste, Tagesbelohnung. Dauerverbindung (WebSocket) unter `/arena/live`, 20 Schritte pro Sekunde, jeder Treffer wird auf dem Server entschieden. |
| Support | Anfragen aus Spiel und Webseite, Antworten im Dashboard. |
| Google-Anmeldung | vorbereitet, gegen nachgebaute Antworten getestet; braucht eine Client-ID von dir. |
| Belohnungsvideos | Protokoll mit Tageslimit und Schutz gegen doppelte Einlösung. Ohne Werbeanbieter: echte Prüfung (AdMob-Serverbestätigung) fehlt noch. Standardmäßig aus. |
| Einstellungen | Wartungsmodus, Neuigkeit im Spiel (DE/EN), Shop/Werbung an/aus, Tageslimits, `version.json` für den Update-Hinweis. |
| Admin-Dashboard | Übersicht (Spieler, neu, aktiv pro Tag/7/30 Tage, Cloud, Käufe, Werbung, Weltboss, Diagramme), Spieler suchen und Details (sperren mit Grund, abmelden, umbenennen, Passwort zurücksetzen mit Einmal-Passwort, Items vergeben/entziehen, Cloud-Stand ansehen/wiederherstellen, Weltboss-Treffer löschen, Daten exportieren, Konto löschen), Käufe und Erstattungen, Werbung, Gilden (umbenennen/auflösen) und Ranglisten, Einstellungen, Admins mit Rollen (support/admin/owner), Protokoll jeder Admin-Aktion. |
| Sicherheit | Admin-Konten getrennt von Spielerkonten. Zwei-Faktor-Anmeldung mit Authenticator-App (Pflicht mit `DESTROY_REQUIRE_TOTP=1`). 5 Fehlversuche führen zu 5 Minuten Sperre (Spieler: 10 Fehlversuche, 10 Minuten), in der Datenbank gezählt. Sitzung 8 Stunden. Strenge Content-Security-Policy, kein Inline-Skript. Gesperrte Spieler verschwinden aus den Ranglisten. |

### Live-Arena betreiben
- **Fertiges Paket:** `host/` mit Verschlüsselung, Postgres, täglicher Sicherung und Update mit Rückfall. Anleitung: `docs/11_SERVER.md`. Die Punkte hier gelten, wenn du selbst etwas davorschaltest.
- Braucht **einen** dauerhaft laufenden Prozess (`server.py`). Auf Vercel gibt es keine Live-Arenen, das Spiel sagt das den Spielern dort selbst.
- Hinter einem Vorschalt-Server immer mit `--behind-proxy` starten (oder `DESTROY_BEHIND_PROXY=1`), und er muss die Adresse des Besuchers in `X-Forwarded-For` anhängen. Sonst zählen alle Besucher als einer.
- Beim Beenden (`SIGTERM`, Strg+C) nimmt der Server keine neuen Arenen an und lässt laufende Kämpfe höchstens 250 Sekunden zu Ende gehen. Ein zweites Signal beendet ihn sofort.
- Der Vorschalt-Server (TLS) muss WebSocket-Verbindungen durchreichen: bei nginx für `/arena/live` `proxy_http_version 1.1`, die Kopfzeilen `Upgrade` und `Connection` und ein `proxy_read_timeout` über 30 Sekunden. Klappt die Dauerverbindung nicht, fragt das Spiel mit normalen Anfragen weiter, dann ruckelt es mehr.
- Die Webseite, auf der das Spiel liegt, muss in `DESTROY_ORIGINS` stehen. Andere Seiten weist die Dauerverbindung ab.
- Laufende Kämpfe stehen nur im Speicher und gehen bei einem Absturz verloren. Punkte und Belohnungen fertiger Kämpfe stehen in der Datenbank.
- Grenzen: 300 verbundene Spieler. Gemessen auf 4 Kernen: 64 Arenen mit 256 Spielern brauchen im Mittel 13 bis 21 von 50 ms je Schritt, 18 KB/s je Spieler.
- Schauplätze stehen in `MAPS` (`arena.py`): Hindernisse, Felder, Schnee, Laufbänder, Ausbrüche. Das Spiel bekommt den Plan zu Beginn jeder Arena. Nach jeder Änderung `python3 dev/arena_places.py` ausführen, daran wird die Bewegung im Spiel geprüft. Für einen neuen Schauplatz braucht das Spiel zusätzlich Boden (`FLOORS` in `ui/online_arena_field.gd`) sowie Name und Hinweis (`PLACES` in `ui/online_view.gd`).
- Werkzeuge: `dev/arena_load.py` (Last), `dev/arena_bots.py` (Balance mit Bots), `dev/slow_line.py` mit `tools/arena_lag.gd` (schlechte Leitung).

### Auf Vercel betreiben
Anleitung: `docs/09_VERCEL.md`. Der Server nutzt dort Postgres (`DATABASE_URL`); lokal bleibt SQLite.
Tests gegen Postgres: `DESTROY_TEST_DATABASE_URL=postgresql://… python3 -m unittest test_server test_arena test_live test_gate test_services test_store test_google`. **Achtung:** Das löscht diese Datenbank.

### Bevor das öffentlich gehen kann (nicht erledigt, braucht deine Freigabe)
- Hosting: geplant ist Render (`render.yaml`, Anleitung `docs/12_RENDER.md`). Vercel (ohne Live-Arenen) und ein eigener Server (`docs/11_SERVER.md`) sind auch vorbereitet. Kosten werden vorher geklärt.
- E-Mail für Passwort-Vergessen fehlt. Bis dahin setzt der Support das Passwort im Dashboard zurück.
- Zugangsdaten für Google-Anmeldung und Kaufprüfung, Google-Billing-Baustein in der App, AdMob-Serverbestätigung.
- Datenschutzerklärung und Impressum anpassen.
- `--test-payments` nie auf einem öffentlichen Server verwenden.

---

# Destroy Everything online prototype (history)
Separate service; never uses Loot Launch accounts, database, or infrastructure.
Run locally: `python3 server.py --db destroy-online.sqlite3 --port 8080`.
Use the Online tab and `http://127.0.0.1:8080` for local native testing. Browser builds require an HTTPS endpoint with exact allowed origins configured through DESTROY_ORIGINS (comma separated). Passwords are hashed with scrypt; bearer sessions expire after 24 hours and are not saved by the client. Never reuse a Loot Launch password for testing.
Features: account registration/login/logout, public player and guild rankings, open guild membership (30 players maximum, ownership transfer), matchmaking, server-authoritative asynchronous turn-based 1v1 with attack/guard/charge, timeouts and forfeits. All rankings derive from server match results, never from local Classic or World Eater saves. Guild ranking sums current members' lifetime PvP wins, not a separate guild-war ranking.
Prototype only: no internet hosting provisioned, email/account recovery, moderation, persistent rate limiting, TLS termination, backups or real-time simulation. Before public deployment configure TLS, reverse proxy request/auth rate limits and connection limits, persistent storage, backups, monitoring and abuse protections. SQLite supports one service instance; a multi-instance deployment needs a shared database and concurrency tests. No real-time PvP, co-op or cross-device local progression sync yet.
Tests: `python3 -m unittest -v test_server`.

## V0.93
UTC calendar-month ranked ladder starts each player at 1000 Elo (K=32). Season is fixed at match activation, including matches finishing in a later month. Lifetime statistics are preserved. Guild roster, leader/officer/member permissions, promotion, demotion and kick added. Old databases receive additive migrations; pre-existing matches without a season affect lifetime stats only. Polling updates active PvP matches every 3 seconds while the PvP page is visible. No public hosting or realtime combat yet.

## V0.98
Mutual friend requests, exact player name lookup, removal/decline, private invited lobbies with up to four members, ready flags, host transfer and expiring invitations. Exactly two ready members can launch a server-authoritative private turn-based duel; these matches do not modify lifetime or seasonal rankings. Four-person rooms are a social lobby only, not a playable four-player battle. No public server or real-time simulation. Clients poll lobby and PvP pages every three seconds; the invited player can switch to PvP to see a launched match. Friendships and rooms are separate from local saves.

## V1.01
Private lobby hosts may launch experimental live FFA or cooperative arenas with 2–4 ready members. The Python server advances an in-memory simulation at 20 Hz; authenticated clients send movement/attack inputs and receive snapshots over HTTP approximately every 150 ms. This is not a WebSocket transport, persistent ranked mode, or full World Eater port. Players who stop sending inputs stop moving after 0.6 seconds and are eliminated after 20 seconds. Active rooms are lost on service restart; finished rooms expire after two minutes. No score or inventory rewards. Deploy only as a private prototype until load tests, security hardening, TLS, and hosting are complete.

## V1.05
Adds experimental 2v2 Team Deathmatch (four ready players, first to ten eliminations or 90-second limit, three-second respawn). Teams alternate by sorted player ID; no friendly fire. Pulse (28 damage, 170 radius, 7s cooldown) and directional dash (3s cooldown) are server-authoritative in all live modes. HUD includes ability bars, K/D and team score. Interpolation smooths player snapshots, not client-side prediction. Room completion replies are recoverable from the final input request. Still HTTP, in-memory, private and unranked; no public host or real-device/network load test.

## V1.10 World boss (server side, not hosted)
One shared world boss per week (UTC, weeks start Monday, same week numbering as the game's offline weekly boss). `GET /worldboss` returns total damage, percent, community tiers (25/50/100 %), the player's own damage and attempts left today, and the top 10 players and guilds by damage. `POST /worldboss/hit {"damage": n}` records the boss damage of one weekly boss run.
Limits: each report is capped at 50,000 (one full local weekly boss), 3 reports per player per UTC day, nothing after the boss is down, and the last hit is clamped to the remaining health. Guild damage counts the player's guild at the time of the hit. `eligible_tiers` marks tiers a participating player may claim; the game client does not claim them yet. Boss health per week: `DESTROY_WORLD_BOSS_HP` (default 5,000,000).
The server cannot replay a run, so a modified client could still report up to the cap; daily limits keep that bounded. Rewards from it must therefore stay small and never involve purchases. The client is not connected yet: the offline "Wochenboss" stays the in-game mode until the server is hosted and real players exist.
Tests: `test_world_boss`, `test_world_boss_defeat_and_week_reset`, `test_world_boss_damage_clamped_to_remaining`.
