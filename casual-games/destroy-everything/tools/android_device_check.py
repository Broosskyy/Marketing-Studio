#!/usr/bin/env python3
"""Runs the real APK on a connected Android device or emulator and checks what only Android can show.

    python3 tools/android_device_check.py game.apk [picture folder] [--log-pictures]

Start, playing, the back key, leaving and returning, the save after the system ended the app,
no crash and no script error. --log-pictures prints small pictures into the log (CI).
Needs a debug APK, because the save is read with "run-as", and Pillow.
"""
import base64, io, json, os, re, subprocess, sys, time
from PIL import Image

APP = "com.broosskyy.destroyeverything"
args = [a for a in sys.argv[1:] if not a.startswith("--")]
apk, folder = args[0], args[1] if len(args) > 1 else "device-pictures"
os.makedirs(folder, exist_ok=True)
good, bad = 0, 0


def adb(*command, binary=False, limit=60):
    done = subprocess.run(["adb", *command], capture_output=True, timeout=limit)
    return done.stdout if binary else (done.stdout + done.stderr).decode("utf-8", "replace")


def shell(command, **more):
    return adb("shell", command, **more)


def check(ok, text):
    global good, bad
    print(("PASS: " if ok else "FAIL: ") + text, flush=True)
    if ok: good += 1
    else: bad += 1
    return ok


def picture(name):
    # Android 7 sometimes hands over a damaged picture: take it again.
    for attempt in range(4):
        raw = adb("exec-out", "screencap", "-p", binary=True)
        try: whole = Image.open(io.BytesIO(raw)).convert("RGB"); break
        except (OSError, SyntaxError):
            if attempt == 3: raise
            time.sleep(1)
    if name is None: return whole
    path = os.path.join(folder, name + ".png")
    with open(path, "wb") as f: f.write(raw)
    if "--log-pictures" in sys.argv:
        small = Image.open(io.BytesIO(raw)).convert("RGB")
        small.thumbnail((480, 860))
        out = io.BytesIO(); small.save(out, "JPEG", quality=62)
        print("PICTURE %s %s" % (name, base64.b64encode(out.getvalue()).decode()), flush=True)
    return Image.open(io.BytesIO(raw)).convert("RGB")


