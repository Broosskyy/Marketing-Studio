// Fixed values of the contract and how they are called on the pages.

export const SECTIONS = {
  vorschau: { title: '0.4.0 – Entwicklungsvorschau', one: 'Vorschau', text: 'Zwischenstand aus dem laufenden Spiel, noch nicht fertig. Der abgeschlossene Stand bleibt in den anderen Bereichen.' },
  figuren: { title: 'Figuren', one: 'Figur', text: 'Alle spielbaren Wesen und Begegnungen, nach Familien geordnet.' },
  welten: { title: 'Welten', one: 'Welt', text: 'Universen, Regionen und gemeinsame Szenen.' },
  piloten: { title: 'Piloten', one: 'Pilot', text: 'Sieben technische Proben. Jede beantwortet eine Frage.' },
  einstiege: { title: 'Einstiege', one: 'Einstieg', text: 'Sechs Vorschläge für den Beginn des Spiels.' },
  waffen: { title: 'Waffen', one: 'Waffe', text: 'Waffen, ihre Haltung und ihre Prüfungen.' },
  ausruestung: { title: 'Ausrüstung', one: 'Ausrüstung', text: 'Anzüge, Formen, Geräte und Fahrzeuge.' },
  medien: { title: 'Bilder und Videos', one: 'Aufnahme', text: 'Alle Aufnahmen aus Spiel, Entwurf und Technik.' },
  vergleiche: { title: 'Vergleiche', one: 'Vergleich', text: 'Vorher und nachher, mit gemessenen Werten.' },
  faehigkeiten: { title: 'Fähigkeiten', one: 'Fähigkeit', text: 'Kräfte, Wirkungen und Effekte.' },
  qualitaet: { title: 'Qualität', one: 'Prüfung', text: 'Prüfungen, Messwerte und ihr Verlauf.' },
  dokumente: { title: 'Dokumente', one: 'Dokument', text: 'Pläne, Berichte und Entscheidungen.' },
  builds: { title: 'Builds', one: 'Build', text: 'Spielbare Fassungen für PC und Handy.' },
};

export const KINDS = {
  eintrag: 'Eintrag', bild: 'Bild', video: 'Video', vergleich: 'Vergleich', dokument: 'Dokument',
  messung: 'Messung', pruefung: 'Prüfung', build: 'Build', problem: 'Problem',
};

export const ORIGINS = {
  spielbild: 'Spielbild',
  konzept: 'Konzept',
  rendering: 'Rendering',
  demonstrator: 'Technikprobe',
  messung: 'Messung',
  text: 'Text',
};
export const ORIGIN_TEXT = {
  spielbild: 'Aufgenommen im laufenden Spiel.',
  konzept: 'Entwurf. So sieht das Spiel noch nicht aus.',
  rendering: 'Gerendertes Modell, nicht aus dem laufenden Spiel.',
  demonstrator: 'Technische Probe, im normalen Spiel nicht erreichbar.',
  messung: 'Gemessene Werte.',
  text: 'Geschriebener Text.',
};

export const STAGES = { implementiert: 'Im Spiel', teilweise: 'Teilweise im Spiel', vorbereitet: 'Vorbereitet', geplant: 'Geplant' };
export const MATURITIES = { zwischenstand: 'Zwischenstand', final: 'Final' };
export const RESULTS = { bestanden: 'Bestanden', fehlgeschlagen: 'Fehlgeschlagen', nicht_getestet: 'Nicht getestet', vorbereitet: 'Vorbereitet' };
export const GROUPS = {
  ansichten: 'Ansichten', groessen: 'Größen', verwandlung: 'Verwandlung', szenen: 'Gemeinsame Szenen', ablauf: 'Ablauf',
};
export const SEVERITIES = { hoch: 'Schwer', mittel: 'Mittel', niedrig: 'Leicht' };
export const ROLES = ['thumb', 'view', 'full', 'video', 'poster', 'data'];
