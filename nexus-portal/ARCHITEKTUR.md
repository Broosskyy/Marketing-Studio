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

`server/app.mjs` exportiert `handle(request: Request): Promise<Response>`. Dieselbe Funktion läuft auf Vercel und lokal (`node dev.mjs` nur auf 127.0.0.1, `node heimnetz.mjs start` auch für das Heimnetz).

## Datenzugang (`server/store/`)

Eine Schnittstelle, zwei Umsetzungen, dieselben Tests:

- `local.mjs`: Dateien in einem Ordner (`NEXUS_PORTAL_DATA`), zum Entwickeln und Prüfen.
- `gateway.mjs`: spricht mit der Edge Function `nexus-gateway` (`NEXUS_GATEWAY_URL`, `NEXUS_GATEWAY_KEY`).

```
select(table, {where, order, limit, columns})   insert(table, rows)   upsert(table, rows)
update(table, where, values)           remove(table, where)
signUploads(paths[])  -> [{path, url, headers}]      signUrls(paths[], seconds) -> {path: url}
stat(paths[]) -> {path: bytes}         deleteFiles(paths[])      usage() -> {files, bytes, database}
open(url) -> Response (Datei hinter einer signierten Adresse, für Review-Pakete)
```

`where`: `{spalte: wert}` gleich, `{spalte: null}` leer, `{spalte: [a, b]}` einer davon (höchstens 200), `{spalte: {gt|gte|lt|lte|neq: wert}}`. `update` und `remove` geben die betroffenen Zeilen zurück und verlangen immer eine Bedingung.

Die Edge Function besitzt den Dienstschlüssel von Supabase selbst, er wird nirgends eingetragen. Sie prüft `Authorization: Bearer <NEXUS_GATEWAY_KEY>` gegen einen gespeicherten SHA-256-Wert, kennt nur die Tabellen `np_*` und den privaten Bucket `nexus-media`. Der SHA-256-Wert liegt in `np_gateway`, einer Tabelle, die über den Zugang selbst nicht erreichbar ist. Auf allen Tabellen ist Row Level Security an, ohne Regel für `anon` und `authenticated`.

## Tabellen

- `np_items`: `id` (sprechend, dauerhaft), `section`, `kind`, `title`, `summary`, `body` (Markdown), `tags[]`, `origin`, `stage`, `maturity`, `version`, `parent` (id der Figur, Welt, Waffe, des Piloten …), `sort`, `data` (jsonb), `rev`, `captured_at`, `created_at`, `updated_at`, `removed_at`
- `np_revs`: (`item`, `rev`), `sha`, `version`, `files` (jsonb), `content` (jsonb: Titel, Text und Werte dieser Fassung, damit ein Paket genau die gewählte Fassung zeigt), `note`, `created_at`
- `np_reviews`: `id`, `item`, `rev`, `status`, `text`, `spot` ({x,y} 0…1, freiwillig), `by` (`owner`|`claude`), `created_at`. Wird nur ergänzt, nie überschrieben.
- `np_marks`: (`item`, `kind`) mit `kind` = `favorit`|`spaeter`
- `np_packs`: `token`, `title`, `text`, `items` ([{item, rev, for?}], `for` = Inhalt, zu dem dieser gehört), `created_at`, `expires_at`, `revoked_at`, `opened`, `last_opened`
- `np_devices`, `np_pairs`, `np_settings` (`key`, `value`), `np_runs` (Läufe der Synchronisierung), `np_tries` (Fehlversuche der Anmeldung), `np_links` (signierte Adressen, damit dasselbe Bild einen Tag lang dieselbe Adresse behält und nicht neu geladen wird)

### Feste Werte

