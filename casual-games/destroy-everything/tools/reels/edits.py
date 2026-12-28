"""The seven reels. Times of the shots are seconds in the recording, all other numbers are beats."""
from kit import *
Q = SRC / "audio/sfx"
SFX.update({"sign": Q / "signal.wav", "win": Q / "victory.wav", "alarm": Q / "boss_alarm.wav", "down": Q / "boss_down.wav", "evolve": Q / "evolve.wav", "click": Q / "click.wav"})

def grow():
    """1: one take, ten seconds from tiny to giant. The counter is the time of the run."""
    r = Reel(L("1_teaser_klein_wird_riesig", "1_teaser_tiny_to_giant"), "battle", ["build", "fill", "drop", "drop", "fill", "drop", "drop", "break"], .60)
    b = r.beat / FPS
    r.shot("grow", 0.0, 14, punch=0, flash=0)
    r.shot("grow", 14 * b, 17, punch=0, flash=0, speed=2, gain=.7)
    r.shot("grow", 20 * b, 22, punch=0, flash=0)
    r.text(0, 4.8, L("SEKUNDE 1", "SECOND 1"), y=380, size=170, fill=WHITE)
    r.text(5.4, 11.6, L("SEKUNDE 3", "SECOND 3"), y=380, size=170, fill=BLUE)
    r.text(12.8, 16.8, L("SEKUNDE 6", "SECOND 6"), y=380, size=170, fill=PURPLE)
    r.text(18.3, 22, L("SEKUNDE 10", "SECOND 10"), y=380, size=190)
    r.end(9)
    return r

def skins():
    """5: the same moment of the same run, five times with another skin."""
    r = Reel(L("5_welcher_skin", "5_which_skin"), "battle", ["build", "drop", "drop", "fill", "drop", "drop", "drop", "break"], .66)
    order = [("s_orig", "1  ORIGINAL"), ("s_frost", "2  FROST"), ("s_shadow", L("3  SCHATTEN", "3  SHADOW")), ("s_gold", "4  GOLD"), ("s_emerald", L("5  SMARAGD", "5  EMERALD"))]
    for k, (clip, name) in enumerate(order):
        r.shot(clip, r.n / FPS, (k + 1) * 3, punch=.12, flash=.8)
        r.plate(k * 3, (k + 1) * 3, name, 1318, size=92)
    for k, i in enumerate((1, 3, 2, 4)): r.shot(order[i][0], r.n / FPS, 16 + k, punch=.16, flash=.8)
    r.text(0, 7.4, L("WELCHER SKIN", "WHICH SKIN"), y=985, size=140, fill=WHITE); r.text(1, 7.4, L("BIST DU?", "ARE YOU?"), y=1135, size=190)
    r.text(7.6, 14.9, L("GLEICHER KAMPF.", "SAME FIGHT."), y=1000, size=130, fill=WHITE); r.text(9, 14.9, L("ANDERER LOOK.", "NEW LOOK."), y=1135, size=140)
    import covers
    r.card(covers.c5(plain=True), 30)
    r.text(20.5, 30, L("SCHREIB DEINE NUMMER!", "COMMENT YOUR NUMBER!"), y=1440, size=92, fill=WHITE, tilt=0)
    return r

def run():
    """4: a whole run from the first bite to the boss, the middle at four times the speed."""
    r = Reel(L("4_gameplay_ein_lauf", "4_gameplay_full_run"), "battle", ["build", "build", "build", "fill"] + ["drop"] * 4 + ["break", "fill"] + ["drop"] * 4 + ["break", "fill"] + ["drop"] * 6 + ["break", "drop", "drop"], .50)
    r.frames("full", 0.0, 525, gain=1.1)
    r.frames("full", 17.5, 270, gain=.4, speed=4)
    r.frames("full", 53.5, 444, gain=1.1)
    r.textf(0, 52, L("EIN GANZER", "ONE FULL"), y=600, size=150, fill=WHITE); r.textf(12, 52, L("LAUF!", "RUN!"), y=750, size=210)
    r.texts.append(Plate(525, 795, L("4x SCHNELLER", "4x SPEED"), 560, size=70))
    r.end(8)
    return r

