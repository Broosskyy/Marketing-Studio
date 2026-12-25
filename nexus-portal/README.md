# Nexus Ascension: Entwicklungs- und Freigabeportal

Private Webseite für Bilder, Videos, Berichte, Prüfungen und Freigaben der Spielentwicklung, gemacht für das Handy. Aufbau und feste Regeln stehen in [ARCHITEKTUR.md](ARCHITEKTUR.md).

**In diesem Ordner liegt nur Programmcode.** Bilder, Texte und Schlüssel gehören nie hierher.

## Auf dem PC starten

```
node dev.mjs
```

Node 24, sonst nichts. Das Portal läuft dann unter `http://127.0.0.1:4317` und speichert in `.daten/` (nicht in Git). Der Schlüssel für die Synchronisierung steht beim Start im Fenster, oder du gibst ihn mit `NEXUS_SYNC_KEY` vor. Einen Zugang bekommst du über `POST /api/sync/pair`, das Werkzeug in `sync/` erledigt das.

## Am Handy im Heimnetz

| Doppelklick auf | Was geschieht |
|---|---|
| `portal-start.cmd` | startet das Portal unsichtbar im Hintergrund und nennt die Adresse fürs Handy |
| `portal-link.cmd` | startet es, wenn nötig, und zeigt einen einmaligen Anmeldelink mit QR-Code |
| `portal-passwort.cmd` | öffnet das Portal im Browser dieses PCs, dort lässt sich das Passwort festlegen |
| `portal-stopp.cmd` | beendet es |

Dasselbe geht mit `node heimnetz.mjs start`, `stopp` und `stand`. Der Dienst lauscht nur auf der Adresse dieses PCs im Heimnetz und auf dem PC selbst, und er antwortet nur Geräten aus demselben Netz. Es gibt keine Portfreigabe. Inhalte liegen in `project-nexus/.pipeline/portal/daten`, nicht in Git.

**Was ohne https anders ist:** Zu Hause läuft alles über http. Wer im selben Netz mitlesen kann, sieht den Verkehr. Das Teilen-Menü des Handys nimmt über http keine Dateien an, das Portal bietet dann das Speichern an. Review-Links gehen nur in diesem Netz auf, ChatGPT kann sie also nicht öffnen.

Bekommt der PC vom Router eine andere Adresse, reicht ein neuer Start. Das Handy muss sich dann einmal neu anmelden.

## Prüfen

```
npm test
```

Läuft ohne Netz, gegen den Ordner auf dem PC und gegen die Edge Function mit einer nachgebauten Datenbank. Der Stil entsteht aus `tools/portal.css` mit `node tools/stil.mjs`, die Symbole mit `node tools/symbole.mjs`. Nach jeder Änderung in `public/static` einmal `npm run assets`.

## Umgebungsvariablen

| Name | Wo | Wofür |
|---|---|---|
| `NEXUS_GATEWAY_URL` | Vercel | Adresse der Edge Function `nexus-gateway` |
| `NEXUS_GATEWAY_KEY` | Vercel | Schlüssel für die Edge Function, in der Datenbank liegt nur sein SHA-256 |
| `NEXUS_SYNC_KEY` | Vercel, PC | Schlüssel des Werkzeugs, mindestens 24 Zeichen |
| `NEXUS_PORTAL_ORIGIN` | Vercel, freiwillig | feste Adresse des Portals für Links, zum Beispiel `https://…` |
| `NEXUS_PORTAL_DATA` | nur PC | Ordner für Tabellen und Dateien |
| `PORT` | nur PC | Port, sonst 4317 |

## Datenbank und Edge Function einrichten

Einmalig, in einem Supabase-Projekt. Alles liegt in Tabellen `np_*` und im privaten Bucket `nexus-media`, andere Inhalte des Projekts bleiben unberührt.

1. `supabase/migrations/0001_portal.sql` ausführen (im SQL-Editor oder mit `supabase db push`). Darf wiederholt werden.
2. Schlüssel für den Zugang erzeugen. Der Schlüssel kommt nur nach Vercel, in die Datenbank nur sein SHA-256:

   ```
   node -e "const c=require('crypto'),k=c.randomBytes(32).toString('base64url');console.log('Schluessel',k);console.log('SHA-256   ',c.createHash('sha256').update(k).digest('hex'))"
   ```

   ```sql
   insert into public.np_gateway (key_sha256) values ('<SHA-256>')
   on conflict (id) do update set key_sha256 = excluded.key_sha256, updated_at = now();
   ```

   Ein neuer Schlüssel gilt spätestens nach einer Minute.
3. Edge Function veröffentlichen, ohne die Prüfung auf ein Supabase-JWT, weil der Schlüssel keines ist:

   ```
   supabase functions deploy nexus-gateway --no-verify-jwt
   ```

   Sie braucht keine eigenen Umgebungsvariablen. `SUPABASE_URL` und `SUPABASE_SERVICE_ROLE_KEY` gibt Supabase jeder Funktion mit.
4. Probe: Ein `POST` ohne Schlüssel auf `https://<projekt>.supabase.co/functions/v1/nexus-gateway` muss mit 401 antworten.

## Auf Vercel veröffentlichen

Eigenes Vercel-Projekt mit `nexus-portal` als Root Directory, Node 24, kein Build-Befehl. Die Umgebungsvariablen aus der Tabelle oben für Production eintragen. Veröffentlicht wird mit `vercel deploy --prod`, `vercel.json` schaltet automatische Deployments aus Git ab. Neue Bilder und Berichte brauchen kein Deployment.

Danach mit dem Werkzeug in `sync/` einmal synchronisieren, einen Kopplungslink erzeugen und ihn auf dem Handy öffnen.