- `section`: `vorschau` (Zwischenstand der nächsten Version, siehe `sync/nexus/parts/preview.py`) `figuren` `welten` `piloten` `einstiege` `waffen` `ausruestung` `medien` `vergleiche` `faehigkeiten` `qualitaet` `dokumente` `builds`
- `kind`: `eintrag` (Figur, Welt, Pilot … mit Unterinhalten) `bild` `video` `vergleich` `dokument` `messung` `pruefung` `build` `problem`
- `origin`: `spielbild` `konzept` `rendering` `demonstrator` `messung` `text`
- `stage`: `implementiert` `teilweise` `vorbereitet` `geplant`
- `maturity`: `zwischenstand` `final`
- `id`: Kleinbuchstaben, Ziffern, `.`, `_`, `-`, 1 bis 120 Zeichen, beginnt mit Buchstabe oder Ziffer
- `data.path` (alle Arten, freiwillig): Pfad der Quelle innerhalb des Projekts mit `/`, nie mit Laufwerk. Verweise und Bilder in Dokumenten (`[x](MASTERPLAN.md)`, `![](bilder/a.jpg)`) werden darüber aufgelöst: relativ zu `data.path` des Dokuments, Ziel ist der Inhalt mit diesem `data.path`.
- `data.collection` (freiwillig, `true`): Der Eintrag hält nur andere zusammen. Die Bereichsseite zeigt alle anderen Einträge des Bereichs, auch tiefer liegende, gruppiert nach `data.family`, und verweist auf ihn nur.
- `data.decide` (freiwillig): die Frage an den Besitzer, höchstens 400 Zeichen, `data.decide_sort`: ihre Reihenfolge. Steht in `sync/freigabe.json` unter `entscheidungen`. In der Warteschlange „Freigaben“ steht nur, was eine Frage hat, was nach einem Änderungswunsch überarbeitet wurde und was nach einer Beurteilung eine neue Fassung bekam. Alles andere Neue zeigt der Filter „Neu“.
- Dateirollen in `files`: `thumb` (≤ 480 px breit, WebP) `view` (≤ 1600 px, WebP) `full` (volle Auflösung) `video` (H.264, faststart) `poster` `data` (CSV/JSON)
  `[{"role","path","type","bytes","w","h","seconds","fps","audio"}]` (`seconds`, `fps`, `audio: true|false` nur bei Videos), Pfad im Speicher `<sha256 der ersten 16 Stellen>/<rolle>.<endung>`: gleicher Inhalt, gleicher Pfad, kein doppeltes Hochladen.
- `kind=vergleich`: `data.pairs` = `[{"before": <item>, "after": <item>, "label"}]`, `data.metrics` = `[{"name","before","after","unit","better":"low|high","source"}]`. Messwerte kommen immer aus einer Datei und nennen sie.
- `kind=messung`: `data.metrics` = `[{"name","value","unit","better":"low|high","limit":null|zahl,"source"}]`, `data.build`. Der Verlauf entsteht aus gleichen Namen über Versionen und Fassungen.
- `kind=pruefung`: `data.rows` = `[{"part","passed","failed","errors","result":"bestanden|fehlgeschlagen|nicht_getestet|vorbereitet"}]`, `data.build`
- `kind=eintrag`: freiwillig `data.family` (Figurenfamilie, Weltgruppe, Waffenart), `data.code` (A1), `data.size_m` (Zahl), `data.facts` = `[{"name","value"}]`. `section=einstiege`: `data.compare` = `[{"name","value"}]` für die Gegenüberstellung. Unterinhalte zeigen mit `parent` auf den Eintrag, `data.group` (`ansichten`, `groessen`, `verwandlung`, `szenen`, `ablauf`) ordnet sie auf der Seite.
- `kind=problem`: `data.state` = `offen|geloest`, `data.severity` = `hoch|mittel|niedrig`
- `kind=build`: `data` = `{"version","platform","built_at","bytes","sha256","download":null|"…","recommended":bool,"changes":[],"problems":[]}`

## Freigabestatus

`neu` `offen` `in_pruefung` `freigegeben` `abgelehnt` `ueberarbeitung` (Überarbeitung erforderlich) `ueberarbeitet` (Überarbeitung abgeschlossen)

Der Status gehört **einer Fassung** (`rev`), nie dem Inhalt als Ganzem:

