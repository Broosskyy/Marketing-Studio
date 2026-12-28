"""Trailer and teasers of the 2D game (flat_jobs.txt) with pictures of the game shown large. Upright and wide.
Times of the shots are seconds in the recording, all other numbers are beats."""
from kit import *
import edits
from cinema import P, name, LOW, TOP
B = "art/wave01/bosses/boss_"
WORLDS = [("d_scrap", L("SCHROTTPLATZ", "SCRAPYARD")), ("d_reactor", L("REAKTOR", "REACTOR")), ("d_harbor", L("HAFEN", "HARBOR")), ("d_frost", L("FROSTWERK", "FROSTWORKS")), ("d_magma", L("MAGMASCHMIEDE", "MAGMA FORGE")), ("d_neon", L("NEON-STADT", "NEON CITY"))]
# picture, colour, recording, name, where the fight is in the upright picture (x, y, how near)
FOES = {"scrap": (B + "colossus.webp", (230, 96, 40), "d_b_scrap", L("EISENKOLOSS", "IRON COLOSSUS"), (.70, .74, 1.45)),
        "harbor": (B + "leviathan.webp", (40, 170, 190), "d_b_harbor", L("HAFENLEVIATHAN", "HARBOR LEVIATHAN"), None),
        "reactor": (B + "sentinel.webp", (60, 150, 255), "d_b_reactor", L("REAKTORWÄCHTER", "REACTOR SENTINEL"), (.28, .24, 1.45)),
        "frost": (B + "frost_warden.webp", (90, 200, 255), "d_b_frost", L("FROSTWÄCHTER", "FROST WARDEN"), None),
        "neon": ("art/tyrant.png", (200, 60, 255), "d_b_neon", L("GLITCH-TYRANN", "GLITCH TYRANT"), None),
        "magma": (B + "magma_titan.webp", (240, 60, 20), "d_b_magma", L("MAGMATITAN", "MAGMA TITAN"), None)}
SKINS = [("original", (255, 170, 40)), ("rust", (200, 100, 50)), ("jungle", (90, 160, 60)), ("toxic", (130, 230, 30)), ("shadow", (230, 40, 70)), ("frost", (110, 200, 255)), ("nova", (200, 90, 255)), ("gold", (255, 205, 60)), ("master", (255, 120, 60)), ("crystal", (120, 140, 255)), ("emerald", (40, 210, 120))]
def skin(n): return "art/wave01/player/player_mk4.webp" if n == "original" else f"art/skins/{n}/player_mk4.webp"
def evo(size): return [(f"art/wave01/player/player_mk{k}.webp", c, round(size * z)) for k, c, z in ((1, (70, 160, 200), .42), (2, (70, 120, 255), .60), (3, (150, 80, 255), .80), (4, (255, 150, 30), 1.0))]
BIG = P(980, 800)

def fight(r, key, card, until, start=.2, **kw):
    path, colour, clip, who, focus = FOES[key]
    a = r.n; r.play(Versus(r.beat, path, colour), card, flash=.7); r.sound("boom", a + 6, .75)
    r.shot(clip, start, until, punch=.12, flash=.7, shake=14, focus=None if WIDE else focus, gain=1.1, **kw); return who

def trailer():
    r = Reel(name("2D_1_trailer", "2D_1_trailer"), "battle", ["build", "fill"] + ["drop"] * 6 + ["break", "fill"] + ["drop"] * 5 + ["break", "break"], .60, seed=41)
    b = r.beat / FPS
    r.shot("d_grow", 0, 4, punch=0, flash=0); r.text(.4, 3.8, L("DU FÄNGST KLEIN AN.", "YOU START SMALL."), y=LOW, size=130, fill=WHITE)
    r.play(Show(evo(BIG), r.beat, P(.44, .43)), 8); r.text(4, 7.9, L("WERDE RIESIG!", "BECOME A GIANT!"), y=LOW + P(120, 0), size=175)
    for k in range(4): r.sound("boom", r.at(4 + k), .35 + .15 * k)
    for k, (clip, where) in enumerate(WORLDS): r.shot(clip, .25, 10 + 2 * k, punch=.16, flash=.6, shake=12, gain=1.1); r.plate(8 + 2 * k, 10 + 2 * k, where, LOW + P(110, 70), size=72)
    r.text(8, 13.8, L("6 WELTEN.", "6 WORLDS."), y=TOP, size=200, fill=BLUE); r.text(14, 19.8, L("ZERSTÖRE ALLES!", "DESTROY EVERYTHING!"), y=TOP, size=165)
    for k, key in enumerate(("magma", "frost", "scrap")): fight(r, key, 21.5 + k * 4.5, 24.5 + k * 4.5); r.plate(20 + k * 4.5, 21.5 + k * 4.5, FOES[key][3], P(960, 990) + P(690, 0), size=70)
    for k in range(3): r.text(21.6 + k * 4.5, 24.4 + k * 4.5, L("6 BOSSE.", "6 BOSSES."), y=TOP, size=190, fill=RED, hit=k == 0)
    if WIDE: r.phones(["td_harbor", "td_frost", "td_neon"], 2.0, 39.5)
    else: r.shot("td_frost", 2.0, 36.5, punch=.12, flash=.6, focus=(.70, .36, 1.9), gain=1.1); r.shot("td_neon", 2.4, 39.5, punch=.10, flash=.5, focus=(.6, .37, 1.7), gain=1.1)
    r.text(33.5, 39.3, "TOWER DEFENSE.", y=P(1330, 900), size=150, fill=WHITE)
    r.play(Show([(skin(s), c, round(BIG * .92)) for s, c in SKINS], 6, P(.44, .43)), 45); r.text(39.7, 44.8, L("10 SKINS ZUM FREISPIELEN.", "10 SKINS TO EARN."), y=LOW + P(120, 0), size=130, fill=WHITE)
    r.shot("d_magma_end", max(.05, KILL_MAGMA - 6.5 * b), 51.5, punch=.10, flash=.7, shake=10, gain=1.2, focus=None if WIDE else (.52, .2, 1.12)); r.sound("boom", r.n, 1.0)   # the cut is the kill
    r.text(45.4, 51.3, L("WIE GROSS WIRST DU?", "HOW BIG WILL YOU GET?"), y=LOW, size=125)
    r.live_end(7, "d_neon", .1)
    return r

