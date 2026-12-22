# Vercel: Spiel und Server veröffentlichen (Anleitung)

Stand 20.12.2026. Alles ist vorbereitet und getestet. **Veröffentlicht ist noch nichts.**
Es gibt keinen automatischen Auslöser. Veröffentlicht wird nur, wenn du es in GitHub von Hand startest und das Bestätigungswort eintippst.

## Was wohin kommt

| Teil | Vercel-Projekt | Inhalt |
|---|---|---|
| Spiel (Web) | z. B. `destroy-everything` | Nur der fertige Web-Export (HTML, WASM, PCK). Kein Quellcode. |
| Server + Admin-Dashboard | z. B. `destroy-everything-api` | Nur der Ordner `online/`: Konten, Cloud-Speicher, Shop (ohne echtes Geld), Einstellungen, Dashboard unter `/admin`. |
| Datenbank | Neon Postgres (über den Vercel Marketplace) | Spieler, Spielstände, Protokoll. Region Frankfurt. |

Loot Launch bleibt komplett getrennt: eigene Projekte, eigene Datenbank, eigene Schlüssel.

## Kosten und Grenzen (bitte lesen)

- **Vercel Hobby ist kostenlos, aber nur für nicht-kommerzielle Nutzung.** Für die Beta (ohne Käufe und ohne Werbung) passt das.
  - Sobald echtes Geld fließt (Käufe oder Werbung), braucht es Vercel Pro. Das kostet Geld und braucht deine Freigabe.
- **Neon Free** reicht für die Beta. Die Grenzen ändern sich: prüfe sie beim Anlegen im Vercel-Dashboard.
- **Live-Arenen (Echtzeit-PvP) laufen auf Vercel nicht.** Serverless-Funktionen können keinen Dauerprozess halten. Der Server antwortet dort ehrlich mit „Live arenas need the dedicated server“.
  - Konten, Cloud-Speicher, Gilden, Ranglisten, Weltboss, Freunde, Lobbys und Matches funktionieren.
- Das Spiel bleibt offline, bis wir die Online-Ausgabe freigeben (`docs/10_ZWEI_AUSGABEN.md`).
  - Der Server ist also zuerst nur für das Dashboard, die Webseite und für Tests da.

## Einmalige Einrichtung (du, im Browser, ca. 20 Minuten)

### 1. Zwei Vercel-Projekte anlegen
Am einfachsten im Terminal. Das Repository wird dabei **nicht** mit Vercel verbunden.

```
npx vercel@69.6.0 login
npx vercel@69.6.0 project create destroy-everything
npx vercel@69.6.0 project create destroy-everything-api
```

- Danach im Vercel-Dashboard bei beiden Projekten unter **Settings → General** prüfen:
  - Framework Preset: **Other**;
  - Root Directory: leer lassen.
- Ist ein Projekt doch mit GitHub verbunden: unter **Settings → Git** trennen („Disconnect“).
  - Unsere `vercel.json` hat zusätzlich `"deploymentEnabled": false`.
- Zeigt Vercel bei einem Projekt einen Hinweis auf automatische Löschung, behält `npx vercel@69.6.0 project keep <name>` es dauerhaft.

### 2. Datenbank (nur Server-Projekt)
1. Projekt `destroy-everything-api` → **Storage → Create Database → Neon (Postgres)**.
2. Plan **Free**, Region **Frankfurt (eu-central-1)**.
3. Mit dem Projekt verbinden. Vercel setzt dann `DATABASE_URL` / `POSTGRES_URL` automatisch.
4. Die Tabellen legt der Server beim ersten Start selbst an.

### 3. Einstellungen im Server-Projekt (Settings → Environment Variables, „Production“)

| Name | Wert | Wozu |
|---|---|---|
| `DESTROY_ADMIN_REMOTE` | `1` | Dashboard unter `/admin` erreichbar (nur über HTTPS, das macht Vercel) |
| `DESTROY_REQUIRE_TOTP` | `1` | Admins müssen eine Authenticator-App nutzen (dringend empfohlen) |
| `DESTROY_ORIGINS` | `https://destroy-everything.vercel.app` | Adresse des Spiels, das den Server benutzen darf (Komma-getrennt) |

Testzahlungen sind auf Vercel immer aus. Es gibt keine Einstellung dafür.

### 4. Ersten Admin anlegen (auf deinem Rechner, einmalig)
Die Datenbank-Adresse findest du im Projekt unter **Storage → Neon → .env.local** (Wert `DATABASE_URL`).