def boss():
    """2: the magma titan in eleven seconds."""
    r = Reel("2_teaser_boss", "boss", ["build", "drop", "drop", "drop", "drop", "break"], .62)
    k = KILL["b_magma"]
    r.shot("b_magma", .95, 5, punch=.0, flash=0)
    r.shot("b_magma", 6.0, 8, punch=.16, shake=14); r.shot("b_magma", 11.0, 11, punch=.16, shake=14)
    r.shot("b_magma", k - 5 * r.beat / FPS, 18, punch=.14, shake=14)
    r.text(0, 4.8, L("SCHAFFST DU IHN?", "CAN YOU BEAT IT?"), y=1310, size=128, fill=WHITE)
    r.text(5, 7.9, L("DREI PHASEN.", "THREE PHASES."), y=1310, size=165, fill=RED)
    r.text(8, 10.9, L("EIN MECH.", "ONE MECH."), y=1310, size=190, fill=WHITE)
    r.text(16.3, 18, L("BESIEGT!", "DEFEATED!"), y=1310, size=210)
    r.end(9)
    return r

def bosses():
    """6: three bosses in a row, each with its entrance and its end."""
    r = Reel(L("6_gameplay_drei_bosse", "6_gameplay_three_bosses"), "boss", ["build", "drop", "drop", "drop", "break", "drop", "drop", "drop", "break", "drop", "drop", "drop", "drop", "drop", "drop", "break", "break"], .52)
    for num, (clip, name, mid) in enumerate((("b_scrap", L("EISENKOLOSS", "IRON COLOSSUS"), 6.0), ("b_reactor", L("REAKTORWÄCHTER", "REACTOR SENTINEL"), 9.4), ("b_frost", L("FROSTWÄCHTER", "FROST WARDEN"), 6.4))):
        a = r.n; k = KILL[clip]; low = 760 if num == 1 else 0  # the second boss stands at the top
        r.frames(clip, .4 if clip != "b_reactor" else 0, 100, gain=1.05, flash=.8 if num else 0, punch=.12 if num else 0, grade=True)
        r.frames(clip, mid, 62, gain=1.0, flash=.4, punch=.12, grade=True)
        r.frames(clip, k - 3.0, 90 + 26, gain=1.1, flash=.4, punch=.12, grade=True)
        r.textf(a + 6, a + 74, f"BOSS {num + 1}", y=330 + low, size=110, fill=WHITE)
        r.textf(a + 16, a + 74, name, y=462 + low, size=150 if len(name) < 13 else 128, fill=RED)
        r.textf(a + 162 + 92, r.n, L(f"{num + 1} VON 3", f"{num + 1} OF 3"), y=400 + low, size=190)
    r.end(8)
    return r

def defense():
    """7: tower defense, from the first tower to the boss that almost gets through."""
    r = Reel("7_gameplay_tower_defense", "battle", ["build", "build", "build", "fill"] + ["drop"] * 3 + ["fill"] + ["drop"] * 4 + ["break", "break", "fill"] + ["drop"] * 3 + ["break", "drop", "drop"], .55)
    r.frames("td1", 0.6, 225, gain=1.1)
    r.frames("td2", 0.0, 169, gain=1.0, flash=.4)
    r.frames("td4", 1.4, 90, gain=1.1, flash=.4)
    r.frames("td4", 7.7, 130, gain=1.0, flash=.4)
    boss = r.n
    r.frames("td4", 31.0, 134, gain=.4, flash=.4, speed=4)
    slow = r.n
    r.frames("td4", 49.0, 222, gain=1.1)
    r.textf(6, 70, "TOWER DEFENSE?", y=880, size=130, fill=WHITE); r.textf(24, 70, L("KLAR!", "YOU BET!"), y=1030, size=190)
    r.texts.append(Plate(232, 300, L("WELLE 9", "WAVE 9"), 560, size=96))
    r.texts.append(Plate(boss, slow, L("4x SCHNELLER", "4x SPEED"), 560, size=70))
    r.textf(slow + 24, slow + 118, L("REICHT DAS NOCH?", "WILL IT HOLD?"), y=560, size=124, fill=RED)
    r.end(8)
    return r

