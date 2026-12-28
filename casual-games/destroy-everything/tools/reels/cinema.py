"""Trailer and teasers from the film camera of the 3D arena (film_jobs.txt). Upright and wide, each from its own recording.
Times of the shots are seconds in the recording, all other numbers are beats."""
from kit import *
import edits
def P(tall, wide): return wide if WIDE else tall
def name(de, en, wide=None): return L(de, en) + (L("_quer", "_wide") if WIDE else "")
BOSSES = [("f_scrap", L("EISENKOLOSS", "IRON COLOSSUS")), ("f_harbor", L("HAFENLEVIATHAN", "HARBOR LEVIATHAN")), ("f_reactor", L("REAKTORWÄCHTER", "REACTOR SENTINEL")),
          ("f_frost", L("FROSTWÄCHTER", "FROST WARDEN")), ("f_neon", L("GLITCH-TYRANN", "GLITCH TYRANT")), ("f_magma", L("MAGMATITAN", "MAGMA TITAN"))]
SKINS = [("f_orig", "ORIGINAL"), ("f_ice", "FROST"), ("f_shadow", L("SCHATTEN", "SHADOW")), ("f_gold", "GOLD"), ("f_emerald", L("SMARAGD", "EMERALD"))]
LAND, KILL_MAGMA, KILL_FROST = 4.03, 3.47, 3.3     # when the titan lands, when the bosses fall. All boss scenes start with the boss falling from the sky, it lands after 0.6 s
LOW, TOP = P(1330, 900), P(330, 170)

def trailer():
    r = Reel(name("1_trailer", "1_trailer"), "boss", ["build", "build", "drop", "fill"] + ["drop"] * 5 + ["break", "fill"] + ["drop"] * 5 + ["break", "break"], .60)
    b = r.beat / FPS
    r.shot("f_arrive", LAND - 6 * b, 10, punch=0, flash=0, gain=1.1); r.sound("boom", r.at(6), 1.0)
    r.text(1, 5.6, L("HÖRST DU DAS?", "HEAR THAT?"), y=LOW, size=130, fill=WHITE, tilt=0)
    r.shot("f_magma", .6, 14, punch=.14, flash=.7, shake=18); r.text(10, 13.8, L("SIE SIND RIESIG.", "THEY ARE HUGE."), y=LOW, size=150, fill=RED)
    r.shot("f_grow", .1, 18, punch=.05, flash=.4); r.text(14.3, 17.8, L("DU NOCH NICHT.", "YOU ARE NOT. YET."), y=LOW, size=135, fill=WHITE)
    r.shot("f_grow", 2.4, 22, punch=.12, flash=.6, speed=2); r.text(18, 21.8, L("FRISS.", "EAT."), y=LOW, size=230, fill=BLUE)
    r.shot("f_grow", 6.2, 26, punch=.12, flash=.6, speed=2); r.text(22, 25.8, L("WACHSE.", "GROW."), y=LOW, size=230, fill=PURPLE)
    r.shot("f_hero", .3, 31, punch=.14, flash=.8, shake=12); r.shot("f_horde", .8, 36, punch=.14, flash=.7, shake=12)
    r.text(26, 35.8, L("ZERSTÖRE ALLES!", "DESTROY EVERYTHING!"), y=LOW, size=165)
    for k, (clip, who) in enumerate(BOSSES[:5]):
        a = 36 + k * 2.5; r.shot(clip, .3, a + 2.5, punch=.18, flash=.7, shake=16); r.plate(a, a + 2.5, who, LOW + P(30, 60), size=78)
    r.text(36, 48.4, L("6 BOSSE", "6 BOSSES"), y=TOP, size=200, fill=RED)
    if WIDE: r.phones(["a1", "a2", "a3"], 3.4, 54.5)
    else: r.shot("a2", 2.2, 51.5, punch=.06, flash=.6); r.shot("a1", 1.2, 54.5, punch=.06, flash=.6)
    r.text(48.5, 54.3, L("DU STEUERST.", "YOU ARE IN CONTROL."), y=P(1010, 540), size=150, fill=WHITE)
    for k, (clip, _) in enumerate(SKINS[1:]): r.shot(clip, .5 + k * 1.0, 56 + k * 1.5, punch=.14, flash=.7)
    r.text(54.5, 60.4, L("DEIN LOOK.", "YOUR LOOK."), y=LOW, size=180, fill=BLUE)
    n = r.n; r.shot("f_magma_end", KILL_MAGMA - 4 * b, 71, punch=.10, flash=.7, shake=10, gain=1.2); r.sound("boom", n + r.at(4), 1.0)
    r.text(61, 64.3, L("EIN TREFFER NOCH.", "ONE MORE HIT."), y=LOW, size=130, fill=WHITE); r.text(65, 70.8, L("BIST DU BEREIT?", "ARE YOU READY?"), y=LOW, size=155)
    r.live_end(6.5, "f_hero", 2.2)
    return r