1. Letzte Beurteilung mit Status auf der aktuellen Fassung gilt.
2. Sonst: Stand die vorige Fassung auf `ueberarbeitung`, ist die neue `ueberarbeitet` und wartet auf Prüfung.
3. Sonst: Gab es schon eine Fassung, ist die neue `offen`. Eine alte Freigabe bleibt sichtbar („Fassung 2 wurde am … freigegeben"), gilt aber nicht für die neue.
4. Sonst `neu`.

Eine Fassung, die niemand beurteilt hat, reicht `ueberarbeitet` an die nächste weiter.

Nur der Besitzer kann `freigegeben` und `abgelehnt` setzen. Das Werkzeug darf höchstens `in_pruefung`, `ueberarbeitet` und Kommentare schreiben. Ein Kommentar hat `status` = null und ändert den Stand nicht.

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
- Widerruf wirkt sofort, Ablauf auch. Danach 410 ohne Inhalt. Vorgabe beim Anlegen: 7 Tage.
- Alle Pakete zusammen liefern höchstens 2 GB Dateien im Monat (`server/traffic.mjs`, Tabelle `np_traffic`). Danach antworten Bilder und Filme mit 429, die Seiten sagen das in einem Satz, Texte bleiben lesbar. So kann ein weitergereichter Link das kostenlose Kontingent nicht aufbrauchen. Nicht mitgezählt wird, was der Besitzer im Portal selbst ansieht.

## Synchronisierung

Alle Anfragen: JSON, `Authorization: Bearer <NEXUS_SYNC_KEY>`, höchstens 4 MB, Listen in Päckchen von 100. Alles darf beliebig oft wiederholt werden. Zeiten sind ISO 8601 in UTC.

Fehler kommen als `{"error":"<kennung>","message":"<Satz>", …}`: 400 (falscher Inhalt, `problems:[{id,field,message}]`), 401 (Schlüssel), 409 (Datei fehlt, `missing:[path]`), 413 (zu groß).

| Anfrage | Körper | Antwort |
|---|---|---|
| `POST /api/sync/plan` | `{items:[{…np_items, sha, note?, files:[…]}]}` | `{uploads:[{path,url,method:"PUT",headers}], known:[id], changed:[id], created:[id]}` |
| `POST /api/sync/commit` | gleicher Körper, dazu freiwillig `run` (id des Laufs) | `{created:[id], revised:[id], updated:[id], unchanged:[id]}` |
| `POST /api/sync/board` | siehe unten | `{ok:true, changed:bool}` |
| `GET /api/sync/feedback?since=` | | `{now, reviews:[{id,item,title,rev,current_rev,current,status,text,spot,by,created_at}], states:{<item>:{rev,status}}, marks:[{item,kind}]}` |
| `POST /api/sync/answer` | `{item, rev, status:null\|"in_pruefung"\|"ueberarbeitet", text, id?}` | `{id, created:bool}`, gleiche Antwort zweimal legt nichts Neues an |
| `POST /api/sync/pair` | `{hours}` (1 bis 168, sonst 24) | `{url, expires_at}` |
| `POST /api/sync/run` | `{id, started_at, finished_at, created, revised, updated, unchanged, uploads, bytes, errors:[text]}` | `{ok:true}` |
| `GET /api/sync/usage` | | `{files, bytes, database, budget}` |
| `POST /api/sync/slim` | `{need: Bytes, coming:[ids]}` | `{freed, revisions, possible}`, macht Platz: abgelöste Fassungen geben große Dateien ab (`server/slim.mjs`), höchstens 40 je Aufruf. `need: 0` schätzt nur |
| `POST /api/sync/remove` | `{ids:[…]}` | `{removed:[id]}`, blendet aus (`removed_at`), Beurteilungen bleiben. Ein neues `commit` holt den Inhalt zurück. |

- **Neue Fassung** nur bei neuem `sha`. Ändern sich bei gleichem `sha` nur Beschriftungen, wird die laufende Fassung ergänzt (`updated`). `sha` bildet das Werkzeug aus allem, was beurteilt wird: Dateien, Text, Messwerte.
- `plan` nennt nur Dateien, die im Speicher noch fehlen. Hochgeladen wird mit `PUT` und genau den genannten Kopfzeilen.
- `commit` lehnt das ganze Päckchen ab, wenn eine Datei fehlt oder eine andere Größe hat.
- Die Listen in `data` werden geprüft: `pairs`, `metrics`, `rows`, `facts`, `compare` sind Listen aus Objekten, `changes` und `problems` Listen aus Texten. Sonst 400.
- **Startseite** (`board`), ersetzt den vorigen Stand vollständig, jedes Feld ist freiwillig:

```
{"version":"0.2.4", "phase":{"name","text","done":4,"total":9}, "summary":"…",
 "running":[{"title","text","item"}], "done":[{"title","text","item","at"}], "open":[{"title","text","item"}],
 "problems":[{"title","text","item","severity":"hoch|mittel|niedrig"}]}
```

## Grenzen der kostenlosen Dienste (Stand 25.12.2026, von den Seiten der Anbieter)

| Dienst | Grenze | Folge |
|---|---|---|
| Vercel Hobby | 100 GB Übertragung, 1 Mio. Aufrufe, 100 Deployments am Tag, 4,5 MB je Antwort | Videos und große Bilder nie durch die Funktion, außer gestreamt |
| Supabase Free | 1 GB Speicher, 50 MB je Datei, 5 GB Abruf + 5 GB aus dem Zwischenspeicher im Monat, 500 MB Datenbank, Pause nach 7 Tagen ohne Nutzung, 2 aktive Projekte | Budget 800 MB, Freigabelinks höchstens 2 GB im Monat, Videos höchstens 45 MB, Spiel-ZIPs (500 MB) passen nicht. Speicher und Abruf gelten für die ganze Organisation, deshalb gehört das Portal in eine eigene |
