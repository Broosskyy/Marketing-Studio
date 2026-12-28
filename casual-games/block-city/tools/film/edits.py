"""The videos of Block City. Times of the shots are seconds in the recording, all other numbers are beats.
Tall: house, duel, trailer, match, looks. Wide (FILM_SHAPE=wide): wide."""
from kit import *
Q = SRC / "audio/sfx"
SFX.update({"horn": Q / "horn.wav", "win": Q / "victory.wav", "power": Q / "evolve.wav", "unlock": Q / "unlock.wav"})
TOP = 400

def house():
    """1: one house, four rockets and the great beam."""
    r = Reel(L("1_teaser_das_haus", "1_teaser_the_house"), "battle", ["build", "drop", "drop", "drop", "drop", "break"], .55)
    r.shot("tower", 0.0, 12, punch=0, flash=0)
    r.shot("fly", 2.1, 16, punch=.12, flash=.7, shake=10)
    r.text(0, 3.8, L("SIEHST DU", "SEE THIS"), y=TOP - 20, size=150, fill=WHITE); r.text(1, 3.8, L("DAS HAUS?", "HOUSE?"), y=TOP + 135, size=180)
    r.text(4, 7.8, L("JEDER BLOCK", "EVERY BLOCK"), y=TOP - 20, size=150, fill=WHITE); r.text(5, 7.8, L("GEHT KAPUTT.", "CAN BREAK."), y=TOP + 135, size=160, fill=RED)
    r.text(12, 15.8, L("AUCH IM FLUG.", "EVEN MID-AIR."), y=TOP, size=150, fill=BLUE)
    r.end(9)
    return r

def duel():
    """2: fists, energy and the great beam, one against one."""
    r = Reel(L("2_teaser_duell", "2_teaser_duel"), "boss", ["build", "drop", "drop", "drop", "drop", "drop", "break"], .55)
    r.shot("power", 0.0, 6, punch=0, flash=0)
    r.shot("duel", .4, 11, punch=.14, flash=.5, shake=10)
    r.shot("beam", 0.0, 15, punch=.16, flash=.8, shake=14)
    r.shot("beam", 2.5, 21, punch=.12, flash=.6, shake=10)
    r.text(0, 5.8, L("EINER GEGEN EINEN.", "ONE ON ONE."), y=TOP, size=140, fill=WHITE)
    r.text(6, 10.8, L("FÄUSTE.", "FISTS."), y=TOP, size=190)
    r.text(11, 14.8, L("ENERGIE.", "ENERGY."), y=TOP, size=190, fill=BLUE)
    r.text(15, 20.8, L("UND ER SCHIESST ZURÜCK.", "AND IT FIRES BACK."), y=TOP, size=120, fill=RED)
    r.end(10)
    return r

def _trailer(r, low, big):
    b = r.beat / FPS
    r.shot("street", 0.0, 6, punch=0, flash=0); r.text(.4, 5.8, L("EINE STADT AUS BLÖCKEN.", "A CITY MADE OF BLOCKS."), y=low, size=big, fill=WHITE)
    r.shot("tower", .4, 12, punch=.12, flash=.6, shake=8); r.text(6, 11.8, L("ALLES GEHT KAPUTT.", "EVERYTHING BREAKS."), y=low, size=big, fill=RED)
    for clip, start, end, name in (("night", 0.0, 16, L("KÄMPFE", "FIGHT")), ("fly", .5, 20, L("FLIEGE", "FLY")), ("build", .2, 24, L("BAUE", "BUILD")), ("car", 0.6, 28, L("FAHRE", "DRIVE"))):
        first = r.n / r.beat
        r.shot(clip, start, end, punch=.14, flash=.6, shake=8); r.text(first, end - .2, name, y=low, size=round(big * 1.5))
    for clip, start, end, name in (("street", 1.0, 32, L("TEAM: 5 GEGEN 5", "TEAMS: 5 VS 5")), ("duel", .6, 36, L("DUELL", "DUEL")), ("night", 3.2, 40, L("DER LETZTE GEWINNT", "LAST ONE STANDING"))):
        first = r.n / r.beat
        r.shot(clip, start, end, punch=.14, flash=.6, shake=8); r.plate(first, end, name, low, size=84)
    # Nobody should expect players from the internet.
    r.plate(28, 40, L("Mit Computer-Kämpfern, ohne Internet", "With computer fighters, no internet"), low + (150 if low < H / 2 else -130), size=46)
    r.shot("beam", 0.0, 44, punch=.16, flash=.8, shake=14)
    r.shot("power", 0.2, 48, punch=.16, flash=.6, shake=12); r.text(40, 47.8, L("ENERGIE FREISETZEN!", "UNLEASH YOUR ENERGY!"), y=low, size=big, fill=BLUE)
    r.shot("looks", 0.0, 54, punch=.08, flash=.6); r.text(48, 53.8, L("DEINE FARBE.", "YOUR COLOUR."), y=low, size=big, fill=WHITE)
    r.sound("horn", r.at(12), .5)
    r.end(11)
    return r

TRAILER = ["build", "build", "fill"] + ["drop"] * 7 + ["break", "fill"] + ["drop"] * 3 + ["break", "break"]
def trailer(): return _trailer(Reel("3_trailer", "battle", TRAILER, .58), TOP, 126)
def wide(): return _trailer(Reel(L("trailer_quer", "trailer_wide"), "battle", TRAILER, .58), 900, 126)

def match():
    """4: a piece of a team match as it looks in an upright browser, with all displays."""
    r = Reel(L("4_gameplay_team", "4_gameplay_team_match"), "battle", ["build", "build"] + ["drop"] * 8 + ["break", "drop", "break"], .40)
    r.frames("hud", 0.0, 760, gain=1.1)
    r.textf(6, 66, L("5 GEGEN 5.", "5 VS 5."), y=690, size=170, fill=WHITE); r.textf(24, 66, L("LOS!", "GO!"), y=850, size=200)
    r.texts.append(Plate(90, 200, L("Alle anderen: Computer-Kämpfer", "Everyone else: computer fighters"), 640, size=50))
    r.end(8)
    return r

def looks():
    """5: eight colours, one question."""
    r = Reel(L("5_welche_farbe", "5_which_colour"), "menu", ["drop"] * 5 + ["intro"], .8)
    names = L(["BLAU", "GLUT", "WALD", "SONNE", "VIOLETT", "EIS", "NACHT", "ROSE"], ["BLUE", "EMBER", "FOREST", "SUN", "VIOLET", "ICE", "NIGHT", "ROSE"])
    one = 22                       # pictures per colour in the recording
    for k, name in enumerate(names):
        r.frames("looks", k * one / FPS, one, flash=.7, punch=.10, grade=True)
        r.texts.append(Plate(k * one, (k + 1) * one, f"{k + 1}  {name}", 1400, size=92))
    r.textf(0, r.n, L("WELCHE FARBE", "WHICH COLOUR"), y=330, size=140, fill=WHITE); r.textf(8, r.n, L("BIST DU?", "ARE YOU?"), y=490, size=190)
    r.end(8, line=L("Schreib deine Nummer!", "Comment your number!"))
    return r
