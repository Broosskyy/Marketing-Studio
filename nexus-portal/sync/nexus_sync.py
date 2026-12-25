"""Nexus portal: finds what is new, converts it, uploads it. Without arguments: a normal run. All commands: --hilfe"""
import argparse
import shutil
import sys
import traceback
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from nexus import catalog, feedback, media, qr, quiet, rules   # noqa: E402
from nexus.api import Failed, Portal                           # noqa: E402
from nexus.config import PARTS, Settings, Sources, Stop        # noqa: E402
from nexus.guard import Guard                                  # noqa: E402
from nexus.run import NAMES, Run, size                         # noqa: E402
from nexus.state import Busy, Lock, Log, State                 # noqa: E402

STATES = {'neu': 'neu', 'fassung': 'geändert', 'beschriftung': 'nur Text oder Zuordnung', 'gleich': 'unverändert'}


def arguments(argv):
    p = argparse.ArgumentParser(prog='nexus-sync', usage='nexus-sync [befehl] [schalter]', add_help=False, description='Bringt Bilder, Filme, Berichte und Dokumente von Nexus Ascension ins Portal.', formatter_class=argparse.RawDescriptionHelpFormatter, epilog='''Befehle:
  (keiner)                      finden, umwandeln, hochladen, was neu ist
  einrichten                    legt den Einstellungsordner an
  kopplung                      einmaliger Link für ein neues Handy, auch als QR-Code
  rueckmeldungen                holt Freigaben, Änderungswünsche und Kommentare
  antwort <inhalt> <text>       schreibt eine Antwort zu einem Inhalt
  speicher                      Belegung im Portal und auf dem PC
  aufraeumen                    blendet Inhalte aus, die es am PC nicht mehr gibt
  neu-aufbauen                  vergisst, was hochgeladen wurde, und gleicht alles neu ab
  nach-pruefung <Shots-Ordner>  Lauf nach einem Build oder einer Prüfrunde''')
    p.add_argument('befehl', nargs='?', default='abgleich', choices=['abgleich', 'einrichten', 'kopplung', 'rueckmeldungen', 'antwort', 'speicher', 'aufraeumen', 'neu-aufbauen', 'nach-pruefung'], metavar='befehl', help=argparse.SUPPRESS)
    p.add_argument('rest', nargs='*', help=argparse.SUPPRESS)
    p.add_argument('--probe', action='store_true', help='nur zeigen, nichts ändern')
    p.add_argument('--nur', choices=PARTS, metavar='BEREICH', help='nur ein Bereich: '+', '.join(PARTS))
    p.add_argument('--ja', action='store_true', help='auch über 600 MB weitermachen (die Obergrenze von 800 MB bleibt)')
    p.add_argument('--alle-bilder', action='store_true', help='auch fast unveränderte Bilder als neue Fassung hochladen')
    p.add_argument('--fassung', type=int, help='bei antwort: Nummer der Fassung')
    p.add_argument('--ueberarbeitet', action='store_true', help='bei antwort: Stand auf „Überarbeitung abgeschlossen“ setzen')
    p.add_argument('--in-pruefung', action='store_true', help='bei antwort: Stand auf „In Prüfung“ setzen')
    p.add_argument('--stunden', type=int, default=24, help='bei kopplung: wie lange der Link gilt')
    p.add_argument('--hilfe', '-h', action='help', help='diese Hilfe')
    p._positionals.title, p._optionals.title = '', 'Schalter'
    return p.parse_args(argv)


def some(n, one, more):
    return f'{n} {one if n == 1 else more}'


def collect(settings, log, shots=None):
    """Settings and rules become the catalogue. `shots`: folder of a test round, then its project comes first."""
    if shots:
        folder = Path(shots).resolve()
        root = folder.parent.parent
        if folder.name != 'Shots' or not (root/'Docs').is_dir():
            raise Stop('nach-pruefung erwartet den Ordner „Unity/Shots“ eines Projektordners, in dem auch „Docs“ liegt.')
        if settings.roots and root not in [r.resolve() for r in settings.roots]:
            raise Stop('Dieser Ordner steht nicht unter „wurzeln“ in einstellungen.json. Unfertiges aus anderen Arbeitsordnern kommt nicht ins Portal.')
        settings.roots = [root, *(r for r in settings.roots if r.resolve() != root)]
    found = rules.load()
    sources = Sources(settings, found)
    log.only(f'Quelle: {sources.project}, Version {sources.version}')
    return catalog.build(settings, sources, found, Guard(), log)