def arrive():
    """A quiet street, something is coming."""
    r = Reel(name("2_teaser_ankunft", "2_teaser_arrival"), "boss", ["break", "build", "drop", "drop", "drop", "drop", "break"], .56, seed=4)
    b = r.beat / FPS
    r.shot("f_arrive", LAND - 8 * b, 12, punch=0, flash=0, gain=1.2); r.sound("boom", r.at(8), 1.1)
    r.text(.6, 4, L("HÖRST DU DAS?", "HEAR THAT?"), y=LOW, size=130, fill=WHITE, tilt=0); r.text(4.4, 7.7, L("DREH DICH UM.", "TURN AROUND."), y=LOW, size=135, fill=WHITE, tilt=0)
    r.shot("f_magma", .4, 17, punch=.18, flash=.8, shake=22); r.text(12, 16.8, L("MAGMATITAN", "MAGMA TITAN"), y=LOW, size=170, fill=RED)
    r.shot("f_magma_end", .6, 21, punch=.14, flash=.6, shake=14); r.text(17, 20.8, L("SCHAFFST DU IHN?", "CAN YOU BEAT IT?"), y=LOW, size=140, fill=WHITE)
    r.live_end(6.5, "f_magma", 1.2)
    return r

def bigger():
    """One take: the camera stands still, the mech does not."""
    r = Reel(name("3_teaser_klein_zu_riesig", "3_teaser_small_to_giant"), "battle", ["build", "fill", "drop", "drop", "drop", "drop", "break", "break"], .58, seed=9)
    b = r.beat / FPS
    r.shot("f_grow", 0, 5, punch=0, flash=0); r.text(.4, 4.8, L("DAS BIST DU.", "THIS IS YOU."), y=LOW, size=160, fill=WHITE)
    r.shot("f_grow", 5 * b, 13, punch=0, flash=0, speed=2, gain=.8); r.text(5.2, 12.6, L("DU FRISST ALLES.", "YOU EAT EVERYTHING."), y=LOW, size=145, fill=BLUE)
    r.shot("f_grow", 21 * b, 18, punch=.05, flash=.5); r.text(13.2, 17.8, L("DAS BIST DU JETZT.", "THIS IS YOU NOW."), y=LOW, size=140)
    r.shot("f_scrap_in", 1.0, 23, punch=.16, flash=.8, shake=20); r.text(18.6, 22.8, L("UND DAS IST ER.", "AND THIS IS HIM."), y=LOW, size=145, fill=RED)
    r.live_end(6.5, "f_scrap", 1.0)
    return r

def six():
    r = Reel(name("4_teaser_sechs_bosse", "4_teaser_six_bosses"), "boss", ["build"] + ["drop"] * 6 + ["break", "break"], .60, seed=12)
    r.shot("f_scrap_in", .7, 4, punch=.05, flash=0, shake=0); r.text(0, 3.9, L("WELCHER BOSS", "WHICH BOSS"), y=LOW - 80, size=130, fill=WHITE); r.text(.5, 3.9, L("MACHT DICH FERTIG?", "BREAKS YOU?"), y=LOW + 70, size=130, fill=RED)
    for k, (clip, who) in enumerate(BOSSES):
        a = 4 + k * 3.5; r.shot(clip, .25, a + 3.5, punch=.18, flash=.8, shake=18)
        r.text(a, a + 3.4, str(k + 1), y=TOP, size=300, tilt=-6); r.plate(a, a + 3.5, who, LOW + P(30, 60), size=84)
    r.live_end(6.5, "f_neon", 1.0, line=L("Schreib die Nummer in die Kommentare!", "Comment the number!"))
    return r