```
cd casual-games/destroy-everything/online
python3 -m pip install "psycopg[binary]==3.3.10"
DATABASE_URL='postgresql://…' python3 server.py --db "$DATABASE_URL" --create-admin chef
```

Das Passwort wird abgefragt (mindestens 12 Zeichen) und nicht gespeichert.
Danach im Dashboard unter **Mein Konto → Zwei-Faktor einrichten** die Authenticator-App verbinden.

### 5. Schlüssel in GitHub hinterlegen
GitHub → Repository → **Settings → Secrets and variables → Actions → New repository secret**:

| Secret | Woher |
|---|---|
| `VERCEL_TOKEN` | vercel.com → Account Settings → **Tokens** → Create. Ablaufdatum setzen. |
| `VERCEL_ORG_ID` | Team/Account Settings → General → **ID** (`team_…`) |
| `VERCEL_PROJECT_ID_GAME` | Projekt `destroy-everything` → Settings → General → **Project ID** (`prj_…`) |
| `VERCEL_PROJECT_ID_SERVER` | Projekt `destroy-everything-api` → Settings → General → **Project ID** |

Bitte den Token nie in den Chat oder in eine Datei kopieren.

## Veröffentlichen (nur auf deine Anweisung)

1. GitHub → **Actions → „Destroy Everything Vercel publish (manual only)“ → Run workflow**.
2. Branch: **main** (auf anderen Branches bricht der Lauf ab).
3. `target`: `game`, `server` oder `both`.
4. `confirm`: `VEROEFFENTLICHEN` eintippen. Ohne dieses Wort bricht der Lauf ab.

Was dabei passiert:
- **Spiel:**
  1. Godot importiert das Projekt, startet einen Rauchtest und exportiert die Web-Version.
  2. Nur dieser Export wird hochgeladen.
- **Server:**
  1. Alle Server-Tests laufen gegen eine Postgres-Datenbank.
  2. Nur wenn alle grün sind, wird `online/` hochgeladen (ohne Tests und Werkzeuge, siehe `.vercelignore`).
  3. Danach wird `/health` abgefragt.
- Die Adresse steht in der Zusammenfassung des Laufs.

## Nach dem ersten Server-Start prüfen
- `https://<server>.vercel.app/health` zeigt `{"status": "ok", "protocol": 4}`.
- `https://<server>.vercel.app/admin`: anmelden, Zwei-Faktor einrichten, Übersicht ansehen.
- Unter **Einstellungen** die Neuigkeiten und den Update-Hinweis (`version.json`) pflegen.

## Was vorher noch fehlt, bevor echte Spieler auf den Server dürfen
- Datenschutzerklärung (`docs/store/DATENSCHUTZ.md`) um Server, Konto und Cloud-Speicher ergänzen; Impressum.
- Passwort-vergessen per E-Mail (bis dahin: Support setzt im Dashboard zurück).
- Echte Kaufprüfung (Google Play Developer API) und AdMob-Serverbestätigung. Erst danach Shop und Werbung einschalten, und dann mit Vercel Pro.
- Backups: Neon hat Wiederherstellung auf einen Zeitpunkt (je nach Plan). Für die Beta zusätzlich ein wöchentlicher Export aus dem Dashboard.

## Technik (für später)
- `online/db.py` übersetzt die SQLite-Abfragen für Postgres.
  - Lokal bleibt SQLite ohne Abhängigkeiten.
  - Gehostet wird über `DATABASE_URL` Postgres benutzt.
- `online/api/index.py` ist der Einstieg für Vercel (WSGI). `online/vercel.json` leitet alle Pfade dorthin. Region `fra1`.
- Schreibende Anfragen werden über eine Postgres-Sperre nacheinander verarbeitet. Damit gelten dieselben Regeln wie lokal, auch bei mehreren gleichzeitigen Instanzen.
- Fehlversuche beim Anmelden werden in der Datenbank gezählt, damit alle Instanzen sie sehen:
  - Admins: 5 Fehlversuche, dann 5 Minuten Sperre;
  - Spieler: 10 Fehlversuche, dann 10 Minuten Sperre.
- Geprüft:
  - alle 42 Server-Tests auf SQLite **und** Postgres 16;
  - Dashboard im Browser gegen den Vercel-Einstieg mit Postgres (11/11);
  - `vercel build` (CLI 69.6.0) lokal erfolgreich.
  - Ein echtes Deployment auf Vercel wurde **nicht** gemacht: dafür fehlen deine Schlüssel, und es braucht deine Anweisung.
