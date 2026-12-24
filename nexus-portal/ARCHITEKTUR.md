# Nexus Ascension – Development & Review Portal: Architektur

Verbindlicher Vertrag zwischen Webseite, Datenzugang und Synchronisierung. Wer etwas daran ändert, ändert zuerst diese Datei.

## Grundsätze

1. **Dieses Repository ist öffentlich.** In `nexus-portal/` liegt nur Programmcode. Keine Medien, keine Berichte, keine Zugangsdaten, keine Pfade eines PCs, keine Adressen von Personen, keine Projektkennungen.
2. **Medien und Inhalte liegen im privaten Speicher**, nie in Git und nie im Vercel-Deployment. Ein neues Bild löst keinen Web-Build aus.
3. **Keine Abhängigkeiten zur Laufzeit.** Node 24, reine ES-Module, kein Build-Schritt, kein `node_modules`.
4. **Nichts ist ohne Anmeldung erreichbar** außer: Anmeldeseite, Gerätekopplung, statische Gestaltungsdateien und einzelne, ausdrücklich angelegte Review-Pakete.
5. **Ehrliche Kennzeichnung.** Jeder Inhalt trägt Herkunft, Umsetzungsstand, Reife und Version. Ein bestandener Test ist nie eine Freigabe.

## Teile

| Ordner | Aufgabe |
|---|---|
| `api/index.mjs` | Eingang auf Vercel, ruft `server/app.mjs` |
| `server/` | Routen, Seiten, Anmeldung, Pakete, Datenzugang (`store/`) |
| `public/` | Stil, Skripte, Schriften, Symbole |
| `supabase/migrations/` | Tabellen |
| `supabase/functions/nexus-gateway/` | einziger Zugang zu Datenbank und Speicher |
| `sync/` | lokales Werkzeug: erkennen, einordnen, umwandeln, hochladen, Rückmeldungen holen |
| `tests/` | Prüfungen, laufen ohne Netz gegen den lokalen Datenzugang |

`server/app.mjs` exportiert `handle(request: Request): Promise<Response>`. Dieselbe Funktion läuft auf Vercel und lokal (`node dev.mjs`, nur 127.0.0.1).

## Datenzugang (`server/store/`)

Eine Schnittstelle, zwei Umsetzungen, dieselben Tests:

- `local.mjs`: Dateien in einem Ordner (`NEXUS_PORTAL_DATA`), zum Entwickeln und Prüfen.
- `gateway.mjs`: spricht mit der Edge Function `nexus-gateway` (`NEXUS_GATEWAY_URL`, `NEXUS_GATEWAY_KEY`).

```
select(table, {where, order, limit})   insert(table, rows)   upsert(table, rows)
update(table, where, values)           remove(table, where)
signUploads(paths[])  -> [{path, url, headers}]      signUrls(paths[], seconds) -> {path: url}
stat(paths[]) -> {path: bytes}         deleteFiles(paths[])      usage() -> {files, bytes, database}
```

Die Edge Function besitzt den Dienstschlüssel von Supabase selbst, er wird nirgends eingetragen. Sie prüft `Authorization: Bearer <NEXUS_GATEWAY_KEY>` gegen einen gespeicherten SHA-256-Wert, kennt nur die Tabellen `np_*` und den privaten Bucket `nexus-media`. Auf allen Tabellen ist Row Level Security an, ohne Regel für `anon` und `authenticated`.

## Tabellen

- `np_items`: `id` (sprechend, dauerhaft), `section`, `kind`, `title`, `summary`, `body` (Markdown), `tags[]`, `origin`, `stage`, `maturity`, `version`, `parent` (id der Figur, Welt, Waffe, des Piloten …), `sort`, `data` (jsonb), `rev`, `captured_at`, `created_at`, `updated_at`, `removed_at`
- `np_revs`: (`item`, `rev`), `sha`, `version`, `files` (jsonb), `note`, `created_at`
- `np_reviews`: `id`, `item`, `rev`, `status`, `text`, `spot` ({x,y} 0…1, freiwillig), `by` (`owner`|`claude`), `created_at`. Wird nur ergänzt, nie überschrieben.
- `np_marks`: (`item`, `kind`) mit `kind` = `favorit`|`spaeter`
- `np_packs`: `token`, `title`, `text`, `items` ([{item, rev}]), `created_at`, `expires_at`, `revoked_at`, `opened`, `last_opened`
- `np_devices`, `np_pairs`, `np_settings` (`key`, `value`), `np_runs` (Läufe der Synchronisierung)

### Feste Werte

- `section`: `figuren` `welten` `piloten` `einstiege` `waffen` `ausruestung` `medien` `vergleiche` `faehigkeiten` `qualitaet` `dokumente` `builds`
- `kind`: `eintrag` (Figur, Welt, Pilot … mit Unterinhalten) `bild` `video` `vergleich` `dokument` `messung` `pruefung` `build` `problem`
- `origin`: `spielbild` `konzept` `rendering` `demonstrator` `messung` `text`
- `stage`: `implementiert` `teilweise` `vorbereitet` `geplant`
- `maturity`: `zwischenstand` `final`
- Dateirollen in `files`: `thumb` (≤ 480 px breit, WebP) `view` (≤ 1600 px, WebP) `full` (volle Auflösung) `video` (H.264, faststart) `poster` `data` (CSV/JSON)
  `[{"role","path","type","bytes","w","h","seconds"}]`, Pfad im Speicher `<sha256 der ersten 16 Stellen>/<rolle>.<endung>`: gleicher Inhalt, gleicher Pfad, kein doppeltes Hochladen.