def giant():
    r = Reel(name("2D_2_teaser_werde_riesig", "2D_2_teaser_become_a_giant"), "battle", ["build", "fill", "drop", "drop", "drop", "break", "break"], .60, seed=43)
    b = r.beat / FPS
    r.shot("d_grow", 0, 4, punch=0, flash=0); r.text(.3, 3.8, L("SEKUNDE 1.", "SECOND 1."), y=TOP + P(60, 0), size=170, fill=WHITE)
    r.play(Show(evo(BIG), r.beat * 1.0, P(.44, .43)), 8); r.text(4, 7.9, L("FRISS. WACHSE.", "EAT. GROW."), y=LOW + P(120, 0), size=170, fill=BLUE)
    for k in range(4): r.sound("boom", r.at(4 + k), .35 + .15 * k)
    r.shot("d_grow", 9.2, 12.5, punch=.16, flash=.7, shake=12); r.text(8, 12.3, L("SEKUNDE 10.", "SECOND 10."), y=TOP + P(60, 0), size=180)
    r.shot("d_neon", .3, 16, punch=.14, flash=.6, shake=12); r.text(12.6, 15.8, L("NICHTS IST SICHER.", "NOTHING IS SAFE."), y=LOW, size=130, fill=RED)
    r.live_end(7, "d_scrap", .1)
    return r

def duels():
    r = Reel(name("2D_3_teaser_boss_duelle", "2D_3_teaser_boss_duels"), "boss", ["build"] + ["drop"] * 6 + ["break", "break"], .60, seed=44)
    for k, key in enumerate(("scrap", "harbor", "reactor", "frost", "neon", "magma")):
        a = k * 4.0; who = fight(r, key, a + 2, a + 4)
        r.plate(a, a + 4, who, P(1650, 990), size=76)
        if k: r.text(a + 2, a + 3.9, str(k + 1), y=TOP, size=280, tilt=-6, hit=False)
    r.text(2, 3.9, L("WER GEWINNT?", "WHO WINS?"), y=TOP, size=170, fill=WHITE)
    r.live_end(7, "d_b_magma", .5, line=L("Wen schaffst du? Schreib die Nummer!", "Who can you beat? Comment the number!"))
    return r

def shot_of_you():
    """The skins change quickly, but behind them hardly anything flashes: same place, same size, dark colours."""
    r = Reel(name("2D_4_teaser_skin_screenshot", "2D_4_teaser_skin_screenshot"), "battle", ["build", "drop", "drop", "drop", "drop", "break", "break"], .62, seed=45)
    r.shot("d_magma", .5, 3, punch=.05, flash=0); r.text(0, 2.9, L("WELCHER MECH BIST DU?", "WHICH MECH ARE YOU?"), y=LOW, size=120, fill=WHITE)
    order = [7, 4, 5, 3, 9, 0, 10, 6, 1, 8, 2]
    r.play(Show([(skin(SKINS[i][0]), SKINS[i][1], BIG) for i in order], 10, P(.46, .45)), 18)
    r.text(3, 9.8, L("MACH JETZT EINEN", "TAKE A"), y=P(300, 90), size=110, fill=WHITE); r.text(3.4, 9.8, "SCREENSHOT!", y=P(440, 210), size=165)
    r.text(10.4, 17.8, L("ZEIG IHN IN DEN KOMMENTAREN.", "SHOW IT IN THE COMMENTS."), y=P(1560, 960), size=95, fill=WHITE)
    r.live_end(7, "d_neon", .3)
    return r