def blue_button(image, top, bottom, left=0.4):
    """Finds the blue button of the header: (x, y, upper edge), all as a share of the screen."""
    w, h = image.size
    hits = [(x, y) for y in range(int(h * top), int(h * bottom), 4) for x in range(int(w * left), w, 4)
            if (lambda c: c[2] > 225 and 40 < c[0] < 95 and 130 < c[1] < 185)(image.getpixel((x, y)))]
    if len(hits) < 30: return None
    xs, ys = sorted(p[0] for p in hits), sorted(p[1] for p in hits)
    return xs[len(xs) // 2] / w, ys[len(ys) // 2] / h, ys[len(ys) // 50] / h


def wide_button(image, top, bottom):
    """Middle of the first wide blue button between two heights. Looks left of the centre: switches and sliders end further right."""
    w, h = image.size
    rows = [y for y in range(int(h * top), int(h * bottom), 3) if sum(1 for x in range(int(w * 0.08), int(w * 0.24), 4)
            if (lambda c: c[2] > 225 and 40 < c[0] < 95 and 130 < c[1] < 185)(image.getpixel((x, y)))) > 0.85 * (w * 0.16 / 4)]
    if len(rows) < 6: return None
    end = rows[0]
    for y in rows:
        if y - end > 12: break
        end = y
    return (rows[0] + end) / 2 / h


def lowest_tag(image):
    """Height of the lowest yellow tag NEW at the right edge of the menu. Where the buttons lie depends on the shape of the screen."""
    w, h = image.size; found = None; run = 0
    for y in range(int(h * 0.4), int(h * 0.97)):
        line = [image.getpixel((int(w * (0.858 + 0.012 * i)), y)) for i in range(7)]
        if sum(1 for c in line if c[0] > 200 and 150 < c[1] < 225 and c[2] < 140) >= 4: run += 1
        else: run = 0
        if run * 100 > h * 0.5: found = y / h
    return found


def running(): return shell("pidof " + APP).strip()


def in_front():
    text = shell("dumpsys activity activities")
    return any(APP in line for line in text.splitlines() if re.search(r"(topResumedActivity|mResumedActivity|ResumedActivity:)", line))


def wait(test, seconds, step=0.5):
    end = time.time() + seconds
    while time.time() < end:
        if test(): return True
        time.sleep(step)
    return False


def save():
    text = shell("run-as %s cat files/progress.json" % APP)
    try: return json.loads(text)
    except ValueError:
        # Say whether the game wrote nothing or whether this check could not look.
        print("note: no save read: %s | files: %s" % (" ".join(text[:160].split()), " ".join(shell("run-as %s ls -la files" % APP)[:500].split())), flush=True)
        return {}


def tap(x, y, rest=1.2):
    """x and y as a share of the screen."""
    shell("input tap %d %d" % (x * width, y * height)); time.sleep(rest)


def drag(x1, y1, x2, y2, ms): shell("input swipe %d %d %d %d %d" % (x1 * width, y1 * height, x2 * width, y2 * height, ms))


def start():
    text = shell("am start -W -n $(cmd package resolve-activity --brief %s | tail -1)" % APP)
    if "Error" in text or "Status" not in text:
        text += shell("monkey -p %s -c android.intent.category.LAUNCHER 1" % APP)
    return text


def why_gone(word):
    """Android's own reason for the end of the game's process, and what the log says about that moment."""
    text = shell("dumpsys activity exit-info " + APP)      # Android 11 and newer
    for line in [l.strip() for l in text.splitlines() if re.search(r"timestamp=|reason=|description=", l)][:24]: print("%s exit %s" % (word, line[:220]))
    for line in [l for l in adb("logcat", "-b", "events", "-d", limit=60).splitlines() if APP in l and re.search(r"am_|wm_", l)][-40:]: print("%s event %s" % (word, line[6:226]))
    for line in [l for l in adb("logcat", "-d", limit=60).splitlines() if (APP in l and re.search(r"Activity|Process|Package|Overlay", l)) or re.search(r" (Godot|GodotActivity|DEBUG|libc|lowmemorykiller|OverlayManager|ActivityThread) *:", l)][-60:]: print("%s log %s" % (word, line[6:246]))
    print("%s settings before: %s\n%s settings now:    %s" % (word, known[1], word, configuration()))


def configuration(): return (shell("am get-config").splitlines() or [""])[0].strip()


known, ended = ["", ""], []


def same(where, expected=False):
    """Notices when Android has ended the game and started it anew without anybody asking for it."""
    own = running()
    if known[0] and own != known[0] and not expected:
        ended.append(where); print("note: Android ended the game by itself: %s, process %s, now %s" % (where, known[0], own or "none")); why_gone("ENDED")
    known[0], known[1] = own, configuration()
    clear_messages()


foreign = []


def clear_messages():
    """Another app of the test device can crash, and Android then puts "Messenger has stopped" on top of the game
    (run 51687726263). A message about the game itself stays: that would be a real fault."""
    hit = re.search(r"mCurrentFocus=.*Application (?:Error|Not Responding): ([\w.]+)", shell("dumpsys window windows"))
    if hit and hit.group(1) != APP:
        foreign.append(hit.group(1)); print("note: message about another app closed: " + hit.group(1))
        shell("am broadcast -a android.intent.action.CLOSE_SYSTEM_DIALOGS; am force-stop " + hit.group(1)); time.sleep(1.5)


def header(seconds=75):
    """Waits for the World Eater header. A device that just booted may put its own start screen on top once."""
    end, again = time.time() + seconds, 0
    while True:
        if not running():
            time.sleep(2)
            if not running(): return picture(None), None
        clear_messages()
        image = picture(None); found = blue_button(image, 0.0, 0.2)
        if found or time.time() > end: return image, found
        if running() and not in_front() and again < 2: again += 1; print("note: started again, another screen was on top"); start()
        time.sleep(2)


def explain(word, turn, clock):
    """Everything about the moment in which the picture stayed away."""
    own = running()
    front = in_front()
    print("%s %d: %s, running %s, in front %s" % (word, turn, "stayed black" if front else "the game is not on top", own, front))
    for line in shell("dumpsys SurfaceFlinger --list | grep -i destroyeverything").splitlines()[:8]: print("%s layer %s" % (word, line))
    for line in [l.strip() for l in shell("dumpsys activity activities").splitlines() if re.search(r"ResumedActivity|mVisible|state=", l) and (APP in l or "state=" in l)][:8]: print("%s activity %s" % (word, line[:200]))
    lines = adb("logcat", "-d", "-T", clock, limit=60).splitlines()
    for line in [l for l in lines if re.search(r"^\S+ \S+ +%s " % own, l) or re.search(r"ActivityTaskManager|WindowManager:|SurfaceFlinger", l) and "destroyeverything" in l][:150]: print("%s %s" % (word, line[6:236]))


def guard_log(): return adb("logcat", "-d", limit=60).count("Picture guard: nothing was drawn")


def break_surface():
    """Sets mSurfaceIsBad in the engine's drawing thread, exactly what a failed eglSwapBuffers leaves behind."""
    adb("forward", "tcp:8790", "jdwp:" + running())
    jdb = subprocess.Popen(["jdb", "-attach", "localhost:8790"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    os.set_blocking(jdb.stdout.fileno(), False)

    def say(command, rest=2.0):
        jdb.stdin.write((command + "\n").encode()); jdb.stdin.flush(); time.sleep(rest)
        answer = (jdb.stdout.read() or b"").decode("utf-8", "replace")
        print("JDB %s -> %s" % (command, answer.replace("\n", " | ")[-700:])); return answer

    ok = False
    try:
        time.sleep(4); thread = re.search(r"GLSurfaceView\$GLThread\)(\S+)", say("threads", 4))
        if thread:
            thread = thread.group(1)
            say("suspend " + thread); say("thread " + thread); stack = say("where", 3)
            depth = re.search(r"\[(\d+)\] \S*GLThread\.guardedRun", stack)
            if depth:
                if int(depth.group(1)) > 1: say("up %d" % (int(depth.group(1)) - 1))
                ok = "= true" in say("set this.mSurfaceIsBad = true")
            say("resume " + thread)
        say("quit", 1)
    except OSError as fault: print("note: debugger: %s" % fault)
    jdb.kill(); adb("forward", "--remove-all")
    if not ok: print("note: the fault could not be set from outside, only the quick returns were tested")
    return ok


def app_trouble(lines):
    """Crashes and script errors of the game. Other apps of the test device crash now and then too; they do not count."""
    found = []
    for i, line in enumerate(lines):
        if re.search(r"SCRIPT ERROR|USER ERROR|ANR in " + re.escape(APP) + r"|Fatal signal .*\(\S*everything\)|godot.*E .*ERROR", line): found.append(line)
        elif "FATAL EXCEPTION" in line and any("Process: " + APP in l for l in lines[i + 1:i + 12]): found.append(line)
    return found


def settled(quiet=10, seconds=90):
    """A device that just booted still changes its display settings, and Android restarts every app then.
    Waits until they stay the same for a while."""
    end, last, since = time.time() + seconds, None, time.time()
    while time.time() < end:
        now = [configuration()] + re.findall(r"DisplayCutout\{insets=Rect\([^)]*\)", shell("dumpsys window displays"))[:1]
        if now != last: last, since = now, time.time()
        elif time.time() - since >= quiet: return True
        time.sleep(1)
    return False


size = re.findall(r"(\d+)x(\d+)", shell("wm size"))[-1]
width, height = int(size[0]), int(size[1])
release = shell("getprop ro.build.version.release").strip()
print("Device: Android %s (API %s), %dx%d, page size %s" % (release, shell("getprop ro.build.version.sdk").strip(), width, height, shell("getconf PAGE_SIZE").strip()))
shell("settings put global window_animation_scale 0; settings put global transition_animation_scale 0; settings put secure immersive_mode_confirmations confirmed")
adb("uninstall", APP)
check("Success" in adb("install", "-g", apk, limit=300), "installs")
print("Device settled: %s, %s" % (settled(), configuration()))
api = int(shell("getprop ro.build.version.sdk"))
adb("logcat", "-c")
# Android 7: another app is made to crash on purpose, so that closing its message is tested every time.
other = re.search(r"package:(\S*messaging\S*)", shell("pm list packages messaging")) if api < 26 else None
if other:
    shell("monkey -p %s -c android.intent.category.LAUNCHER 1" % other.group(1)); time.sleep(4)
    print("Crash of another app on purpose: %s %s" % (other.group(1), shell("su 0 kill -11 $(pidof %s)" % other.group(1)).strip()))
print(start().strip()[-400:])
check(wait(running, 20), "starts"); same("start")
time.sleep(4); picture("01_loading")
first, menu = header(); picture("02_first_screen")
if not check(bool(running()) and in_front() and menu is not None, "first screen is reached"):
    same("first start")
    # The rest is about other things and should still say something.
    print("note: started a second time after the failed first start"); start(); first, menu = header(); picture("02_second_try"); same("second start", True)
cutout = re.search(r"DisplayCutout\{insets=Rect\(\d+, (\d+) -", shell("dumpsys window displays"))
cutout = int(cutout.group(1)) if cutout else 0
print("Cutout: %d px, menu button: %s" % (cutout, menu))
if other: print("Messages about other apps closed: %d" % len(foreign))
check(menu is not None and menu[2] * first.size[1] >= cutout, "the header stays below the camera cutout")
# First start opens World Eater; the green button at the bottom starts the run.
tap(0.5, 0.958, 3.0); picture("03_run")
drag(0.5, 0.6, 0.8, 0.45, 2500); drag(0.5, 0.6, 0.2, 0.5, 2500); picture("04_run_later"); same("run")
shell("input keyevent 4"); time.sleep(1.5); picture("05_back_in_run")
check(bool(running()) and in_front(), "back key during a run does not close the game")
shell("input keyevent 3"); time.sleep(3)
check(bool(save()), "leaving the game writes the save")
# Leave and return several times: a picture that stays black once in a while is a real fault too.
times = []
for turn in range(5):
    if turn: shell("input keyevent 3"); time.sleep(2.5)
    clock = shell("date '+%m-%d %H:%M:%S.000'").strip()
    start(); since = time.time(); shown = False
    while not shown and time.time() - since < 25:
        time.sleep(0.7); shown = len(picture(None).resize((40, 80)).getcolors(3200)) > 200
    times.append(time.time() - since if shown else -1.0)
    if not shown or turn == 4: picture("06_returned_%d" % turn)
    if not shown: explain("RETURN", turn, clock)
    same("return %d" % turn)
check(bool(running()) and in_front() and min(times) >= 0, "returning works 5 times, picture is back after %s s" % ", ".join("%.0f" % t for t in times))
# Very quick returns: the moment in which Android may already have taken the drawing surface away.
# Home and start come almost together. Android may carry them out the other way round and leave its own home
# screen on top (run 51662736443). That is no black picture: a player taps the icon once more, and so does this.
times, overtaken = [], []
for turn in range(12):
    clock = shell("date '+%m-%d %H:%M:%S.000'").strip()
    shell("input keyevent 3"); time.sleep(0.15 * (turn % 6))
    start(); since = time.time(); shown = False
    while not shown and time.time() - since < 25:
        time.sleep(0.5); ahead = in_front(); shown = ahead and len(picture(None).resize((40, 80)).getcolors(3200)) > 200
        if not ahead and turn not in overtaken and time.time() - since > 6:
            overtaken.append(turn); print("note: Android's home screen stayed on top after quick return %d, started again" % turn); start(); since = time.time()
    times.append(time.time() - since if shown else -1.0)
    if not shown: picture("06_quick_%d" % turn); explain("QUICK", turn, clock)
    same("quick return %d" % turn)
helped = guard_log()
check(bool(running()) and min(times) >= 0 and len(overtaken) <= 3, "12 quick returns, picture is back after %s s, the picture guard helped %d times, home screen on top %d times" % (", ".join("%.0f" % t for t in times), helped, len(overtaken)))
# The same fault on purpose: from outside, with Java's debugger, the drawing thread is told that its surface is bad.
if break_surface():
    came = wait(lambda: guard_log() > helped, 20, 1.0); time.sleep(3)
    back = in_front() and len(picture("06_surface_repaired").resize((40, 80)).getcolors(3200)) > 200
    # The picture may stand still (a choice is open), so the frames count: the game reports them when it is left.
    shell("input keyevent 3"); time.sleep(3)
    log = adb("logcat", "-d", limit=60)
    lost = re.findall(r"new surface requested \(\d+\) at frame (\d+)", log); last = re.findall(r"Device event \d+ at \d+ ms, frame (\d+)", log)
    drawn = int(last[-1]) - int(lost[-1]) if lost and last else 0
    check(came and back and drawn > 15, "a lost drawing surface is replaced and the game goes on (%d frames after it)" % drawn)
    start(); time.sleep(3)
before = save()
shell("input keyevent 3"); time.sleep(2); shell("am kill " + APP); time.sleep(2)
if running(): shell("am force-stop " + APP)
start(); time.sleep(3); menu = header()[1]; picture("07_started_again")
after = save()
check(bool(before) and all(before.get(k) == after.get(k) for k in ("coins", "eater_best", "language")), "the save survives when the system ends the app")
# The player changes the font size of the phone while the game waits in the background. Android restarts apps for that.
shell("input keyevent 3"); time.sleep(3); before = save()
shell("settings put system font_scale 1.3"); time.sleep(2)
start(); time.sleep(3); menu = header(40)[1]; picture("08_other_font_size")
if menu is None:
    print("note: the app closed itself after the font size changed, opened a second time")
    start(); time.sleep(3); menu = header()[1]; picture("08_opened_again")
check(menu is not None and bool(before) and all(before.get(k) == save().get(k) for k in ("coins", "eater_best", "language")), "a new system font size harms neither game nor save")
# Back key: a window closes alone, then the game leaves from the menu.
if menu:
    tap(menu[0], menu[1], 2.0)
    gear = blue_button(picture("09_menu"), 0.0, 0.35, 0.6)
    if check(gear is not None, "the menu opens"):
        tap(gear[0], gear[1], 2.0); opened = picture("10_settings")
        shell("input keyevent 4"); time.sleep(1.5); closed = picture("11_back")
        check(bool(running()) and in_front() and opened.tobytes()[::997] != closed.tobytes()[::997], "back key closes the open window, not the game")
        # Settings, "take your save along": copy the code and paste it again, through Android's clipboard.
        tap(gear[0], gear[1], 2.0); copy = found = None; y = 0.86
        while copy is None and y > 0.45:
            tap(0.5, y, 1.2); image = picture(None); copy = wide_button(image, 0.03, 0.25); y -= 0.03
            # Another page of the settings opened (its switches are gone): back, and on with the button above.
            if copy is None and blue_button(image, 0.05, 0.35, 0.75) is None:
                shell("input keyevent 4"); time.sleep(1.5)
                # The tap had closed the settings (Done), so "back" left the game: open it again.
                if not in_front(): start(); time.sleep(3)
                tap(gear[0], gear[1], 2.0)
        if copy:
            tap(0.5, copy, 2.5); y = copy + 0.38
            # The game must also say so: it reads the clipboard back before it answers.
            check("Clipboard: copied" in adb("logcat", "-d", limit=60), "copying is reported as done")
            while found is None and y > copy + 0.06: tap(0.5, y, 1.0); found = wide_button(picture(None), copy + 0.06, 0.85); y -= 0.025
        picture("11_save_code")
        check(copy is not None and found is not None, "the save code goes through the clipboard and is recognised")
        if copy: shell("input keyevent 4"); time.sleep(1.5)
        shell("input keyevent 4"); time.sleep(3)
        check(not in_front(), "back key in the menu leaves the game")
# New phone: Android's own backup brings the save back (tested with the system's local test storage).
if int(shell("getprop ro.build.version.sdk")) >= 28:
    # Right after booting the system may not list its test storage yet. Run 51556309399: one device never
    # did within 30 s, so after a while it is asked for by its component, which makes the system connect it.
    for attempt in range(20):
        local = re.search(r"\S*LocalTransport\S*", shell("bmgr list transports"))
        if local: break
        if attempt % 5 == 4: print("Test storage missing, asking for it: " + shell("bmgr transport -c com.android.localtransport/.LocalTransport").strip()[:200])
        time.sleep(3)
    if not local: print("The system offers no test storage for backups:\n" + shell("bmgr list transports -c; pm list packages localtransport"))
    # Not "force-stop": Android never backs up an app that was stopped by force.
    if in_front(): shell("input keyevent 3"); time.sleep(3)
    shell("am kill " + APP); time.sleep(1)
    print("Backup allowed: %s" % ("ALLOW_BACKUP" in shell("dumpsys package " + APP)))
    shell("run-as %s sed -i -E 's/\"coins\": *[0-9.]+/\"coins\":4321/' files/progress.json" % APP)
    marked = save().get("coins")
    print(shell("settings put secure backup_local_transport_parameters 'is_encrypted=true'; bmgr enable true").strip())
    if local: print(shell("bmgr transport " + local.group(0)).strip())
    # A storage that has just been connected may refuse the first backup.
    for attempt in range(3):
        result = shell("bmgr backupnow " + APP).strip(); print(result)
        if "finished with result: Success" in result: break
        time.sleep(5)
    adb("uninstall", APP); adb("install", "-g", apk, limit=300); time.sleep(3)
    start(); time.sleep(3); header(); picture("12_new_phone"); shell("input keyevent 3"); time.sleep(3)
    check(marked == 4321 and save().get("coins") == 4321, "the save comes back on a new phone (Android backup): %s%s" % (save().get("coins"), "" if local else ", the system had no test storage"))
# The 3D arena: opened from the minigames, a run is started and steered.
def green_button(image):
    """Middle of the lowest wide green button, as parts of the picture."""
    small = image.convert("RGB").resize((90, 200)); rows = []
    for y in range(200):
        line = [x for x in range(90) if (lambda c: c[1] > 140 and c[0] < 110 and c[2] < 150)(small.getpixel((x, y)))]
        if len(line) > 25: rows.append((y, sum(line) / len(line) / 90))
    return (rows[-1][1], rows[-1][0] / 200) if rows else None


if in_front(): shell("input keyevent 3"); time.sleep(3)
shell("am force-stop " + APP); time.sleep(1)
# Two wins and a finished run open the minigames; the game then starts in its menu. The save is one line and every
# region counts its own runs, so all of them are replaced (g).
shell("run-as %s sed -i -E 's/\"eater_wins\": *[0-9.]+/\"eater_wins\":2/; s/\"runs\": *[0-9.]+/\"runs\":3/g' files/progress.json" % APP)
refused = lambda: len(re.findall(r"exceed GL_MAX|_compile_specialization|SHADER ERROR", adb("logcat", "-d", limit=60)))
known_refusals = refused()
start(); play = None; end = time.time() + 75
while play is None and time.time() < end: time.sleep(3); play = green_button(picture(None))
menu = picture("13_menu"); card = None; tag = lowest_tag(menu)   # the last button of the menu
if play and tag: tap(0.70, tag + 0.012, 3.0); drag(0.5, 0.75, 0.5, 0.35, 500); time.sleep(1.5); image = picture("14_minigames")
# The 3D arena is the last card: its button is the lowest blue one, wherever the page ends on this screen.
if play and tag:
    found = wide_button(image, 0.30, 0.96)
    while found is not None: card = found; found = wide_button(image, card + 0.03, 0.96)
check(card is not None, "3D: the minigames show the 3D arena")
modern = os.environ.get("MODERN_GRAPHICS") == "true"
if card: tap(0.5, card, 12.0 if modern else 8.0)
# Only the arena between the header and the start button: without a 3D picture this part has one colour.
crop = lambda image: len(image.crop((0, int(height * 0.45), width, int(height * 0.8))).resize((60, 60)).getcolors(3600))
colors = crop(picture("15_arena_3d"))
if modern:
    # The menu is colourful as well: only what follows the tap on the card counts.
    check(card is not None and colors > 400, "3D: the arena is drawn (%d colours)" % colors)
    tap(0.5, 0.958, 3.0); drag(0.5, 0.6, 0.8, 0.45, 2500); drag(0.5, 0.6, 0.2, 0.5, 2500); later = crop(picture("16_arena_3d_run"))
    check(bool(running()) and in_front() and card is not None and later > 400, "3D: a run is played in the arena (%d colours)" % later)
    new_refusals = refused() - known_refusals
    check(new_refusals == 0, "3D: every shader is accepted by the graphics driver (%d refused)" % new_refusals)
else:
    # The old graphics software of the emulator cannot draw any 3D of the engine, not even a plain cube.
    # The game has to notice it, say so and be back in its menu. The back key closes the message.
    shell("input keyevent 4"); time.sleep(3); again = green_button(picture("16_menu_again"))
    back = card is not None and play is not None and again is not None and abs(again[0] - play[0]) < 0.011 and abs(again[1] - play[1]) < 0.06
    check(bool(running()) and in_front() and back, "without 3D graphics the game is back in its menu (PLAY before %s, now %s)" % (play, again))
shell("input keyevent 3"); time.sleep(3)
print("Memory: " + " ".join(re.findall(r"TOTAL(?: PSS)?:?\s+\d+", shell("dumpsys meminfo " + APP))[:1]))
log = adb("logcat", "-d", limit=120)
with open(os.path.join(folder, "logcat.txt"), "w") as f: f.write(log)
trouble = app_trouble(log.splitlines())
check(not trouble, "no crash and no script error")
for line in trouble[:4]: print("   " + line)
crash = [l for l in log.splitlines() if re.search(r" F DEBUG |linker|page size|16 ?[Kk]B", l)]
if trouble:
    for line in crash[:70]: print("CRASH " + line[31:230])
print("REFUSED: " + " | ".join(sorted(set(re.findall(r"godot *: (?:ERROR: )?(\w+: (?:Fragment|Vertex|Program)[^\n]{0,60})", log)))))
for line in [l for l in log.splitlines() if re.search(r" (Godot|godot|GodotActivity) *:|Device event|BackNavigation|OnBackInvoked|EGL|Surface.*destroyeverything", l) and "ShaderGLES3" not in l][-110:]: print("LOG " + line[:200])
print("Android ended the game by itself: %d times%s" % (len(ended), " (" + ", ".join(ended) + ")" if ended else ""))
print("Android device check: %d failures (%d passed)" % (bad, good))
sys.exit(1 if bad else 0)