def looks():
    r = Reel(name("5_teaser_skins", "5_teaser_skins"), "battle", ["build"] + ["drop"] * 6 + ["break", "break"], .62, seed=21)
    for k, (clip, who) in enumerate(SKINS):
        r.shot(clip, r.n / FPS % 4, (k + 1) * 3, punch=.14, flash=.8, shake=6); r.text(k * 3, k * 3 + 2.9, str(k + 1), y=TOP, size=300, tilt=-6); r.plate(k * 3, k * 3 + 3, who, LOW + P(30, 60), size=92)
    for k, i in enumerate((3, 1, 4, 2, 3, 1)): r.shot(SKINS[i][0], 3.2 + k * .25, 16 + k * .75, punch=.12, flash=.6)
    r.text(15, 19.6, L("WELCHER IST DEINER?", "WHICH ONE IS YOURS?"), y=LOW, size=130, fill=WHITE)
    r.live_end(6.5, "f_gold", 1.5, line=L("Schreib deine Nummer in die Kommentare!", "Comment your number!"))
    return r

def last_hit():
    r = Reel(name("6_teaser_letzter_treffer", "6_teaser_last_hit"), "boss", ["build", "drop", "break", "drop", "drop", "break", "break"], .54, seed=30)
    b = r.beat / FPS
    r.shot("f_frost_end", KILL_FROST - 6 * b, 12, punch=0, flash=0, gain=1.25); r.sound("boom", r.at(6), 1.1)
    r.text(.4, 5.7, L("LETZTER TREFFER …", "LAST HIT …"), y=LOW, size=140, fill=WHITE); r.text(6.6, 11.8, L("ZERLEGT.", "WRECKED."), y=LOW, size=210)
    n = r.n; r.shot("f_magma_end", KILL_MAGMA - 3 * b, 21, punch=.12, flash=.8, shake=10, gain=1.25); r.sound("boom", n + r.at(3), 1.1)
    r.text(15.6, 20.8, L("DER NÄCHSTE, BITTE.", "NEXT, PLEASE."), y=LOW, size=135, fill=RED)
    r.live_end(6.5, "f_hero", 3.0)
    return r

def covers():
    """Cover pictures 1 to 6, one picture of the film with two or three words. Inside the middle square, the profile crops the rest."""
    import covers as cv
    for n, clip, at, one, two, fill in (
            (1, "f_hero", 2.0, L("DER", "THE"), "TRAILER", GOLD), (2, "f_arrive", 4.6, L("HÖRST DU", "HEAR"), L("DAS?", "THAT?"), RED),
            (3, "f_grow", 12.0, L("SO GROSS", "THIS BIG"), L("IN 10 SEKUNDEN", "IN 10 SECONDS"), GOLD), (4, "f_frost", 1.5, L("WELCHER", "WHICH"), "BOSS?", RED),
            (5, "f_gold", 2.6, L("WELCHER", "WHICH"), "SKIN?", BLUE), (6, "f_frost_end", 3.6, L("LETZTER", "LAST"), L("TREFFER", "HIT"), GOLD)):
        f = cv2.LUT(cv.still(clip, at), GRADE)
        yy = np.mgrid[0:H, 0:W][0].astype(np.float32); f = (f * (1 - .62 * np.clip((yy - 1000) / 420, 0, 1))[..., None]).astype(np.uint8)
        put(f, word(one, 130, WHITE, -4), W / 2, 1190); put(f, word(two, 210, fill, -4), W / 2, 1360); cv.logo(f, 1590, .36); cv.save(n, f)
