# Marketing-Studio

Privates Studio · Stand 11.12.2026 · Keine Veröffentlichung oder Verkäufe über dieses Projekt.

## Wir zwei / Us Two

- [Deutsch](paid/de.pdf) und [English](paid/en.pdf) – 365 Fragen je Sprache, 15 Kapitel. Dazu EPUB in beiden Sprachen und [interaktive Karten](paid/cards.html) mit Sprachwechsel, Filter, Zufallsreihenfolge, drei geführten Runden, temporären Favoriten und lokaler Widmung. HTML herunterladen und in einem Browser mit JavaScript öffnen. Die Widmung bleibt nur während der Sitzung sichtbar.
- [25 Probefragen](shop/de.pdf) und [mobile Vorschau](shop/index.html). Nur shop/ ist für einen späteren öffentlichen Export vorgesehen. Noch keine rechtlichen Angaben oder Bestelllinks integriert.
- [Kampagne](ops/Kampagne.md) und [Marktvergleich](research/Markt.md). Preishypothesen, keine bestätigten Verkaufspreise. Namen sind Arbeitstitel.
- [Blubberbucht](game.html) ist ein eigenständiges Kinderspiel. [Weihnachtsrätsel](stories/Stern.html) und [personalisiertes Abenteuer](stories/Mond.html) sind ausgebaute Spielversionen mit sieben Rätseln bzw. zwei Begleitern und zwei Enden. Keine Werbung oder Konten im Kinderbereich.

## Betrieb

Im Projektordner mit Python 3, PyMuPDF, ReportLab, Playwright, Chromium unter /usr/bin/chromium, DejaVu und FFmpeg arbeiten. python campaign.py baut Bücher, Vorschau, Karten und Medien. python test.py prüft Seiten, Anzahl und Navigation, EPUB-Struktur und beide Kartenansichten in Chromium. Weitere Tests vor Verkauf auf echten iOS-/Android-Geräten und EPUB-Readern. Karten funktionieren in Browsern, manche Dateivorschauen blockieren JavaScript.

Keine privaten Zugangsdaten, Kundendaten oder rechtlichen Identitätsdaten einchecken. Niemals das gesamte Repository öffentlich bereitstellen. Keine Anbindung an Loot Launch. Wöchentliche Auswertung als externe ChatGPT-Aufgabe vorgesehen. Ohne Messquelle bleiben Zahlen unbekannt. Keine laufenden Veröffentlichungsjobs.

## Vor Veröffentlichung

Payhip Free als Kandidat, kein Konto verbunden. Geschäftstätigkeit, USt.-Status und ggf. USt-IdNr. getrennt klären. Anbieterangaben privat freigeben lassen. Namen und Rechte, Buchpreisbindung einschließlich Paketangebot, Datenschutz, Widerruf bei sofortigem Download, Preis inkl. Steuern, grenzüberschreitenden Vertrieb sowie Kauf und Download prüfen. Shop erst dann aktiv schalten. Freiwilligen Newsletter separat mit Double-Opt-in, Einwilligungsnachweis und Abmeldung je Sprache einrichten.

Nach bestandenem Test erzeugt `python package_release.py ../shared/downloads` fünf geprüfte ZIP-Archive. Für das Buchangebot ausschließlich Wir-zwei-Buch.zip als Kaufdatei hochladen. Shop-Entwurf.zip ist ein internes Arbeitspaket.

Die zweisprachige [Produktvorschau](preview/index.html) lokal im Browser öffnen. Sie verlinkt auf die Kartenprobe und drei spielbare Angebote.