def boom():
    r = Reel(name("2D_5_teaser_explosionen", "2D_5_teaser_explosions"), "battle", ["build", "drop", "drop", "drop", "drop", "drop", "break", "break"], .50, seed=46)
    for k, i in enumerate((4, 0, 5, 1, 3)): r.shot(WORLDS[i][0], .15, 4 * (k + 1), punch=.18, flash=.6, shake=16, gain=1.35); r.sound("boom", r.at(4 * k), .6)
    r.text(.2, 3.8, L("10 SEKUNDEN", "10 SECONDS"), y=TOP + P(30, 0), size=160, fill=WHITE); r.text(1, 3.8, L("NUR EXPLOSIONEN.", "OF EXPLOSIONS."), y=TOP + P(190, 150), size=145)
    r.text(16.2, 19.8, L("NOCHMAL?", "AGAIN?"), y=LOW, size=210, fill=RED)
    r.live_end(7, "d_frost", .1)
    return r

def towers():
    r = Reel(name("2D_6_teaser_tower_defense", "2D_6_teaser_tower_defense"), "battle", ["build", "drop", "drop", "drop", "drop", "break", "break"], .60, seed=47)
    r.shot("td_start", 1.2, 4, punch=0, flash=0, focus=(.42, .37, 1.7)); r.text(.2, 3.8, L("ZWEI TÜRME.", "TWO TOWERS."), y=LOW, size=170, fill=WHITE)
    r.shot("td_frost", 2.0, 9, punch=.12, flash=.6, focus=(.70, .36, 1.9), gain=1.1); r.text(4, 8.8, L("KEINE CHANCE FÜR DIE.", "THEY STAND NO CHANCE."), y=LOW, size=120, fill=BLUE)
    r.shot("td_harbor", 4.6, 14, punch=.12, flash=.6, focus=(.52, .36, 1.9), gain=1.1); r.text(9, 13.8, L("15 WELLEN.", "15 WAVES."), y=LOW, size=190, fill=RED)
    r.shot("td_neon", 2.4, 18, punch=.12, flash=.6, focus=(.6, .37, 1.7), gain=1.1); r.text(14, 17.8, L("HÄLTST DU DURCH?", "CAN YOU HOLD?"), y=LOW, size=145)
    r.live_end(7, "d_reactor", .1)
    return r
KILL_MAGMA = 3.8   # second of the boss kill in d_magma_end (its log says it)

def covers():
    """Cover pictures 2D 1 to 6: one large picture of the game and two or three words, inside the middle square."""
    import covers as cv
    def card(path, colour, size=900): f = rays(tuple(int(v * .7) for v in colour), W / 2, 830, .2); put(f, game_art(path, size, colour), W / 2, 830); return f
    def small_and_big(): f = rays((105, 56, 178), W / 2, 830, .2); put(f, game_art("art/wave01/player/player_mk4.webp", 860, (150, 80, 255)), 660, 760); put(f, game_art("art/wave01/player/player_mk1.webp", 330, (70, 160, 200)), 210, 960); return f
    def blast(): f = cv.still("d_magma", .47); return vivid(cv2.resize(f[720:1787, 220:820], (W, H), interpolation=cv2.INTER_CUBIC))
    v = Versus(20, *FOES["frost"][:2])
    for n, f, one, two, fill in (
            (1, card(skin("original"), (255, 150, 30)), L("DER", "THE"), "TRAILER", GOLD), (2, small_and_big(), L("WERDE", "BECOME A"), L("RIESIG!", "GIANT!"), BLUE),
            (3, v.draw(14, 40)[0], L("WER", "WHO"), L("GEWINNT?", "WINS?"), RED), (4, card(skin("shadow"), (230, 40, 70)), L("WELCHER MECH", "WHICH MECH"), L("BIST DU?", "ARE YOU?"), GOLD),
            (5, blast(), L("NUR", "ONLY"), L("EXPLOSIONEN", "EXPLOSIONS"), GOLD), (6, card("art/wave01/bosses/boss_colossus.webp", (60, 130, 255)), "TOWER", "DEFENSE", BLUE)):
        yy = np.mgrid[0:H, 0:W][0].astype(np.float32); f = (f * (1 - .62 * np.clip((yy - 1040) / 380, 0, 1))[..., None]).astype(np.uint8)
        put(f, word(one, 130, WHITE, -4), W / 2, 1210); put(f, word(two, 190 if len(two) < 10 else 140, fill, -4), W / 2, 1375); cv.logo(f, 1590, .36); cv.save(f"2D_{n}", f)
