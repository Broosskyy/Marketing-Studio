# Nexus Ascension: Entwicklungs- und Freigabeportal

Private Webseite für Bilder, Videos, Berichte, Prüfungen und Freigaben der Spielentwicklung, gemacht für das Handy. Aufbau und feste Regeln stehen in [ARCHITEKTUR.md](ARCHITEKTUR.md).

**In diesem Ordner liegt nur Programmcode.** Bilder, Texte und Schlüssel gehören nie hierher.

## Auf dem PC starten

```
node dev.mjs
```

Node 24, sonst nichts. Das Portal läuft dann unter `http://127.0.0.1:4317` und speichert in `.daten/` (nicht in Git). Der Schlüssel für die Synchronisierung steht beim Start im Fenster, oder du gibst ihn mit `NEXUS_SYNC_KEY` vor. Einen Zugang bekommst du über `POST /api/sync/pair`, das Werkzeug in `sync/` erledigt das.

## Prüfen

```
npm test
```

Läuft ohne Netz. Nach Änderungen in `public/static` einmal `npm run assets`.

## Umgebungsvariablen

| Name | Wo | Wofür |
|---|---|---|
| `NEXUS_GATEWAY_URL` | Vercel | Adresse der Edge Function `nexus-gateway` |
| `NEXUS_GATEWAY_KEY` | Vercel | Schlüssel für die Edge Function, in der Datenbank liegt nur sein SHA-256 |
| `NEXUS_SYNC_KEY` | Vercel, PC | Schlüssel des Werkzeugs, mindestens 24 Zeichen |
| `NEXUS_PORTAL_ORIGIN` | Vercel, freiwillig | feste Adresse des Portals für Links, zum Beispiel `https://…` |
| `NEXUS_PORTAL_DATA` | nur PC | Ordner für Tabellen und Dateien |
| `PORT` | nur PC | Port, sonst 4317 |
