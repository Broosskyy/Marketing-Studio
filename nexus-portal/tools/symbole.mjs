// Writes public/static/symbole.svg. All icons are drawn here, 24 x 24, one line weight, cut corners.
import { writeFileSync } from 'node:fs';

const icons = {
  // places
  uebersicht: '<path d="M3 11 12 4l9 7M6 9.5V20h12V9.5M10 20v-6h4v6"/>',
  inhalte: '<path d="M3 7.5 12 3l9 4.5-9 4.5zM3 12l9 4.5 9-4.5M3 16.5 12 21l9-4.5"/>',
  freigaben: '<path d="M12 3l2.3 2 3-.4.9 2.9 2.7 1.4-1 2.9 1 2.8-2.7 1.4-.9 2.9-3-.4L12 20.600l-2.300-2.100-3 .4-.9-2.900-2.700-1.400 1-2.800-1-2.900 2.700-1.400.9-2.900 3 .4zM8.500 12l2.500 2.500 4.500-5"/>',
  pakete: '<path d="M3 7.500 12 3l9 4.500v9L12 21l-9-4.500zM3 7.500l9 4.500 9-4.500M12 12v9M7.500 5.200l9 4.600v3.400"/>',
  suche: '<circle cx="10.500" cy="10.500" r="6.500"/><path d="M15.500 15.500 21 21"/>',
  einstellungen: '<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2.200"/><circle cx="9" cy="17" r="2.200"/>',
  // sections
  vorschau: '<circle cx="12" cy="11" r="8"/><circle cx="12" cy="11" r="4.500"/><path d="M6 21h12M8 17.900 7 21M16 17.900l1 3.100"/>',
  figuren: '<circle cx="8" cy="7" r="3.500"/><path d="M2.500 20v-4l3-3h5l3 3v4M16 4h5v5h-5zM15 20v-7h7v7"/>',
  welten: '<circle cx="12" cy="12" r="8.500"/><path d="M3.800 14.500 9 10l4 3.500 3-2.500 4.300 3"/>',
  piloten: '<path d="M9 3h6M10 3v6l-5.500 9.500L6 21h12l1.500-2.500L14 9V3M7.500 15h9"/>',
  einstiege: '<path d="M5 21V10a7 7 0 0 1 14 0v11M3 21h18M9.500 21v-8.500a2.500 2.500 0 0 1 5 0V21"/>',
  waffen: '<path d="M20.500 3.500 9 15M20.500 3.500l-1 5L11 17M20.500 3.500l-5 1L7 13M5 13l6 6M8 16l-4.500 4.500"/>',
  ausruestung: '<path d="M8 4 4 6v5l2 1v8h12v-8l2-1V6l-4-2-2 3h-4zM6 15h12"/>',
  medien: '<path d="M3 5h18v14H3zM3 16l5-5 4 4 3-3 6 5"/><circle cx="16" cy="9" r="1.500"/>',
  vergleiche: '<path d="M12 3v18M3 6h6v12H3M21 6h-6v12h6"/><path d="M6 10v4M18 10v4"/>',
  faehigkeiten: '<path d="M13 2.500 5 13.500h6l-1 8 9-12h-6.500z"/>',
  qualitaet: '<path d="M2.500 15.500 15.500 2.500l6 6-13 13zM6 12l2 2M9 9l3 3M12 6l2 2"/>',
  dokumente: '<path d="M5 3h10l4 4v14H5zM15 3v4h4M8.500 11.500h7M8.500 14.500h7M8.500 17.500h4"/>',
  builds: '<path d="M3 5h18v14H3zM3 9.700h18M3 14.300h18M9 5v4.700M15 9.700v4.600M9 14.300V19"/>',
  // origin
  spielbild: '<path d="M7 7h10l3.500 4v5.500L18 18l-3-3H9l-3 3-2.500-1.500V11zM8 9.500v4M6 11.500h4"/><path d="M15.500 11.500h.01M17.500 13h.01" stroke-width="2.600"/>',
  konzept: '<path d="M4 20l1-5L16 4l4 4L9 19zM13.500 6.500l4 4M5 15l4 4"/>',
  rendering: '<path d="M12 3l8 4.500v9L12 21l-8-4.500v-9zM4 7.500l8 4.500 8-4.500M12 12v9"/>',
  demonstrator: '<path d="M9 3h6M10 3v6l-5.500 9.500L6 21h12l1.500-2.500L14 9V3M7.500 15h9"/>',
  messung: '<path d="M2.500 15.500 15.500 2.500l6 6-13 13zM6 12l2 2M9 9l3 3M12 6l2 2"/>',
  text: '<path d="M4 6h16M4 10h16M4 14h16M4 18h9"/>',
  // stage: a wall of four stones that fills up
  implementiert: '<path class="v" d="M3 4h8v7H3zM13 4h8v7h-8zM3 13h8v7H3zM13 13h8v7h-8z"/>',
  teilweise: '<path d="M4 5h6v5H4zM14 5h6v5h-6z"/><path class="v" d="M3 13h8v7H3zM13 13h8v7h-8z"/>',
  vorbereitet: '<path d="M4 5h6v5H4zM14 5h6v5h-6zM14 14h6v5h-6z"/><path class="v" d="M3 13h8v7H3z"/>',
  geplant: '<path d="M4 5h6v5H4zM14 5h6v5h-6zM14 14h6v5h-6zM4 14h6v5H4z" stroke-dasharray="2.200 2.200"/>',
  // maturity
  zwischenstand: '<circle cx="12" cy="12" r="8.500"/><path class="v" d="M12 3.500a8.500 8.500 0 0 0 0 17z"/>',
  final: '<path class="v" d="M12 2.500 21.500 12 12 21.500 2.500 12z"/>',
  // status of a revision
  neu: '<path class="v" d="M12 2.500l2.400 7.100 7.100 2.400-7.100 2.400L12 21.500l-2.400-7.100L2.500 12l7.100-2.400z"/>',
  offen: '<circle cx="12" cy="12" r="8.500"/>',
  in_pruefung: '<path d="M2.500 12 7 7.500l5-1.500 5 1.500 4.500 4.500-4.500 4.500-5 1.500-5-1.500z"/><circle cx="12" cy="12" r="2.500"/>',
  freigegeben: '<path class="v" d="M12 2l2.600 2.200 3.300-.4 1 3.200 3 1.500-1.100 3.100 1.100 3.100-3 1.500-1 3.200-3.300-.4L12 21.200 9.400 19l-3.300.4-1-3.200-3-1.500 1.100-3.100L2.100 8.500l3-1.500 1-3.200 3.300.4z"/><path class="n" d="M7.800 11.800l3 3 5.400-6"/>',
  abgelehnt: '<path d="M8 3h8l5 5v8l-5 5H8l-5-5V8zM8.500 8.500l7 7M15.500 8.500l-7 7"/>',
  ueberarbeitung: '<path d="M4 4v6h6M4.500 9.500A8.300 8.300 0 1 1 3.800 14M12 8v5M12 16.200h.01"/>',
  ueberarbeitet: '<path d="M4 4v6h6M4.500 9.500A8.300 8.300 0 1 1 3.800 14M8.500 12.500l2.500 2.500 4.500-5"/>',
  // results of tests: always square, never the round seal
  bestanden: '<path d="M4 4h16v16H4zM8 12.500l2.800 2.800L16 9"/>',
  fehlgeschlagen: '<path class="v" d="M3 3h18v18H3z"/><path class="n" d="M8 8l8 8M16 8l-8 8"/>',
  nicht_getestet: '<path d="M4 4h16v16H4z" stroke-dasharray="3 2.330"/><path d="M8.500 12h7"/>',
  vorbereitet_test: '<path d="M4 4h16v16H4z"/><path class="v" d="M10 10h4v4h-4z"/>',
  // actions
  kommentar: '<path d="M3 4h18v12H11l-5 5v-5H3zM7.500 8.500h9M7.500 11.500h6"/>',
  favorit: '<path d="M12 3l2.700 5.700 6.300.8-4.600 4.300 1.200 6.200L12 17l-5.600 3 1.200-6.200L3 9.500l6.300-.8z"/>',
  favorit_an: '<path class="v" d="M12 2.500l2.900 6 6.600.9-4.800 4.500 1.200 6.600L12 17.200l-5.900 3.300 1.200-6.600L2.500 9.400l6.600-.9z"/>',
  spaeter: '<path d="M6 3h12v18l-6-5-6 5z"/>',
  spaeter_an: '<path class="v" d="M5 2.500h14v20l-7-6-7 6z"/>',
  teilen: '<path d="M12 15V3M7.500 7.500 12 3l4.500 4.500M6 11H4v10h16V11h-2"/>',
  laden: '<path d="M12 3v12M7.500 10.500 12 15l4.500-4.500M4 17v4h16v-4"/>',
  link: '<path d="M10 14a4 4 0 0 0 6 .4l3-3a4.200 4.200 0 0 0-6-6l-1.500 1.500M14 10a4 4 0 0 0-6-.4l-3 3a4.200 4.200 0 0 0 6 6l1.500-1.500"/>',
  vollbild: '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>',
  zu: '<path d="M5 5l14 14M19 5 5 19"/>',
  links: '<path d="M15 4l-8 8 8 8"/>',
  rechts: '<path d="M9 4l8 8-8 8"/>',
  runter: '<path d="M4 9l8 8 8-8"/>',
  plus: '<path d="M12 4v16M4 12h16"/>',
  minus: '<path d="M4 12h16"/>',
  filter: '<path d="M3 5h18l-7 8v7l-4-2v-5z"/>',
  auswahl: '<path d="M4 4h16v16H4z"/>',
  auswahl_an: '<path class="v" d="M3 3h18v18H3z"/><path class="n" d="M7.500 12.500l3 3 6-7"/>',
  bogen: '<path d="M3 4h7v7H3zM14 4h7v7h-7zM3 14h7v6H3zM14 14h7v6h-7z"/>',
  kopieren: '<path d="M8 8h13v13H8zM16 8V3H3v13h5"/>',
  abspielen: '<path class="v" d="M6 3.500 20 12 6 20.500z"/>',
  pause: '<path class="v" d="M6 4h4v16H6zM14 4h4v16h-4z"/>',
  bild_vor: '<path class="v" d="M5 4l9 8-9 8z"/><path d="M18 4v16"/>',
  bild_zurueck: '<path class="v" d="M19 4l-9 8 9 8z"/><path d="M6 4v16"/>',
  ton_an: '<path d="M4 9h4l5-5v16l-5-5H4zM16.500 8.500a5 5 0 0 1 0 7M19 6a8.500 8.500 0 0 1 0 12"/>',
  ton: '<path d="M4 9h4l5-5v16l-5-5H4zM16.500 9a4.500 4.500 0 0 1 0 6M19 6.500a8 8 0 0 1 0 11"/>',
  ton_aus: '<path d="M4 9h4l5-5v16l-5-5H4zM16.500 9.500l5 5M21.500 9.500l-5 5"/>',
  ton_ohne: '<path d="M4 9h4l5-5v16l-5-5H4z" stroke-dasharray="2.500 2"/>',
  neben: '<path d="M3 5h8v14H3zM13 5h8v14h-8z"/>',
  schieber: '<path d="M3 5h18v14H3zM12 3v18M8.5 9.500 6 12l2.500 2.500M15.500 9.500 18 12l-2.500 2.500"/>',
  wechsel: '<path d="M3 8h13v12H3zM8 8V4h13v12h-5"/>',
  schleife: '<path d="M4 11V8l3-3h11M15 2l3.500 3L15 8M20 13v3l-3 3H6M9 22l-3.500-3L9 16"/>',
  marke: '<path d="M12 21.500 6 13a7 7 0 1 1 12 0z"/><circle cx="12" cy="9" r="2.200"/>',
  geraet: '<path d="M7 2.500h10v19H7zM10.500 18.500h3"/>',
  schluessel: '<circle cx="8" cy="15" r="4.500"/><path d="M11.500 11.500 20 3M16 7l3 3M13.500 9.500l2 2"/>',
  warnung: '<path d="M12 3 22 20.500H2zM12 9.500v5M12 17.500h.01"/>',
  uhr: '<circle cx="12" cy="12" r="8.500"/><path d="M12 7v5l3.500 2"/>',
  verlauf: '<path d="M3 20h18M4 15l5-5 4 3 7-8"/>',
  extern: '<path d="M13 4h7v7M20 4l-9 9M9 5H4v15h15v-5"/>',
  mehr: '<path d="M3.500 12h3M10.500 12h3M17.500 12h3" stroke-width="3"/>',
  abmelden: '<path d="M14 4H4v16h10M9 12h12M17 8l4 4-4 4"/>',
};

const body = Object.entries(icons).map(([name, art]) => `<symbol id="${name}" viewBox="0 0 24 24">${art
  .replace(/(\d\.\d*?[1-9])0+(?=\D)/g, '$1').replace(/(\d)\.0+(?=\D)/g, '$1')
  .replaceAll('class="v"', 'fill="currentColor" stroke="none"')
  .replaceAll('class="n"', 'stroke="var(--i-innen,#141d33)" stroke-width="2.4"')}</symbol>`).join('\n');
writeFileSync(new URL('../public/static/symbole.svg', import.meta.url),
  `<svg xmlns="http://www.w3.org/2000/svg" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="miter" stroke-linecap="butt">\n${body}\n</svg>\n`);
console.log(`${Object.keys(icons).length} icons`);