def trailer():
    """3: everything in half a minute."""
    r = Reel("3_trailer", "battle", ["build", "build", "build", "fill"] + ["drop"] * 8 + ["break", "fill"] + ["drop"] * 3 + ["break", "break"], .64)
    b = r.beat / FPS
    r.shot("grow", 0.0, 4, punch=0, flash=0); r.text(.3, 3.9, L("DU FÄNGST KLEIN AN.", "YOU START SMALL."), y=1190, size=112, fill=WHITE)
    r.shot("grow", 1.9, 8, punch=.05, flash=.3); r.text(4, 5.9, L("FRISS.", "EAT."), y=1190, size=190, fill=BLUE); r.text(6, 7.9, L("WACHSE.", "GROW."), y=1190, size=190, fill=PURPLE)
    r.shot("grow", 6.0, 12, punch=.05, flash=.3); r.text(8, 11.9, L("WERDE RIESIG.", "GO GIANT."), y=1190, size=150)
    r.shot("grow", 9.6, 16, punch=.08, flash=.4)
    r.shot("chain", CHAIN, 24, punch=.18, flash=.9, shake=18); r.text(16, 19.8, L("ZERSTÖRE ALLES!", "DESTROY EVERYTHING!"), y=1190, size=138)
    r.text(24, 35.8, L("6 WELTEN", "6 WORLDS"), y=350, size=200)
    for k, (clip, start, name) in enumerate((("w_reactor", .9, L("REAKTOR", "REACTOR")), ("w_harbor", 1.0, L("HAFEN", "HARBOR")), ("w_frost", 4.3, L("FROSTWERK", "FROST FOUNDRY")), ("w_magma", .0, L("MAGMASCHMIEDE", "MAGMA FORGE")), ("w_neon", 1.8, L("NEON-STADT", "NEON CITY")), ("grow", 4.2, L("SCHROTTPLATZ", "SCRAPYARD")))):
        r.shot(clip, start, 26 + 2 * k, punch=.14, flash=.6, shake=8); r.plate(24 + 2 * k, 26 + 2 * k, name, 1290, size=84)
    r.text(36, 37.9, L("6 BOSSE", "6 BOSSES"), y=380, size=200, fill=RED); r.text(38, 47.8, L("6 BOSSE", "6 BOSSES"), y=1330, size=200, fill=RED)
    for k, (clip, start, name) in enumerate((("b_scrap", 2.2, L("EISENKOLOSS", "IRON COLOSSUS")), ("b_frost", 1.9, L("FROSTWÄCHTER", "FROST WARDEN")), ("b_harbor", 2.0, L("HAFENLEVIATHAN", "HARBOR LEVIATHAN")), ("b_reactor", 3.6, L("REAKTORWÄCHTER", "REACTOR SENTINEL")), ("b_neon", 1.7, L("GLITCH-TYRANN", "GLITCH TYRANT")), ("b_magma", 6.0, L("MAGMATITAN", "MAGMA TITAN")))):
        r.shot(clip, start, 38 + 2 * k, punch=.16, flash=.6, shake=12); r.plate(36 + 2 * k, 38 + 2 * k, name, 1490 if k else 540, size=72)
    r.shot("td2", 1.0, 52, punch=.08, flash=.6); r.text(48, 51.8, "TOWER DEFENSE", y=1130, size=142, fill=WHITE)
    r.shot("dungeon", 1.2, 54, punch=.12, flash=.6); r.text(52, 53.8, "DUNGEONS", y=1330, size=180, fill=PURPLE)
    r.shot("weekly", WEEKLY, 56, punch=.12, flash=.6); r.text(54, 55.8, L("WOCHENBOSS", "WEEKLY BOSS"), y=1330, size=160, fill=RED)
    for k, clip in enumerate(("s_frost", "s_shadow", "s_gold", "s_emerald")): r.shot(clip, 1.9 + k * b, 57 + k, punch=.12, flash=.6)
    r.text(56, 59.8, L("VIELE SKINS", "LOTS OF SKINS"), y=1290, size=160, fill=BLUE)
    r.shot("b_magma", KILL["b_magma"] - 3 * b, 64, punch=.14, flash=.6, shake=16); r.text(60, 63.9, L("WIE GROSS WIRST DU?", "HOW BIG WILL YOU GET?"), y=1190, size=112, fill=WHITE)
    r.end(12)
    return r

def arena():
    """8: the 3D arena with all displays, from the city to the boss."""
    r = Reel(L("8_gameplay_3d_arena", "8_gameplay_3d_arena"), "boss", ["build", "drop", "drop", "drop", "drop", "drop", "drop", "drop", "drop", "break"], .5)
    r.frames("a2", .6, 150, gain=1.0); r.frames("a1", .3, 75, gain=1.0, flash=.5)
    boss = r.n
    r.frames("a3", 3.0, 268, gain=1.0, flash=.6)
    r.textf(4, 72, L("GLEICHER MECH.", "SAME MECH."), y=690, size=130, fill=WHITE); r.textf(20, 72, L("JETZT IN 3D!", "NOW IN 3D!"), y=830, size=170)
    r.textf(boss + 8, boss + 66, L("DER BOSS AUCH.", "SO IS THE BOSS."), y=690, size=130, fill=RED)
    r.end(9)
    return r