def report(c, jobs, run, log, short=False):
    """What was found, by part, and what stays out."""
    table = {p: Counter(j.state for j in jobs if j.item.section == p) for p in PARTS}
    log(f'{len(c.items)} Inhalte in Version {c.version}:')
    for p in PARTS:
        if table[p]:
            log(f'  {NAMES[p]+":":<13}{sum(table[p].values()):>4}'+(f'  ({", ".join(f"{n} {STATES[s]}" for s, n in table[p].items() if s != "gleich")})' if set(table[p])-{'gleich'} else ''))
    if not short:
        out = c.left+c.unused
        if out:
            log(f'Weggelassen: {sum(out.values())} Dateien')
            for why, n in out.most_common():
                log(f'  {n:>5}  {why}')
    if c.waiting:
        log(some(len(c.waiting), 'Datei wird gerade geschrieben und kommt', 'Dateien werden gerade geschrieben und kommen')+' beim nächsten Lauf dran.')
    if run.waits:
        log(some(len(run.waits), 'Inhalt bleibt, wie er ist', 'Inhalte bleiben, wie sie sind')+': Der Prüfteil dazu läuft gerade noch einmal.')
    for where, what in c.guard.notes:
        log.only(f'{where}: {what}')
    if c.guard.notes:
        log('In '+some(len({w for w, _ in c.guard.notes}), 'Text', 'Texten')+' wurden Pfade des PCs entfernt.')
    for x in c.problems:
        log('Achtung: '+x)
    gone = run.gone()
    if gone and c.left[catalog.RUNNING]:
        log(some(len(gone), 'Inhalt fehlt', 'Inhalte fehlen')+' am PC gerade, weil eine Prüfrunde läuft. Im Portal bleibt alles stehen.')
    elif gone:
        log(some(len(gone), 'Inhalt', 'Inhalte')+' im Portal gibt es am PC nicht mehr. Ausblenden mit: nexus-sync aufraeumen')
        for i in gone:
            log.only('  nicht mehr da: '+i)


def synchronise(settings, args, log, shots=None):
    with Lock(settings.home):
        c = collect(settings, log, shots)
        state = State(settings.home, settings.address or 'ohne')
        work = settings.home/'arbeit'
        still = quiet.Quiet(settings.home.parent/'locks', log)
        converter = media.Converter(work, still, settings['ffmpeg'])
        portal = None if args.probe else Portal(settings.address, settings.key, say=log)
        run = Run(settings, c, portal, converter, log, args.nur, args.alle_bilder, state)
        still.wait()
        jobs = run.jobs()
        report(c, jobs, run, log)
        if args.probe:
            new = [j for j in jobs if j.state != 'gleich']
            log(f'Probe: {len(new)} Inhalte würden hochgeladen, geschätzt {size(sum(j.bytes for j in new))}. Es wurde nichts geändert.')
            state.save()
            return 0
        try:
            good = run.go(jobs, args.ja)
        finally:
            for x in run.bad:
                log('Unbrauchbar: '+x)
            for x in run.errors:
                log('Fehler: '+x)
        if not good:
            return 3
        n = run.count
        log(f'Fertig: {n["created"]} neu, {n["revised"]} neue Fassungen, {n["updated"]} nur Text geändert, {n["unchanged"]} unverändert. {run.uploads} Dateien, {size(run.sent)} hochgeladen.')
        if run.slimmed:
            log(some(run.slimmed, 'abgelöste Fassung hat ihre großen Dateien', 'abgelöste Fassungen haben ihre großen Dateien')+f' abgegeben, {size(run.freed)} frei geworden. Die Originale liegen am PC.')
        if run.kept:
            log(some(len(run.kept), 'Bild ist fast unverändert und behielt seine', 'Bilder sind fast unverändert und behielten ihre')+' bisherige Fassung.')
            log.only('  '+', '.join(run.kept))
        return 1 if run.errors else 0


def folder_size(folder):
    return sum(f.stat().st_size for f in Path(folder).rglob('*') if f.is_file())