- `kind=vergleich`: `data.pairs` = `[{"before": <item>, "after": <item>, "label"}]`, `data.metrics` = `[{"name","before","after","unit","better":"low|high","source"}]`. Messwerte kommen immer aus einer Datei und nennen sie.
- `kind=pruefung`: `data.rows` = `[{"part","passed","failed","errors","result":"bestanden|fehlgeschlagen|nicht_getestet|vorbereitet"}]`, `data.build`
- `kind=build`: `data` = `{"version","platform","built_at","bytes","sha256","download":null|"…","recommended":bool,"changes":[],"problems":[]}`

## Freigabestatus

`neu` `offen` `in_pruefung` `freigegeben` `abgelehnt` `ueberarbeitung` (Überarbeitung erforderlich) `ueberarbeitet` (Überarbeitung abgeschlossen)

Der Status gehört **einer Fassung** (`rev`), nie dem Inhalt als Ganzem:

1. Letzte Beurteilung mit Status auf der aktuellen Fassung gilt.
2. Sonst: Stand die vorige Fassung auf `ueberarbeitung`, ist die neue `ueberarbeitet` und wartet auf Prüfung.
3. Sonst: Gab es schon eine Fassung, ist die neue `offen`. Eine alte Freigabe bleibt sichtbar („Fassung 2 wurde am … freigegeben"), gilt aber nicht für die neue.
4. Sonst `neu`.

Nur der Besitzer kann `freigegeben` und `abgelehnt` setzen. Das Werkzeug darf höchstens `in_pruefung`, `ueberarbeitet` und Kommentare schreiben.

## Zugriffsschutz

- **Erster Zugang und neue Geräte** über einen Kopplungslink (`/koppeln/<code>`): vom lokalen Werkzeug erzeugt, einmalig, befristet, gespeichert nur als SHA-256. Das Öffnen verbraucht ihn nicht, erst der Druck auf „Dieses Gerät verbinden".
- Danach kann der Besitzer im Portal selbst ein Passwort setzen (scrypt, Sperre nach Fehlversuchen). Niemand sonst kennt es.
- Sitzung: zufälliger Wert im Cookie `__Host-nexus` (HttpOnly, Secure, SameSite=Lax), gespeichert nur als SHA-256, je Gerät widerrufbar.
- Schreibende Anfragen prüfen `Origin`. Strenge Content-Security-Policy, `noindex` überall, keine fremden Skripte, Schriften oder Zähler.
- Das Werkzeug meldet sich mit `Authorization: Bearer <NEXUS_SYNC_KEY>` an und erreicht nur `/api/sync/*`.
- Medien im Portal: signierte Adressen, höchstens 24 Stunden gültig.

## Review-Pakete

`/s/<token>` (22 Zeichen Zufall) zeigt genau die ausgewählten Fassungen und nichts sonst, vollständig ohne Skript lesbar:

- `/s/<token>` gestaltete Seite, `/s/<token>/einfach` schlichtes HTML mit großen Bildern
- `/s/<token>.json`, `/s/<token>.md` maschinenlesbar, mit absoluten Adressen
- `/s/<token>/datei/<item>/<rolle>`: prüft bei jedem Abruf, ob das Paket noch gilt und der Inhalt dazugehört. Bilder kommen direkt, Videos als Weiterleitung auf eine zehn Minuten gültige Adresse.
- Widerruf wirkt sofort, Ablauf auch. Danach 410 ohne Inhalt.

## Synchronisierung

`POST /api/sync/plan` `{items:[{…np_items, sha, files:[{role,path,type,bytes,w,h,seconds}]}]}` → `{uploads:[{path,url,headers}], known:[…]}`
`POST /api/sync/commit` gleicher Körper → legt Inhalte und bei neuem `sha` eine neue Fassung an; lehnt ab, wenn eine Datei im Speicher fehlt
`POST /api/sync/board` `{…}` → Startseite: Version, Phase, laufende, abgeschlossene, offene Arbeiten
`GET /api/sync/feedback?since=` → Beurteilungen und Kommentare für die Weiterarbeit
`POST /api/sync/answer` → Antwort oder `in_pruefung`/`ueberarbeitet`
`POST /api/sync/pair` `{hours}` → Kopplungslink · `GET /api/sync/usage` → Speicherverbrauch · `POST /api/sync/remove` → Inhalt ausblenden (`removed_at`), Beurteilungen bleiben

Anfragen höchstens 4 MB, Listen in Päckchen von 100. Alles darf beliebig oft wiederholt werden.

## Grenzen der kostenlosen Dienste (Stand 25.12.2026, von den Seiten der Anbieter)

| Dienst | Grenze | Folge |
|---|---|---|
| Vercel Hobby | 100 GB Übertragung, 1 Mio. Aufrufe, 100 Deployments am Tag, 4,5 MB je Antwort | Videos und große Bilder nie durch die Funktion, außer gestreamt |
| Supabase Free | 1 GB Speicher, 50 MB je Datei, 5 GB Abruf + 5 GB aus dem Zwischenspeicher im Monat, 500 MB Datenbank, Pause nach 7 Tagen ohne Nutzung, 2 aktive Projekte | Budget 800 MB, Videos höchstens 45 MB, Spiel-ZIPs (500 MB) passen nicht |