def wide():
    """The trailer in 1920x1080: the same recordings, their middle in full size."""
    r = Reel(L("trailer_quer", "trailer_wide"), "battle", ["build", "build", "fill"] + ["drop"] * 8 + ["break", "fill"] + ["drop"] * 3 + ["break", "break"], .64)
    b = r.beat / FPS; y = 900
    r.shot("grow", 0.0, 6, punch=0, flash=0); r.text(.3, 5.9, L("DU FÄNGST KLEIN AN.", "YOU START SMALL."), y=y, size=112, fill=WHITE)
    r.shot("grow", 6.0, 12, punch=.05, flash=.3); r.text(6, 11.9, L("WERDE RIESIG.", "GO GIANT."), y=y, size=150)
    r.shot("chain", CHAIN, 20, punch=.18, flash=.9, shake=18); r.text(12, 19.8, L("ZERSTÖRE ALLES!", "DESTROY EVERYTHING!"), y=y, size=130)
    r.text(20, 31.8, L("6 WELTEN", "6 WORLDS"), y=540, x=212, size=150, max_width=370)
    for k, (clip, start, name) in enumerate((("w_reactor", .9, L("REAKTOR", "REACTOR")), ("w_harbor", 1.0, L("HAFEN", "HARBOR")), ("w_frost", 4.3, L("FROSTWERK", "FROST FOUNDRY")), ("w_magma", .0, L("MAGMASCHMIEDE", "MAGMA FORGE")), ("w_neon", 1.8, L("NEON-STADT", "NEON CITY")), ("grow", 4.2, L("SCHROTTPLATZ", "SCRAPYARD")))):
        r.shot(clip, start, 22 + 2 * k, punch=.14, flash=.6, shake=8, top=300); r.plate(20 + 2 * k, 22 + 2 * k, name, 960, size=76)
    r.text(32, 43.8, L("6 BOSSE", "6 BOSSES"), y=540, x=212, size=150, max_width=370, fill=RED)
    for k, (clip, start, name) in enumerate((("b_scrap", 2.2, L("EISENKOLOSS", "IRON COLOSSUS")), ("b_frost", 1.9, L("FROSTWÄCHTER", "FROST WARDEN")), ("b_harbor", 2.0, L("HAFENLEVIATHAN", "HARBOR LEVIATHAN")), ("b_reactor", 3.6, L("REAKTORWÄCHTER", "REACTOR SENTINEL")), ("b_neon", 1.7, L("GLITCH-TYRANN", "GLITCH TYRANT")), ("b_magma", 6.0, L("MAGMATITAN", "MAGMA TITAN")))):
        r.shot(clip, start, 34 + 2 * k, punch=.16, flash=.6, shake=12, top=(380, 360, 210, 330, 90, 400)[k]); r.plate(32 + 2 * k, 34 + 2 * k, name, 960, size=76)
    r.shot("td2", 1.0, 48, punch=.08, flash=.6); r.text(44, 47.8, "TOWER DEFENSE", y=y, size=142, fill=WHITE)
    r.shot("dungeon", 1.2, 51, punch=.12, flash=.6, top=300); r.text(48, 50.8, "DUNGEONS", y=y, size=170, fill=PURPLE)
    r.shot("weekly", WEEKLY, 54, punch=.12, flash=.6, top=260); r.text(51, 53.8, L("WOCHENBOSS", "WEEKLY BOSS"), y=y, size=160, fill=RED)
    for k, clip in enumerate(("s_frost", "s_shadow", "s_gold", "s_emerald")): r.shot(clip, 1.9 + k * b, 55 + k, punch=.12, flash=.6, top=210)
    r.text(54, 57.8, L("VIELE SKINS", "LOTS OF SKINS"), y=y, size=160, fill=BLUE)
    r.shot("b_magma", KILL["b_magma"] - 3 * b, 62, punch=.14, flash=.6, shake=16, top=150); r.text(58, 61.9, L("WIE GROSS WIRST DU?", "HOW BIG WILL YOU GET?"), y=y, size=112, fill=WHITE)
    r.end(11, cta=L("GRATIS. OHNE WERBUNG.", "FREE. NO ADS."), line=L("Keine Käufe. Ohne Konto spielbar.", "No purchases. No account needed."))
    return r

KILL = {"b_scrap": 15.03, "b_reactor": 18.57, "b_frost": 11.73, "b_magma": 23.6}
CHAIN, WEEKLY = 0.0, 1.6