def main(argv=None):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    args = arguments(argv)
    quiet.modest()
    settings = Settings()
    after = args.befehl == 'nach-pruefung'
    fresh = settings.prepare()
    log = Log(settings.home)
    log.only(' '.join(sys.argv[1:]) or 'abgleich')
    try:
        if args.befehl == 'einrichten' or fresh and not args.probe and not after:
            log(('Einstellungsordner angelegt: ' if fresh else 'Einstellungsordner: ')+str(settings.home))
            log('Dort hinein gehören: in „einstellungen.json“ die Adresse des Portals ("adresse"), in „schluessel.txt“ der Schlüssel des Werkzeugs. Beides kommt nicht ins Git.')
            log(f'Adresse: {"eingetragen" if settings.address else "fehlt noch"}. Schlüssel: {"vorhanden" if settings.key else "fehlt noch"}.')
            if args.befehl == 'einrichten' or not settings.address or not settings.key:
                return 0
        if args.befehl == 'abgleich':
            return synchronise(settings, args, log)
        if after:
            if len(args.rest) != 1:
                raise Stop('Aufruf: nexus-sync nach-pruefung <Shots-Ordner>')
            if not settings.address or not settings.key:
                log('Portal: noch nicht eingerichtet, es wird nichts abgeglichen.')
                return 0
            quiet.rest(settings['ruhezeit_s']+2, log)
            args.ja = True                                     # nobody is there to answer, the upper limit still holds
            synchronise(settings, args, log, args.rest[0])
            return 0
        portal = Portal(settings.address, settings.key, say=log)
        if args.befehl == 'kopplung':
            d = portal.post('pair', {'hours': args.stunden})
            # The link opens the portal: it goes to the screen only, never into the log.
            print(f'\nDiesen Link einmal auf dem neuen Handy öffnen, er gilt bis {feedback.when(d["expires_at"])} Uhr und nur ein einziges Mal:\n\n{d["url"]}\n')
            print(qr.show(d['url']))
            print('Wer diesen Link zuerst öffnet, hat Zugang. Nicht weitergeben.')
            log.only('Kopplungslink erzeugt.')
        elif args.befehl == 'rueckmeldungen':
            data, new = feedback.fetch(portal, settings, State(settings.home, settings.address))
            n = Counter(r['status'] for r in new)
            log(some(len(new), 'neue Rückmeldung', 'neue Rückmeldungen')+f': {some(n["freigegeben"], "Freigabe", "Freigaben")}, {some(n["ueberarbeitung"], "Änderungswunsch", "Änderungswünsche")}, {n["abgelehnt"]} abgelehnt, {len(new)-n["freigegeben"]-n["ueberarbeitung"]-n["abgelehnt"]} Kommentare und anderes.')
            log(f'Alles zum Nachlesen: {settings.home/"rueckmeldungen.md"}')
        elif args.befehl == 'antwort':
            if len(args.rest) < 2:
                raise Stop('Aufruf: nexus-sync antwort <inhalt> <text>')
            item, text = args.rest[0], Guard().text(' '.join(args.rest[1:]), 'Antwort')
            rev = feedback.revision(portal, item, args.fassung)
            status = 'ueberarbeitet' if args.ueberarbeitet else 'in_pruefung' if args.in_pruefung else None
            d = portal.post('answer', {'item': item, 'rev': rev, 'status': status, 'text': text})
            log(f'Antwort zu „{item}“, Fassung {rev}, '+('gespeichert.' if d['created'] else 'war schon da.'))
        elif args.befehl == 'speicher':
            d = portal.get('usage')
            log(f'Portal: {d["files"]} Dateien, {size(d["bytes"])} von {size(settings["grenze_mb"]*1_000_000)} erlaubten. Datenbank: {size(d["database"]) if d.get("database") else "unbekannt"}.')
            log(f'PC: Einstellungsordner {size(folder_size(settings.home))}, frei auf dem Laufwerk {shutil.disk_usage(settings.home).free/1024**3:.0f} GB.')
        elif args.befehl == 'aufraeumen':
            with Lock(settings.home):
                c = collect(settings, log)
                if c.left[catalog.RUNNING] or c.waiting:
                    raise Stop('Es läuft gerade eine Prüfrunde. Ausgeblendet wird erst, wenn sie fertig ist, sonst träfe es die falschen Inhalte.')
                run = Run(settings, c, portal, log=log, only=args.nur)
                gone = run.gone()
                if args.probe or not gone:
                    log(f'{len(gone)} Inhalte gibt es am PC nicht mehr'+(': '+', '.join(gone) if gone else '.'))
                else:
                    run.hide()
                    log(f'{len(gone)} Inhalte ausgeblendet. Dateien und Rückmeldungen bleiben im Portal.')
        elif args.befehl == 'neu-aufbauen':
            with Lock(settings.home):
                state = State(settings.home, settings.address)
                state.items.clear()
                state.save()
            log('Gemerkter Stand vergessen.')
            return synchronise(settings, args, log)
        return 0
    except Busy as e:
        log(str(e))
        return 0 if after else 2
    except (Stop, Failed) as e:
        log('Abgebrochen: '+str(e))
        return 0 if after else 1
    except KeyboardInterrupt:
        log('Unterbrochen. Der nächste Lauf macht an dieser Stelle weiter.')
        return 0 if after else 1
    except Exception as e:                                     # a build or a test round must never fail because of the portal
        log.only(traceback.format_exc())
        log(f'Unerwarteter Fehler: {type(e).__name__}: {e}. Einzelheiten stehen in {log.path}. Was schon hochgeladen ist, bleibt gültig.')
        return 0 if after else 1


if __name__ == '__main__':
    sys.exit(main())
